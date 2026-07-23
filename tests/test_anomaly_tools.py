from tools.anomaly_tools import check_anomaly


def test_check_anomaly_normal_amount():
    assert check_anomaly(300) == "NORMAL"


def test_check_anomaly_extreme_amount():
    assert check_anomaly(50000) == "ANOMALY"


def test_check_anomaly_returns_string():
    result = check_anomaly(250)
    assert result in ("ANOMALY", "NORMAL")