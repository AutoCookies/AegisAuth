import csv
import random
import hashlib
import os

# Cấu hình dấu vân tay TLS (JA3)
JA3_CHROME = hashlib.md5(b"chrome_v120_windows").hexdigest()
JA3_GO_CLIENT = hashlib.md5(b"golang_http_client").hexdigest()
JA3_PYTHON_REQUESTS = hashlib.md5(b"python_requests_v3").hexdigest()

# Cấu hình mạng
RESIDENTIAL_IPS = [f"14.232.{random.randint(0,255)}.{random.randint(0,255)}" for _ in range(100)]
DATACENTER_IPS = [f"104.28.{random.randint(0,255)}.{random.randint(0,255)}", f"13.229.{random.randint(0,255)}.{random.randint(0,255)}", f"34.120.{random.randint(0,255)}.{random.randint(0,255)}"]

def generate_row(label):
    # Khởi tạo frame mặc định
    d = {
        'ip_mismatch': 0, 'os_mismatch': 0, 'tls_ja3_match': 1, 
        'is_webdriver': 0, 'canvas_match': 1, 'screen_mismatch': 0, 
        'is_known_device': 1, 'is_datacenter_ip': 0, 'timezone_mismatch': 0,
        'risk_label': label
    }

    # ÉP BUỘC: Thời gian của mọi nhãn đều nằm trong khoảng 1.5s - 4s để AI không thể "dựa dẫm"
    d['time_to_submit_ms'] = random.randint(1500, 4000)

    if label == 0:
        # Nhãn 0: Mọi thứ hoàn hảo
        pass

    elif label == 1:
        # Nhãn 1: VPN hoặc Thiết bị mới (Cần OTP)
        # Đặc điểm: IP và TLS vẫn khớp nhưng Context lạ
        case = random.choice(['vpn', 'new_device'])
        if case == 'vpn':
            d['is_datacenter_ip'] = 1
        else:
            d['is_known_device'] = 0
            d['time_to_submit_ms'] = random.randint(5000, 10000) # Người dùng mới thường thao tác chậm hơn

    elif label == 2:
        # Nhãn 2: PHISHING (Evilginx2)
        # ĐÂY LÀ ĐIỀU KIỆN ĐỂ BẮT PROXY
        d['ip_mismatch'] = 1
        d['tls_ja3_match'] = 0
        d['is_known_device'] = 0
        
        # Làm nhiễu các cột phụ để AI không học vẹt
        d['canvas_match'] = random.choice([0, 1, 1]) # 66% vẫn khớp canvas (Hacker giỏi)
        d['os_mismatch'] = random.choice([0, 1])
        d['is_webdriver'] = random.choice([0, 0, 1]) # Không phải lúc nào cũng dùng bot

    return d

def main():
    num_samples = 6000 # Tăng nhẹ mẫu để đa dạng hơn
    filename = './auth_risk_dataset.csv'
    
    # Đảm bảo đường dẫn tồn tại
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    
    fieldnames = [
        'js_client_ip', 'backend_ip', 'ip_mismatch', 'os_mismatch', 
        'tls_ja3_match', 'is_webdriver', 'canvas_match', 'screen_mismatch', 
        'is_known_device', 'time_to_submit_ms', 'is_datacenter_ip', 
        'timezone_mismatch', 'risk_label'
    ]
    
    with open(filename, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        
        # Phân bổ lại tỉ lệ: 50% Sạch, 25% Cảnh báo, 25% Nguy hiểm
        for _ in range(int(num_samples * 0.5)):
            writer.writerow(generate_row(0))
        for _ in range(int(num_samples * 0.25)):
            writer.writerow(generate_row(1))
        for _ in range(int(num_samples * 0.25)):
            writer.writerow(generate_row(2))

    print(f"Hoàn thành! Đã sinh {num_samples} dòng dữ liệu tại {filename}")

if __name__ == "__main__":
    main()