from brainlib.pipeline import BaseResultAcceptor, Param


def test_add_without_key():
    """Tests adding a result to a BaseResultAcceptor without additional keys"""

    result_acceptor = BaseResultAcceptor()
    result_acceptor.add_result(test="value")
    assert len(result_acceptor.results) == 1
    result = result_acceptor.results[0]
    assert len(result.keys) == 0
    assert result.result.identifier == "test"
    assert result.result.value == "value"
    assert result.result.var_type is None


def test_add_with_keys():
    """Tests adding a result with a key"""

    result_acceptor = BaseResultAcceptor()
    result_acceptor.with_key(key="testkey").add_result(test="value")
    assert len(result_acceptor.results) == 1
    result = result_acceptor.results[0]
    assert len(result.keys) == 1
    key = result.keys[0]
    assert key.prefix == "l"
    assert key.identifier == "key"
    assert key.value == "testkey"
    assert key.var_type is None
    assert key.prefix == "l"
    assert result.result.identifier == "test"
    assert result.result.value == "value"
    assert result.result.var_type is None
    assert result.result.prefix is None


def test_param():
    """Tests that providing a param results in a correct type"""

    result_acceptor = BaseResultAcceptor()
    result_acceptor.with_key(key=Param("testkey", str)).add_result(
        test=Param("value", str)
    )
    assert len(result_acceptor.results) == 1
    result = result_acceptor.results[0]
    assert len(result.keys) == 1
    key = result.keys[0]
    assert key.prefix == "l"
    assert key.identifier == "key"
    assert key.value == "testkey"
    assert key.var_type == str
    assert result.result.identifier == "test"
    assert result.result.value == "value"
    assert result.result.var_type == str


def test_add_result_two_step():
    """Tests adding results in two steps"""

    result_acceptor = BaseResultAcceptor()
    with_first_key = result_acceptor.with_key(first="first")
    with_first_key.add_result(res1="result1")
    with_first_key.with_key(second="second").add_result(res2="result2")
    assert len(result_acceptor.results) == 2
    result1 = result_acceptor.results[0]
    assert len(result1.keys) == 1
    assert result1.keys[0].identifier == "first"
    assert result1.result.identifier == "res1"
    result2 = result_acceptor.results[1]
    assert len(result2.keys) == 2
    assert result2.keys[0].identifier == "first"
    assert result2.keys[1].identifier == "second"
    assert result2.result.identifier == "res2"
