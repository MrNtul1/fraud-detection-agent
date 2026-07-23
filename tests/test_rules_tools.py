from tools.rules_tools import check_amount, check_country


def test_check_amount_normal():
    assert check_amount(100, 1000) == 0
    assert check_amount(1500, 1000) == 0


def test_check_amount_thresholds():
    assert check_amount(2100, 1000) == 1
    assert check_amount(3100, 1000) == 2
    assert check_amount(5500, 1000) == 3


def test_check_amount_zero_avg():
    assert check_amount(500, 0) == 0


def test_check_country_local():
    assert check_country("USA", "USA", False) == 0


def test_check_country_international_unusual():
    assert check_country("USA", "NGA", False) == 3


def test_check_country_international_usual():
    assert check_country("USA", "NGA", True) == 1