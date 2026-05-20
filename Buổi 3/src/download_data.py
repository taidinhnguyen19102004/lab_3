import os
import urllib.request

def main():
    url = "https://raw.githubusercontent.com/numenta/NAB/master/data/realKnownCause/ambient_temperature_system_failure.csv"
    data_path = "data/ambient_temperature_system_failure.csv"
    
    print(f"Đang tải dữ liệu từ Numenta Anomaly Benchmark...")
    urllib.request.urlretrieve(url, data_path)
    print(f"Hoàn tất tải file về: {data_path}")

if __name__ == "__main__":
    main()