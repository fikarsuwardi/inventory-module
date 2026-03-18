import pytest
from app.services.stock_status import compute_stock_status


def test_in_stock_above_threshold():
    assert compute_stock_status(50, 10) == "in_stock"


def test_in_stock_just_above_threshold():
    assert compute_stock_status(11, 10) == "in_stock"


def test_low_stock_at_threshold():
    # Inclusive: quantity == threshold means low stock
    assert compute_stock_status(10, 10) == "low_stock"


def test_low_stock_below_threshold():
    assert compute_stock_status(5, 10) == "low_stock"


def test_low_stock_one_above_zero():
    assert compute_stock_status(1, 10) == "low_stock"


def test_out_of_stock_zero_quantity():
    assert compute_stock_status(0, 10) == "out_of_stock"


def test_out_of_stock_zero_threshold_zero_qty():
    assert compute_stock_status(0, 0) == "out_of_stock"


def test_in_stock_zero_threshold_positive_qty():
    # threshold=0 means any positive quantity is in_stock
    assert compute_stock_status(1, 0) == "in_stock"


def test_high_quantity_high_threshold():
    assert compute_stock_status(1000, 500) == "in_stock"


def test_quantity_equals_one_high_threshold():
    assert compute_stock_status(1, 100) == "low_stock"
