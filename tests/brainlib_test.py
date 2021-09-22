from brainlib import BrainLib, Config


def test_brainlib_init_returns():
    """Checks that creating an instance actually returns"""
    instance = BrainLib(Config(start_webserver=False))
    assert True
