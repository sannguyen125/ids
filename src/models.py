"""Mô hình, lưới siêu tham số và Pipeline dùng chung cho bước 3–5."""
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import GaussianNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, StandardScaler
from sklearn.svm import LinearSVC
from xgboost import XGBClassifier

from src.common import SEED

# Mô hình và lưới siêu tham số nhỏ (chọn trên val nguồn)
MODELS = {
    "LR": (LogisticRegression(max_iter=2000), {"C": [0.01, 1, 100]}),
    "KNN": (KNeighborsClassifier(n_jobs=-1), {"n_neighbors": [5, 25]}),
    "NB": (GaussianNB(), {"var_smoothing": [1e-9, 1e-5, 1e-2]}),
    "SVM": (LinearSVC(), {"C": [0.01, 1]}),
    "RF": (RandomForestClassifier(n_estimators=200, n_jobs=-1, random_state=SEED), {"max_depth": [12, None]}),
    "XGB": (XGBClassifier(n_estimators=400, learning_rate=0.1, device="cuda", random_state=SEED),
            {"max_depth": [6, 10]}),
}


def slog(X):
    """log(1+|x|) giữ dấu: nén các giá trị cực lớn (tới 1e304) về khoảng vài trăm."""
    return np.sign(X) * np.log1p(np.abs(X))


def pipe(clf):
    """Biến đổi log → chuẩn hoá → mô hình. Fit trên train nên không rò rỉ."""
    return make_pipeline(FunctionTransformer(slog), StandardScaler(), clf)


def score(p, X):
    """Điểm "tấn công": xác suất lớp 1, riêng SVM dùng khoảng cách tới siêu phẳng.
    Chỉ RF làm tròn 9 chữ số: RF cộng xác suất các cây song song theo thứ tự không cố định → lệch ở chữ số 16,
    đủ đổi dự đoán của dòng có điểm đúng bằng ngưỡng. Không làm tròn mô hình khác: xác suất NB/LR sát 1
    (vd 1 − 1e-12) sẽ dính thành 1.0, mất thứ hạng (PR-AUC val của NB giảm tới 0.065, thấy 17/12)."""
    s = p.predict_proba(X)[:, 1] if hasattr(p, "predict_proba") else p.decision_function(X)
    clf = p[-1] if hasattr(p, "steps") else p
    return np.round(s, 9) if isinstance(clf, RandomForestClassifier) else s
