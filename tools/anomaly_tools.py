import numpy as np
try:
    from alibi_detect.od import IForest
    ALIBI_AVAILABLE = True
except ImportError:
    ALIBI_AVAILABLE = False
    from sklearn.ensemble import IsolationForest

detector = None
def train_model():
    global detector

    X_train = np.array([
        [100], [200], [150], [300], [250],
        [400], [500], [350], [450], [600]
    ])

    if ALIBI_AVAILABLE:
        detector = IForest()
        detector.fit(X_train)
        detector.infer_threshold(X_train, threshold_perc=90.0)
    else:
        detector = IsolationForest(contamination=0.1, random_state=42)
        detector.fit(X_train)

def check_anomaly(amount: float)-> str:
    global detector
    if detector is None:
        train_model()

    X_test = np.array([[amount]])
    
    if ALIBI_AVAILABLE:
        prediction = detector.predict(X_test)
        is_outlier = prediction["data"]["is_outlier"][0] == 1
    else:
        # sklearn returns -1 for outliers, 1 for inliers
        prediction = detector.predict(X_test)
        is_outlier = prediction[0] == -1

    if is_outlier:
        return "ANOMALY"
    else:
        return "NORMAL"
