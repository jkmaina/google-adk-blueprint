# test_agent.py
import pytest

from .agent import get_stock_price


def test_get_stock_price_returns_dict():
    """
    Tests that the get_stock_price function returns a dictionary.
    """
    result = get_stock_price("GOOGL")
    assert isinstance(result, dict)
 
def test_get_stock_price_contains_keys():
    """
    Tests that the returned dictionary contains the 'price' and 'ticker' keys.
    """
    result = get_stock_price("MSFT")
    assert "price" in result
    assert "ticker" in result
 
