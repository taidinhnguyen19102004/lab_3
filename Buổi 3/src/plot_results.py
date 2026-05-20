import pandas as pd
import matplotlib.pyplot as plt
import json

def main():
    test_df = pd.read_csv('outputs/iforest_test_predictions.csv')
    test_df['timestamp'] = pd.to_datetime(test_df['timestamp'])
    
    with open('models/threshold.json', 'r') as f:
        threshold = json.load(f)['threshold']

    # Vẽ biểu đồ Anomaly
    plt.figure(figsize=(15, 5))
    plt.plot(test_df['timestamp'], test_df['value'], label='Sensor Value', color='tab:blue')
    anomalies = test_df[test_df['is_anomaly'] == True]
    plt.scatter(anomalies['timestamp'], anomalies['value'], color='red', label='Detected Anomaly')
    plt.title('LAB 3 - Detected Anomalies')
    plt.legend()
    plt.savefig('figures/anomaly_detection_result.png')
    
    # Vẽ biểu đồ Score
    plt.figure(figsize=(15, 5))
    plt.plot(test_df['timestamp'], test_df['anomaly_score'], label='Anomaly Score', color='tab:orange')
    plt.axhline(y=threshold, color='red', linestyle='--', label=f'Threshold ({threshold:.4f})')
    plt.legend()
    plt.savefig('figures/anomaly_score_over_time.png')
    print("Đã lưu biểu đồ vào thư mục figures/.")

if __name__ == "__main__":
    main()