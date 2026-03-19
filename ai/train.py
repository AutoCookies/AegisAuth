import joblib
import numpy as np
import os
import sys
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.tree import DecisionTreeClassifier, export_text, plot_tree
from sklearn.metrics import classification_report, confusion_matrix, ConfusionMatrixDisplay

# Đảm bảo Python tìm thấy module trong thư mục data
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from data.dataloader import AuthDataLoader

# Thư viện xuất ONNX
from skl2onnx import convert_sklearn
from skl2onnx.common.data_types import FloatTensorType

def visualize_results(model, X_test, y_test, feature_names):
    # Tạo thư mục chứa báo cáo nếu chưa có
    report_dir = 'reports'
    if not os.path.exists(report_dir):
        os.makedirs(report_dir)

    print("\n--- Đang tạo các biểu đồ báo cáo ---")

    # 1. Vẽ Confusion Matrix (Ma trận nhầm lẫn)
    plt.figure(figsize=(10, 7))
    y_pred = model.predict(X_test)
    cm = confusion_matrix(y_test, y_pred)
    labels = ['An toàn (0)', 'Cảnh báo (1)', 'Nguy hiểm (2)']
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', xticklabels=labels, yticklabels=labels)
    plt.xlabel('Dự đoán từ AI')
    plt.ylabel('Sự thật (Ground Truth)')
    plt.title('Confusion Matrix - Hệ thống AegisAuth')
    plt.savefig(f'{report_dir}/confusion_matrix.png')
    plt.close()

    # 2. Vẽ Feature Importance (Độ quan trọng của các đặc trưng)
    # Đây là biểu đồ quan trọng nhất để giải thích: Tại sao AI lại chọn cột đó để bắt Phishing
    importances = model.feature_importances_
    indices = np.argsort(importances)[::-1]
    
    plt.figure(figsize=(12, 6))
    plt.title("Mức độ ảnh hưởng của các đặc trưng đến quyết định của AI")
    plt.bar(range(X_test.shape[1]), importances[indices], align="center", color='skyblue')
    plt.xticks(range(X_test.shape[1]), [feature_names[i] for i in indices], rotation=45)
    plt.tight_layout()
    plt.savefig(f'{report_dir}/feature_importance.png')
    plt.close()

    # 3. Vẽ sơ đồ cây Decision Tree (Thu nhỏ lại max_depth để nhìn rõ luồng)
    plt.figure(figsize=(25, 12))
    plot_tree(model, 
              feature_names=feature_names, 
              class_names=labels, 
              filled=True, 
              rounded=True, 
              fontsize=10,
              max_depth=3) # Chỉ vẽ 3 tầng đầu để không bị rối mắt trong báo cáo
    plt.title("Sơ đồ luồng quyết định của AI (Trích đoạn 3 tầng đầu)")
    plt.savefig(f'{report_dir}/decision_tree_logic.png')
    plt.close()

    print(f"-> Đã lưu các biểu đồ vào thư mục: {report_dir}")

def train_model():
    data_path = os.path.join(os.path.dirname(__file__), 'data/auth_risk_dataset.csv')
    loader = AuthDataLoader(data_path)
    X_train, X_test, y_train, y_test = loader.prepare_data()
    feature_names = loader.get_feature_names()

    print(f"--- Đang huấn luyện mô hình với {len(feature_names)} đặc trưng ---")
    model = DecisionTreeClassifier(criterion='entropy', max_depth=7, random_state=42)
    model.fit(X_train, y_train)

    # Đánh giá và Trực quan hóa
    y_pred = model.predict(X_test)
    print("\n[ KẾT QUẢ ĐÁNH GIÁ ]")
    print(classification_report(y_test, y_pred, target_names=['An toàn (0)', 'Cảnh báo (1)', 'Nguy hiểm (2)']))
    
    # Gọi hàm vẽ hình
    visualize_results(model, X_test, y_test, feature_names)

    # Lưu Model và Scaler
    joblib.dump(model, 'auth_model.pkl')
    joblib.dump(loader.scaler, 'scaler.pkl')

    # Xuất ONNX
    print("\n--- Đang chuyển đổi mô hình sang ONNX ---")
    initial_type = [('float_input', FloatTensorType([None, len(feature_names)]))]
    onnx_model = convert_sklearn(model, initial_types=initial_type)
    with open("auth_model.onnx", "wb") as f:
        f.write(onnx_model.SerializeToString())
    print("-> XUẤT FILE THÀNH CÔNG: auth_model.onnx")

if __name__ == "__main__":
    train_model()