"""The order form: choose items, leave a name and a phone number, and send.

Run it with `flask --app orders.app run`. Orders aren't stored yet: the
confirmation page shows the order as the shop would receive it.
"""

from flask import Flask, render_template, request

from orders.basket import MAX_QUANTITY
from orders.menu import MENU, format_price
from orders.order import NAME_MAX_LENGTH, quantity_field, read_order


def create_app() -> Flask:
    app = Flask(__name__)
    app.jinja_env.globals.update(
        format_price=format_price,
        quantity_field=quantity_field,
        max_quantity=MAX_QUANTITY,
        name_max_length=NAME_MAX_LENGTH,
    )

    @app.get("/")
    def order_form() -> str:
        return render_template("order_form.html", menu=MENU, values={}, problems=[])

    @app.post("/order")
    def place_order() -> tuple[str, int]:
        order, problems = read_order(request.form)
        if order is None:
            # Show the form again with what the customer typed, so nothing is lost.
            page = render_template("order_form.html", menu=MENU, values=request.form, problems=problems)
            return page, 400
        return render_template("confirmation.html", order=order), 200

    return app
