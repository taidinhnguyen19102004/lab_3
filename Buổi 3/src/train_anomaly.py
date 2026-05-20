import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
import joblib
import json

def generate_event(score, threshold):
    if score < threshold:
        return 'LOW', 'NO_ALERT', 'NORMAL_BEHAVIOR'
    elif score < 0.80:
        return 'MEDIUM', 'CREATE_WARNING_EVENT', 'TEMPERATURE_DEVIATION'
    else:
        return 'HIGH', 'HUMAN_CHECK', 'CRITICAL_TEMPERATURE_ANOMALY'

def main():
    # 1. Đọc và xử lý dữ liệu
    df = pd.read_csv('data/ambient_temperature_system_failure.csv')
    df['timestamp'] = pd.to_datetime(df['timestamp'])
    
    df['rolling_mean'] = df['value'].rolling(window=5).mean()
    df['rolling_std'] = df['value'].rolling(window=5).std()
    df['delta'] = df['value'].diff()
    df['zscore'] = (df['value'] - df['rolling_mean']) / (df['rolling_std'] + 1e-5)
    df['stuck_flag'] = (df['delta'] == 0).astype(int)
    df = df.dropna().reset_index(drop=True)

    # 2. Chia Train/Test theo thời gian
    train_size = int(len(df) * 0.7)
    train_df, test_df = df.iloc[:train_size], df.iloc[train_size:].copy()
    features = ['value', 'rolling_mean', 'rolling_std', 'delta', 'zscore', 'stuck_flag']
    
    # 3. Train mô hình Isolation Forest
    print("Đang huấn luyện mô hình Isolation Forest...")
    model = IsolationForest(n_estimators=100, contamination=0.05, random_state=42)
    model.fit(train_df[features])
    
    # 4. Tính Anomaly Score và Threshold
    raw_scores = -model.decision_function(test_df[features])
    min_score, max_score = raw_scores.min(), raw_scores.max()
    test_df['anomaly_score'] = (raw_scores - min_score) / (max_score - min_score)
    threshold = np.percentile(test_df['anomaly_score'], 95)
    
    # 5. Sinh Event Intelligence
    test_df[['severity', 'decision', 'event_type']] = test_df['anomaly_score'].apply(
        lambda x: pd.Series(generate_event(x, threshold))
    )
    test_df['is_anomaly'] = test_df['severity'] != 'LOW'
    
    # 6. Lưu kết quả
    joblib.dump(model, 'models/isolation_forest_iforest_v1.joblib')
    test_df.to_csv('outputs/iforest_test_predictions.csv', index=False)
    
    event_log = test_df[test_df['is_anomaly']][['timestamp', 'value', 'anomaly_score', 'event_type', 'severity', 'decision']]
    event_log.to_csv('outputs/anomaly_event_log.csv', index=False)
    
    # Lưu threshold vào file JSON (để API lấy dùng)
    with open('models/threshold.json', 'w') as f:
        json.dump({"threshold": threshold}, f)

    print("Huấn luyện xong! Đã lưu model và event_log.")

if __name__ == "__main__":
    main()