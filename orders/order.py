"""Reading an order from the order form: who it's for, how to reach them, and what's in it.

Kept apart from the Flask app, so the rules can be tested without a request.
Orders aren't stored or paid for yet: customers pay when they collect.
"""

import re
from collections.abc import Mapping
from dataclasses import dataclass

from orders.basket import MAX_QUANTITY, Basket, BasketError
from orders.menu import MENU

NAME_MAX_LENGTH = 60

# A quantity as typed: ASCII digits only (str.isdigit() and int() also accept
# other scripts' digits), and short, so int() never reads a huge number.
_QUANTITY = re.compile(r"[0-9]{1,3}")

# A phone number as typed: ASCII digits and what people put around them.
_PHONE = re.compile(r"[0-9 ()+.\-]{1,30}")


@dataclass(frozen=True)
class Order:
    name: str
    phone: str  # formatted: (555) 010-4477
    basket: Basket


def quantity_field(slug: str) -> str:
    """The form field that holds how many of an item the customer wants."""
    return f"quantity-{slug}"


def format_phone(text: str) -> str | None:
    """(555) 010-4477 for a US phone number written any common way; None if it isn't one."""
    if _PHONE.fullmatch(text) is None:
        return None
    digits = re.sub(r"[^0-9]", "", text)
    if len(digits) == 11 and digits.startswith("1"):
        digits = digits[1:]  # the country code
    if len(digits) != 10:
        return None
    return f"({digits[:3]}) {digits[3:6]}-{digits[6:]}"


def read_order(form: Mapping[str, str]) -> tuple[Order | None, list[str]]:
    """The order the form describes; or None, and what to fix, in the customer's words."""
    problems = []

    name = " ".join(form.get("name", "").split())
    if not name:
        problems.append("Please enter your name.")
    elif len(name) > NAME_MAX_LENGTH:
        problems.append(f"Please keep your name to {NAME_MAX_LENGTH} characters or fewer.")

    phone = format_phone(form.get("phone", ""))
    if phone is None:
        problems.append("Please enter a 10-digit phone number, so we can call you about your order.")

    basket = Basket()
    quantity_problems = False
    for item in MENU:  # fields that aren't on the menu are ignored
        text = form.get(quantity_field(item.slug), "").strip()
        if text in ("", "0"):
            continue
        if _QUANTITY.fullmatch(text) is None:
            problems.append(f"{item.name}: please enter a number from 0 to {MAX_QUANTITY}.")
            quantity_problems = True
            continue
        try:
            basket.add(item.slug, int(text))
        except BasketError as error:
            problems.append(str(error))
            quantity_problems = True
    if basket.is_empty and not quantity_problems:
        problems.append("Please choose at least one item.")

    if problems:
        return None, problems
    return Order(name=name, phone=phone, basket=basket), []
