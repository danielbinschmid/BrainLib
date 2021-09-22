import pytest
from brainlib.pipeline import (
    BaseResultAcceptor,
    MetaPipeline,
    MetaPipelineResults,
    WrongTypeException,
)
from typing import Any


def test_type_inference():
    """Tests that type inference of str, int"""

    result_acceptor = BaseResultAcceptor()
    result_acceptor.with_key(key="key").add_result(result=42)
    results = MetaPipelineResults(
        MetaPipeline("", []), result_acceptor.results, True, True
    )
    assert results.types["key"] == str
    assert results.types["result"] == int


def test_type_check_wrong_types():
    """Tests that if wrong types are provided"""

    result_acceptor = BaseResultAcceptor()
    result_acceptor.with_key(key="key").add_result(result=42)
    result_acceptor.with_key(key="2").add_result(result="42")
    with pytest.raises(WrongTypeException):
        MetaPipelineResults(MetaPipeline("", []), result_acceptor.results, True, True)


def test_type_checking_disabled():
    """Tests that a wrong type with type interference disabled causes no exception"""

    result_acceptor = BaseResultAcceptor()
    result_acceptor.with_key(key="key").add_result(result=42)
    result_acceptor.with_key(key="2").add_result(result="42")
    results = MetaPipelineResults(
        MetaPipeline("", []), result_acceptor.results, False, True
    )
    assert results.types["result"] == int


def test_type_interference_disabled():
    """Tests that the type is Any if type interference is disabled"""

    result_acceptor = BaseResultAcceptor()
    result_acceptor.with_key(key="key").add_result(result=42)
    results = MetaPipelineResults(
        MetaPipeline("", []), result_acceptor.results, True, False
    )
    assert results.types["result"] == Any


def test_list_generation_multiple_results_same_key():
    """Tests that the result list is correctly generated if there
    are multiple results for the same key"""

    result_acceptor = BaseResultAcceptor()
    result_acceptor.add_result(result=42)
    result_acceptor.add_result(result2=10)
    results = MetaPipelineResults(
        MetaPipeline("", []), result_acceptor.results, True, True
    )
    result_list = results.to_list()
    assert len(result_list) == 1
    result = result_list[0]
    assert len(result) == 2
    assert result["result"] == 42
    assert result["result2"] == 10


def test_prefixes():
    """Test that the local prefix is added to the keys, but not the result"""

    result_acceptor = BaseResultAcceptor()
    result_acceptor.with_key(key="key").add_result(result=42)
    results = MetaPipelineResults(
        MetaPipeline("", []), result_acceptor.results, True, True
    )
    result_list = results.to_list(prefixes=True)
    result = result_list[0]
    assert "l:key" in result
    assert "result" in result
    assert "key" not in result
    assert "l:result" not in result


def test_order():
    """Tests that the order is equal for all dicts even if original order is different"""

    result_acceptor = BaseResultAcceptor()
    result_acceptor.with_key(key="key").add_result(result=42, result2=10)
    result_acceptor.with_key(key="key2").add_result(result2=42, result=10)
    results = MetaPipelineResults(
        MetaPipeline("", []), result_acceptor.results, True, True
    )
    result_list = results.to_list()
    assert len(result_list) == 2
    assert list(result_list[0].keys()) == list(result_list[1].keys())


def test_do_not_merge_different_keys():
    """Tests that subsets of keys are not merged"""

    result_acceptor = BaseResultAcceptor()
    result_acceptor.with_key(key="key").add_result(result=42)
    result_acceptor.with_key(key="key", key2="key").add_result(result=42)
    results = MetaPipelineResults(
        MetaPipeline("", []), result_acceptor.results, True, True
    )
    result_list = results.to_list()
    assert len(result_list) == 2


def test_to_dataframe():
    """Tests that the dataframe is correctly created from the list"""

    result_acceptor = BaseResultAcceptor()
    result_acceptor.with_key(key="key").add_result(result=42)
    results = MetaPipelineResults(
        MetaPipeline("", []), result_acceptor.results, True, True
    )
    dataframe = results.to_pandas_data_frame()
    assert dataframe.at[0, "key"] == "key"
    assert dataframe.at[0, "result"] == 42
