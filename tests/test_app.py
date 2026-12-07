import pytest
from flask.testing import FlaskClient

from orders.app import create_app
from orders.menu import MENU, format_price


@pytest.fixture
def client() -> FlaskClient:
    app = create_app()
    app.config.update(TESTING=True)
    return app.test_client()


def test_the_form_lists_every_item_with_its_price(client: FlaskClient) -> None:
    response = client.get("/")

    assert response.status_code == 200
    page = response.get_data(as_text=True)
    for item in MENU:
        assert f">{item.name}</label>" in page
        assert f'name="quantity-{item.slug}"' in page
        assert format_price(item.price_cents) in page
    assert 'name="name"' in page
    assert 'name="phone"' in page


def test_an_order_shows_its_lines_and_total(client: FlaskClient) -> None:
    response = client.post(
        "/order",
        data={
            "name": "Sam Rivera",
            "phone": "555-010-2233",
            "quantity-country-sourdough": "1",
            "quantity-butter-croissant": "4",
            "quantity-baguette": "",
        },
    )

    assert response.status_code == 200
    page = response.get_data(as_text=True)
    assert "Thank you, Sam Rivera" in page
    assert "(555) 010-2233" in page
    assert "Country sourdough" in page
    assert "$15.00" in page  # 4 butter croissants
    assert "$23.50" in page  # the total
    assert "Baguette" not in page


def test_problems_are_listed_and_what_was_typed_is_kept(client: FlaskClient) -> None:
    response = client.post("/order", data={"name": "Sam", "phone": "12", "quantity-cardamom-bun": "3"})

    assert response.status_code == 400
    page = response.get_data(as_text=True)
    assert "Please enter a 10-digit phone number" in page
    assert 'value="Sam"' in page
    assert 'value="12"' in page
    assert 'value="3"' in page


def test_an_empty_order_is_refused(client: FlaskClient) -> None:
    response = client.post("/order", data={"name": "Sam", "phone": "5550102233"})

    assert response.status_code == 400
    assert "Please choose at least one item." in response.get_data(as_text=True)


def test_what_customers_type_is_shown_as_text(client: FlaskClient) -> None:
    name = '<b>Sam</b> "quoted"'
    confirmed = client.post("/order", data={"name": name, "phone": "5550102233", "quantity-baguette": "1"})
    refused = client.post("/order", data={"name": name, "phone": "nope"})

    for response in (confirmed, refused):
        page = response.get_data(as_text=True)
        assert "<b>Sam</b>" not in page
        assert "&lt;b&gt;Sam&lt;/b&gt;" in page
    assert 'value="&lt;b&gt;Sam&lt;/b&gt; &#34;quoted&#34;"' in refused.get_data(as_text=True)


def test_the_order_is_sent_with_post_only(client: FlaskClient) -> None:
    assert client.get("/order").status_code == 405
