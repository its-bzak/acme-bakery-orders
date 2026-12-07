"""A customer's basket: what they've chosen, how many of each, and the total."""

from dataclasses import dataclass

from orders.menu import MenuItem, find_item

# More than this of one item is a catering order, which the shop takes by phone.
MAX_QUANTITY = 20


class BasketError(ValueError):
    """The change can't be made; the message says why, in words a customer understands."""


@dataclass(frozen=True)
class BasketLine:
    item: MenuItem
    quantity: int

    @property
    def total_cents(self) -> int:
        return self.item.price_cents * self.quantity


class Basket:
    def __init__(self) -> None:
        self._quantities: dict[str, int] = {}  # by slug, in the order first added

    def add(self, slug: str, quantity: int = 1) -> None:
        """Add some of an item; adding more of something already there adds to it."""
        item = find_item(slug)
        if quantity < 1:
            raise BasketError("Choose at least one.")
        new_quantity = self._quantities.get(slug, 0) + quantity
        if new_quantity > MAX_QUANTITY:
            raise BasketError(
                f"We can take up to {MAX_QUANTITY} of each item online. "
                f"For more {item.name.lower()}, please call the shop."
            )
        self._quantities[slug] = new_quantity

    def set_quantity(self, slug: str, quantity: int) -> None:
        """Change how many of an item; 0 takes it out."""
        find_item(slug)
        if quantity == 0:
            self._quantities.pop(slug, None)
            return
        if not 1 <= quantity <= MAX_QUANTITY:
            raise BasketError(f"Choose between 1 and {MAX_QUANTITY}.")
        self._quantities[slug] = quantity

    @property
    def lines(self) -> list[BasketLine]:
        return [BasketLine(find_item(slug), quantity) for slug, quantity in self._quantities.items()]

    @property
    def total_cents(self) -> int:
        return sum(line.total_cents for line in self.lines)

    @property
    def is_empty(self) -> bool:
        return not self._quantities
