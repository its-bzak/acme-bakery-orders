import pytest

from orders.basket import MAX_QUANTITY
from orders.order import NAME_MAX_LENGTH, format_phone, quantity_field, read_order

A_CUSTOMER = {"name": "Sam Rivera", "phone": "555-010-2233"}


def test_an_order_has_the_customer_and_the_items_they_chose() -> None:
    form = {
        **A_CUSTOMER,
        quantity_field("country-sourdough"): "1",
        quantity_field("butter-croissant"): "4",
        quantity_field("baguette"): "",
        quantity_field("cardamom-bun"): "0",
    }

    order, problems = read_order(form)

    assert problems == []
    assert order.name == "Sam Rivera"
    assert order.phone == "(555) 010-2233"
    assert [(line.item.slug, line.quantity) for line in order.basket.lines] == [
        ("country-sourdough", 1),
        ("butter-croissant", 4),
    ]
    assert order.basket.total_cents == 850 + 4 * 375


def test_extra_spaces_in_the_name_are_tidied() -> None:
    order, _ = read_order({**A_CUSTOMER, "name": "  Sam \t Rivera ", quantity_field("baguette"): " 2 "})

    assert order.name == "Sam Rivera"
    assert order.basket.lines[0].quantity == 2


@pytest.mark.parametrize(
    "typed",
    ["5550102233", "555 010 2233", "(555) 010-2233", "555.010.2233", "+1 555 010 2233", "1-555-010-2233"],
)
def test_phone_numbers_written_any_common_way_are_accepted(typed: str) -> None:
    assert format_phone(typed) == "(555) 010-2233"


@pytest.mark.parametrize(
    "typed",
    [
        "",
        "555-0102",  # too short
        "555-010-22334",  # too long
        "2-555-010-2233",  # 11 digits, not starting with the country code
        "+44 20 7946 0958",
        "call me",
        "555-010-2233 ext 4",
        "５５５０１０２２３３",  # full-width digits
        "5" * 10 + " " * 30,
    ],
)
def test_anything_else_is_not_a_phone_number(typed: str) -> None:
    assert format_phone(typed) is None


def test_every_problem_is_listed_at_once() -> None:
    order, problems = read_order({"name": " ", "phone": "12"})

    assert order is None
    assert problems == [
        "Please enter your name.",
        "Please enter a 10-digit phone number, so we can call you about your order.",
        "Please choose at least one item.",
    ]


def test_a_long_name_is_refused() -> None:
    order, problems = read_order({**A_CUSTOMER, "name": "S" * (NAME_MAX_LENGTH + 1), quantity_field("baguette"): "1"})

    assert order is None
    assert problems == [f"Please keep your name to {NAME_MAX_LENGTH} characters or fewer."]


@pytest.mark.parametrize("typed", ["a few", "-1", "1.5", "1e3", "٣", "1000"])
def test_a_quantity_must_be_a_whole_number(typed: str) -> None:
    order, problems = read_order({**A_CUSTOMER, quantity_field("butter-croissant"): typed})

    assert order is None
    # Only this problem: "choose at least one item" would be confusing here.
    assert problems == [f"Butter croissant: please enter a number from 0 to {MAX_QUANTITY}."]


def test_more_than_the_online_limit_is_a_call_to_the_shop() -> None:
    order, problems = read_order({**A_CUSTOMER, quantity_field("butter-croissant"): str(MAX_QUANTITY + 1)})

    assert order is None
    assert len(problems) == 1
    assert problems[0].startswith(f"We can take up to {MAX_QUANTITY} of each item online.")


def test_the_most_allowed_online_is_accepted() -> None:
    order, _ = read_order({**A_CUSTOMER, quantity_field("butter-croissant"): str(MAX_QUANTITY)})

    assert order.basket.lines[0].quantity == MAX_QUANTITY


def test_fields_that_are_not_on_the_menu_are_ignored() -> None:
    order, problems = read_order({**A_CUSTOMER, "quantity-pizza": "3", quantity_field("baguette"): "1"})

    assert problems == []
    assert [line.item.slug for line in order.basket.lines] == ["baguette"]
