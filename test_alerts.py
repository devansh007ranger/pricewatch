from pricewatch.alerts import should_alert


def test_alert_on_real_drop_below_target():
    assert should_alert(90, 100, 95) is True


def test_no_alert_if_above_target():
    assert should_alert(98, 100, 95) is False


def test_no_alert_if_price_did_not_drop():
    assert should_alert(90, 90, 95) is False
    assert should_alert(92, 90, 95) is False


def test_first_run_alerts_only_if_at_target():
    assert should_alert(90, None, 95) is True
    assert should_alert(100, None, 95) is False


def test_missing_values():
    assert should_alert(None, 100, 95) is False
    assert should_alert(90, 100, None) is False
