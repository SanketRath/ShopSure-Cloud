import pytest
from fastapi.testclient import TestClient

from app import main

INITIAL_STOCK = {product["id"]: product["stock"] for product in main.PRODUCTS}


@pytest.fixture(autouse=True)
def clean_demo_state():
    main.USERS.clear()
    main.CARTS.clear()
    main.ORDERS.clear()
    main.SESSIONS.clear()
    for product in main.PRODUCTS:
        product["stock"] = INITIAL_STOCK[product["id"]]
    yield
    main.USERS.clear()
    main.CARTS.clear()
    main.ORDERS.clear()
    main.SESSIONS.clear()


@pytest.fixture
def client():
    return TestClient(main.app)


def create_account(client):
    response = client.post("/api/auth/register", json={
        "name": "Taylor Reed", "email": "taylor@example.com", "password": "correct-horse-7"
    })
    assert response.status_code == 201
    return response.json()


def test_health_and_product_routes(client):
    health = client.get("/api/health")
    assert health.status_code == 200
    assert health.json() == {"status": "ok", "service": "shopsure-api"}

    products = client.get("/api/products")
    assert products.status_code == 200
    assert len(products.json()) == len(main.PRODUCTS)

    search = client.get("/api/products", params={"q": "backpack"})
    assert [product["id"] for product in search.json()] == ["p1"]
    category = client.get("/api/products", params={"category": "Kitchen"})
    assert {product["id"] for product in category.json()} == {"p2", "p6", "p13"}

    assert client.get("/api/products/p1").json()["name"] == "Everyday Backpack"
    assert client.get("/api/products/missing").status_code == 404


def test_logout_clears_session_cookie_and_session(client):
    create_account(client)
    session_id = client.cookies.get(main.SESSION_COOKIE)
    assert client.get("/api/auth/me").status_code == 200

    response = client.post("/api/auth/logout")
    assert response.status_code == 204
    assert session_id not in main.SESSIONS
    assert client.get("/api/auth/me").status_code == 401


def test_cart_requires_login(client):
    assert client.get("/api/cart").status_code == 401


def test_cart_item_operations(client):
    create_account(client)
    add = client.post("/api/cart/items/p1", json={"quantity": 2})
    assert add.status_code == 200
    assert add.json()["subtotal"] == 79.98

    update = client.put("/api/cart/items/p1", json={"quantity": 3})
    assert update.status_code == 200
    assert update.json()["item_count"] == 3

    assert client.put("/api/cart/items/p1", json={"quantity": 99}).status_code == 409
    assert client.post("/api/cart/items/missing", json={"quantity": 1}).status_code == 404

    delete = client.delete("/api/cart/items/p1")
    assert delete.status_code == 200
    assert delete.json()["item_count"] == 0


def test_checkout_and_order_history(client):
    create_account(client)
    empty_checkout = client.post("/api/checkout", json={
        "shipping_name": "Taylor Reed", "address": "12 Sample Street",
        "city": "Pune", "postal_code": "411001", "payment_method": "card"
    })
    assert empty_checkout.status_code == 400

    add = client.post("/api/cart/items/p1", json={"quantity": 2})
    assert add.status_code == 200

    order = client.post("/api/checkout", json={
        "shipping_name": "Taylor Reed", "address": "12 Sample Street",
        "city": "Pune", "postal_code": "411001", "payment_method": "card"
    })
    assert order.status_code == 201
    assert order.json()["status"] == "confirmed"
    assert client.get("/api/cart").json()["item_count"] == 0
    assert main.PRODUCTS[0]["stock"] == 10

    orders = client.get("/api/orders")
    assert orders.status_code == 200
    assert orders.json()[0]["id"] == order.json()["id"]
    assert client.get(f"/api/orders/{order.json()['id']}").json()["id"] == order.json()["id"]
    assert client.get("/api/orders/missing").status_code == 404
