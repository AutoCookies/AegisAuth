import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

class AuthDataLoader:
    def __init__(self, file_path):
        self.file_path = file_path
        self.scaler = StandardScaler()
        self.feature_names = []

    def load_and_clean_data(self):
        df = pd.read_csv(self.file_path)

        # Loại bỏ các thông tin định danh thô không dùng để train
        # Giữ lại tất cả các cột logic (mismatch, match, is_..., time...)
        cols_to_drop = ['js_client_ip', 'backend_ip']
        df = df.drop(columns=[col for col in cols_to_drop if col in df.columns])

        X = df.drop(columns=['risk_label'])
        y = df['risk_label']

        self.feature_names = X.columns.tolist()
        return X, y

    def prepare_data(self, test_size=0.2, random_state=42):
        X, y = self.load_and_clean_data()

        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state, stratify=y
        )

        X_train_scaled = X_train.copy()
        X_test_scaled = X_test.copy()

        # Scale cột thời gian vì giá trị nó lớn hơn hẳn các cột 0/1 khác
        if 'time_to_submit_ms' in X_train.columns:
            X_train_scaled[['time_to_submit_ms']] = self.scaler.fit_transform(X_train[['time_to_submit_ms']])
            X_test_scaled[['time_to_submit_ms']] = self.scaler.transform(X_test[['time_to_submit_ms']])

        return X_train_scaled, X_test_scaled, y_train, y_test

    def get_feature_names(self):
        return self.feature_names