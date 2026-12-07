import pytest

from orders.menu import MENU, UnknownItem, find_item, format_price


def test_every_item_has_a_unique_slug_and_a_price() -> None:
    slugs = [item.slug for item in MENU]

    assert len(slugs) == len(set(slugs))
    assert all(item.price_cents > 0 for item in MENU)


def test_items_are_found_by_slug() -> None:
    assert find_item("butter-croissant").name == "Butter croissant"


def test_an_unknown_slug_is_refused() -> None:
    with pytest.raises(UnknownItem, match="'rye-croissant'"):
        find_item("rye-croissant")


@pytest.mark.parametrize(("cents", "shown"), [(850, "$8.50"), (4200, "$42.00"), (5, "$0.05"), (0, "$0.00")])
def test_prices_are_shown_in_dollars_and_cents(cents: int, shown: str) -> None:
    assert format_price(cents) == shown


def test_a_negative_price_is_refused() -> None:
    with pytest.raises(ValueError):
        format_price(-1)
