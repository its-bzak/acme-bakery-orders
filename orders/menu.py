"""What customers can order online.

Prices are whole cents, so adding up an order never picks up floating-point
rounding errors. The names and prices match the website's menu page.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class MenuItem:
    slug: str  # used in forms and URLs
    name: str
    price_cents: int


MENU = (
    MenuItem("country-sourdough", "Country sourdough", 850),
    MenuItem("seeded-rye", "Seeded rye", 700),
    MenuItem("baguette", "Baguette", 400),
    MenuItem("brioche-loaf", "Brioche loaf", 900),
    MenuItem("butter-croissant", "Butter croissant", 375),
    MenuItem("pain-au-chocolat", "Pain au chocolat", 425),
    MenuItem("cardamom-bun", "Cardamom bun", 450),
    MenuItem("almond-croissant", "Almond croissant", 475),
    MenuItem("lemon-drizzle-slice", "Lemon drizzle, by the slice", 450),
    MenuItem("carrot-cake-slice", "Carrot cake, by the slice", 500),
    MenuItem("chocolate-celebration-cake", "Chocolate celebration cake", 4200),
    MenuItem("seasonal-fruit-tart", "Seasonal fruit tart", 2800),
)

_BY_SLUG = {item.slug: item for item in MENU}


class UnknownItem(ValueError):
    """Nothing on the menu has this slug."""


def find_item(slug: str) -> MenuItem:
    try:
        return _BY_SLUG[slug]
    except KeyError:
        raise UnknownItem(f"There's no {slug!r} on the menu.") from None


def format_price(cents: int) -> str:
    """$8.50 for 850."""
    if cents < 0:
        raise ValueError("A price can't be negative.")
    return f"${cents // 100}.{cents % 100:02d}"
