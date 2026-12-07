# Acme Bakery: online ordering

Online ordering for Acme Bakery, a **fictional** bakery: customers choose what they'd like and when to pick it up, then collect it at the shop. This repository is a demo for [Portfull](https://github.com/its-bzak/portfull): its pull requests, issues and CI results appear, in plain English, on the bakery's [live status page](https://portfull.purplerock-1631c0cd.centralus.azurecontainerapps.io/projects/acme-bakery). The bakery's website lives in [acme-bakery-website](https://github.com/its-bzak/acme-bakery-website).

## Run the tests

Python 3.12 or later:

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest
```

CI runs them on every push to `main` and on every pull request.

## Try the order form

```bash
flask --app orders.app run
```

Then open http://127.0.0.1:5000. Orders aren't stored or paid for yet: the confirmation page shows the order as the shop would receive it, and customers pay when they collect.

## Layout

- `orders/menu.py`: what can be ordered, with prices in cents, so totals never pick up rounding errors.
- `orders/basket.py`: the basket: quantities (up to 20 of each item online) and the total.
- `orders/order.py`: reads an order from the form (name, phone number, items) and says what to fix, in the customer's words.
- `orders/app.py`: the order form and its confirmation page, with Flask; `orders/templates/` and `orders/static/` hold its pages and styles.
- `tests/`: pytest tests.
