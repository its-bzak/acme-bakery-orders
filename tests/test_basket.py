import pytest

from orders.basket import MAX_QUANTITY, Basket, BasketError
from orders.menu import UnknownItem


def test_a_new_basket_is_empty() -> None:
    basket = Basket()

    assert basket.is_empty
    assert basket.lines == []
    assert basket.total_cents == 0


def test_the_total_adds_up_every_line() -> None:
    basket = Basket()
    basket.add("country-sourdough")  # $8.50
    basket.add("butter-croissant", 4)  # 4 x $3.75

    assert [(line.item.slug, line.quantity, line.total_cents) for line in basket.lines] == [
        ("country-sourdough", 1, 850),
        ("butter-croissant", 4, 1500),
    ]
    assert basket.total_cents == 2350


def test_adding_the_same_item_again_adds_to_its_line() -> None:
    basket = Basket()
    basket.add("baguette", 2)
    basket.add("baguette")

    [line] = basket.lines
    assert line.quantity == 3


def test_setting_a_quantity_replaces_it_and_zero_takes_the_item_out() -> None:
    basket = Basket()
    basket.add("cardamom-bun", 5)

    basket.set_quantity("cardamom-bun", 2)
    assert basket.lines[0].quantity == 2

    basket.set_quantity("cardamom-bun", 0)
    assert basket.is_empty


@pytest.mark.parametrize("quantity", [0, -1])
def test_adding_nothing_is_refused(quantity: int) -> None:
    with pytest.raises(BasketError, match="at least one"):
        Basket().add("baguette", quantity)


def test_more_than_the_online_limit_is_refused_with_a_reason() -> None:
    basket = Basket()
    basket.add("butter-croissant", MAX_QUANTITY)

    with pytest.raises(BasketError, match="please call the shop"):
        basket.add("butter-croissant")
    assert basket.lines[0].quantity == MAX_QUANTITY


@pytest.mark.parametrize("quantity", [-1, MAX_QUANTITY + 1])
def test_setting_a_quantity_out_of_range_is_refused(quantity: int) -> None:
    basket = Basket()
    basket.add("baguette")

    with pytest.raises(BasketError):
        basket.set_quantity("baguette", quantity)


def test_items_not_on_the_menu_are_refused() -> None:
    with pytest.raises(UnknownItem):
        Basket().add("rye-croissant")
