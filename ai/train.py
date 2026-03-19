import joblib
import numpy as np
import os
import sys

# Đảm bảo Python tìm thấy module trong thư mục data
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from data.dataloader import AuthDataLoader
from sklearn.tree import DecisionTreeClassifier, export_text
from sklearn.metrics import classification_report, confusion_matrix

# Thư viện xuất ONNX
from skl2onnx import convert_sklearn
from skl2onnx.common.data_types import FloatTensorType

def train_model():
    # 1. Khởi tạo Loader với đường dẫn tương đối từ vị trí file train.py
    data_path = os.path.join(os.path.dirname(__file__), 'data/auth_risk_dataset.csv')
    
    print(f"--- Đang tải dữ liệu từ: {data_path} ---")
    loader = AuthDataLoader(data_path)
    X_train, X_test, y_train, y_test = loader.prepare_data()
    feature_names = loader.get_feature_names()

    # 2. Huấn luyện Decision Tree
    # Tăng max_depth lên 7 vì dữ liệu giờ đã phức tạp hơn (nhiều cột hơn)
    print(f"--- Đang huấn luyện mô hình với {len(feature_names)} đặc trưng ---")
    model = DecisionTreeClassifier(criterion='entropy', max_depth=7, random_state=42)
    model.fit(X_train, y_train)

    # 3. Đánh giá
    y_pred = model.predict(X_test)
    print("\n[ KẾT QUẢ ĐÁNH GIÁ ]")
    print(classification_report(y_test, y_pred, target_names=['An toàn (0)', 'Cảnh báo (1)', 'Nguy hiểm (2)']))
    
    # Xuất logic cây ra console để kiểm tra
    print("\n[ LOGIC QUYẾT ĐỊNH CỦA AI ]")
    print(export_text(model, feature_names=feature_names))

    # 4. Lưu Model và Scaler
    joblib.dump(model, 'auth_model.pkl')
    joblib.dump(loader.scaler, 'scaler.pkl')
    print("\n-> Đã lưu 'auth_model.pkl' và 'scaler.pkl'")

    # 5. XUẤT SANG ONNX CHO BACKEND (Go/C++)
    print("\n--- Đang chuyển đổi mô hình sang định dạng ONNX ---")
    # FloatTensorType: [None, số lượng feature] - None đại diện cho batch size linh hoạt
    initial_type = [('float_input', FloatTensorType([None, len(feature_names)]))]
    
    onnx_model = convert_sklearn(model, initial_types=initial_type)
    
    onnx_file = "auth_model.onnx"
    with open(onnx_file, "wb") as f:
        f.write(onnx_model.SerializeToString())
    
    print(f"-> XUẤT FILE THÀNH CÔNG: {onnx_file}")

if __name__ == "__main__":
    train_model()