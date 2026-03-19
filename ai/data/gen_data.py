import csv
import random
import hashlib

JA3_CHROME = hashlib.md5(b"chrome_fingerprint_v120").hexdigest()
JA3_GO_CLIENT = hashlib.md5(b"go_http_client_v1").hexdigest()

OS_PLATFORMS = ['Win32', 'MacIntel', 'Linux x86_64', 'iPhone', 'Android']
BROWSERS = ['Chrome', 'Firefox', 'Safari', 'Edge']
RESIDENTIAL_IPS = [f"14.232.{random.randint(0,255)}.{random.randint(0,255)}" for _ in range(100)]
DATACENTER_IPS = [f"104.28.{random.randint(0,255)}.{random.randint(0,255)}", f"13.229.{random.randint(0,255)}.{random.randint(0,255)}", f"34.120.{random.randint(0,255)}.{random.randint(0,255)}"]

def generate_row(label):
    os_js = random.choice(OS_PLATFORMS)
    browser_js = random.choice(BROWSERS)
    ip_js = random.choice(RESIDENTIAL_IPS)
    
    ip_backend = ip_js
    os_header = os_js
    browser_header = browser_js
    
    tls_ja3 = JA3_CHROME
    is_webdriver = 0
    canvas_match = 1
    screen_mismatch = 0
    is_known_device = 1
    time_to_submit = random.randint(3000, 15000)
    is_datacenter = 0
    timezone_mismatch = 0

    if label == 0:
        is_known_device = random.choice([0, 1, 1, 1, 1])
        if random.random() < 0.05:
            time_to_submit = random.randint(1500, 3000)

    elif label == 1:
        case = random.choice(['vpn', 'fast_typing', 'traveling', 'new_device'])
        if case == 'vpn':
            ip_vpn = random.choice(DATACENTER_IPS)
            ip_js = ip_backend = ip_vpn
            is_datacenter = 1
        elif case == 'fast_typing':
            time_to_submit = random.randint(600, 1400)
        elif case == 'traveling':
            timezone_mismatch = 1
            ip_js = ip_backend = f"1.52.{random.randint(0,255)}.{random.randint(0,255)}"
        elif case == 'new_device':
            is_known_device = 0
            time_to_submit = random.randint(10000, 25000)

    elif label == 2:
        case = random.choice(['evilginx', 'automation_bot'])
        is_known_device = 0
        if case == 'evilginx':
            ip_backend = random.choice(DATACENTER_IPS)
            os_header = random.choice(['Linux x86_64', 'Win32'])
            tls_ja3 = JA3_GO_CLIENT
            canvas_match = 0
            screen_mismatch = 1
            time_to_submit = random.randint(100, 700)
            is_datacenter = 1
        elif case == 'automation_bot':
            is_webdriver = 1
            time_to_submit = random.randint(50, 400)
            canvas_match = 0
            tls_ja3 = random.choice([JA3_CHROME, JA3_GO_CLIENT])

    return {
        'js_client_ip': ip_js,
        'backend_ip': ip_backend,
        'ip_mismatch': 1 if ip_js != ip_backend else 0,
        'os_mismatch': 1 if os_js != os_header else 0,
        'tls_ja3_match': 1 if tls_ja3 == JA3_CHROME else 0,
        'is_webdriver': is_webdriver,
        'canvas_match': canvas_match,
        'screen_mismatch': screen_mismatch,
        'is_known_device': is_known_device,
        'time_to_submit_ms': time_to_submit,
        'is_datacenter_ip': is_datacenter,
        'timezone_mismatch': timezone_mismatch,
        'risk_label': label
    }

def main():
    num_samples = 5000
    filename = 'auth_risk_dataset.csv'
    
    with open(filename, 'w', newline='') as f:
        fieldnames = [
            'js_client_ip', 'backend_ip', 'ip_mismatch', 'os_mismatch', 
            'tls_ja3_match', 'is_webdriver', 'canvas_match', 'screen_mismatch', 
            'is_known_device', 'time_to_submit_ms', 'is_datacenter_ip', 
            'timezone_mismatch', 'risk_label'
        ]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        
        for _ in range(int(num_samples * 0.6)):
            writer.writerow(generate_row(0))
        for _ in range(int(num_samples * 0.2)):
            writer.writerow(generate_row(1))
        for _ in range(int(num_samples * 0.2)):
            writer.writerow(generate_row(2))

    print(f"Hoàn thành! Đã sinh {num_samples} dòng dữ liệu tại {filename}")

if __name__ == "__main__":
    main()