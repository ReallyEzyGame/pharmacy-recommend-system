import pytest
from utils.ddi import check_ddi

def test_check_ddi_safe():
    user_meds = ["aspirin"]
    retrieved_ingredients = ["paracetamol"]

    assert check_ddi(user_meds, retrieved_ingredients) is True

def test_check_ddi_unsafe():
    user_meds = ["aspirin"]
    retrieved_ingredients = ["ibuprofen"]

    assert check_ddi(user_meds, retrieved_ingredients) is False