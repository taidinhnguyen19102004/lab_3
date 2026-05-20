import requests
import json

def test():
    url = "http://127.0.0.1:8000/detect-anomaly"
    payload = {
        "value": 85.0,
        "rolling_mean": 70.0,
        "rolling_std": 2.5,
        "delta": 15.0,
        "zscore": 6.0,
        "stuck_flag": 0
    }
    
    print("Đang gửi Request đến API...")
    response = requests.post(url, json=payload)
    
    if response.status_code == 200:
        print("Kết quả (Response JSON):")
        result = response.json()
        print(json.dumps(result, indent=4, ensure_ascii=False))
        
        # Lưu vào outputs/
        with open('outputs/api_test_result.json', 'w') as f:
            json.dump(result, f, indent=4)
    else:
        print("Lỗi:", response.status_code)

if __name__ == "__main__":
    test()