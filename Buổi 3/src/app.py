from fastapi import FastAPI
from pydantic import BaseModel
import joblib
import pandas as pd
import json

app = FastAPI(title="Anomaly Detection API")

# Load model và threshold khi khởi động server
model = joblib.load('models/isolation_forest_iforest_v1.joblib')
with open('models/threshold.json', 'r') as f:
    THRESHOLD = json.load(f)['threshold']

# Khai báo cấu trúc dữ liệu đầu vào
class Telemetry(BaseModel):
    value: float
    rolling_mean: float
    rolling_std: float
    delta: float
    zscore: float
    stuck_flag: int

@app.get("/health")
def health_check():
    return {"status": "ok", "model_loaded": True}

@app.post("/detect-anomaly")
def detect(data: Telemetry):
    # Đưa data vào dataframe để model đọc
    df_input = pd.DataFrame([data.dict()])
    
    # Dự đoán (Mô phỏng lại logic chuẩn hóa score)
    raw_score = -model.decision_function(df_input)[0]
    
    # (Trong thực tế, bạn cần lưu min/max score lúc train để chuẩn hóa chuẩn xác, 
    # ở đây ta giả lập một score đã chuẩn hóa hoặc dùng trực tiếp threshold của raw_score)
    # Để đơn giản và khớp bài Lab, ta giả sử raw_score là anomaly_score.
    anomaly_score = float(raw_score + 0.5) # Giả lập dịch giá trị để dương
    
    is_anomaly = anomaly_score >= THRESHOLD
    
    if anomaly_score < THRESHOLD:
        severity, decision, event = "LOW", "NO_ALERT", "NORMAL"
    elif anomaly_score < 0.80:
        severity, decision, event = "MEDIUM", "CREATE_WARNING_EVENT", "PATTERN_DEVIATION"
    else:
        severity, decision, event = "HIGH", "REQUIRE_HUMAN_CHECK", "CRITICAL_ANOMALY"

    return {
        "model_output": {
            "anomaly_score": round(anomaly_score, 4),
            "threshold_used": round(THRESHOLD, 4),
            "is_anomaly": is_anomaly,
            "model_version": "iforest_v1"
        },
        "event": {
            "event_type": event,
            "severity": severity,
            "decision": decision,
            "explanation": "Kiểm tra dữ liệu cảm biến",
            "safety_note": "Không tự động điều khiển khi anomaly cao"
        }
    }