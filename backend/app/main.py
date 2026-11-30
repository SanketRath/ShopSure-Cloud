from datetime import datetime, timedelta, timezone
from decimal import Decimal
import secrets
from typing import Annotated
from uuid import uuid4

from fastapi import Cookie, Depends, FastAPI, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from pwdlib import PasswordHash
from pydantic import BaseModel, Field

app = FastAPI(title="ShopSure API", version="0.2.0")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

# Demo-only in-memory stores.
USERS: dict[str, dict] = {}
CARTS: dict[str, dict[str, int]] = {}
ORDERS: dict[str, dict] = {}
SESSIONS: dict[str, dict] = {}
PRODUCTS = [
    {"id":"p1","name":"Everyday Backpack","category":"Bags","description":"A durable carry-all for commutes and weekend plans.","price":39.99,"rating":4.7,"reviews":1248,"stock":12,"image":"https://images.unsplash.com/photo-1553062407-98eeb64c6a62?auto=format&fit=crop&w=1000&q=85"},
    {"id":"p2","name":"Insulated Water Bottle","category":"Kitchen","description":"Keep your drink cold through long days out.","price":18.50,"rating":4.5,"reviews":892,"stock":20,"image":"https://images.unsplash.com/photo-1602143407151-7111542de6e8?auto=format&fit=crop&w=1000&q=85"},
    {"id":"p3","name":"Minimal Desk Lamp","category":"Home","description":"A warm, adjustable light for focused evenings.","price":27.00,"rating":4.6,"reviews":573,"stock":8,"image":"https://images.unsplash.com/photo-1507473885765-e6ed057f782c?auto=format&fit=crop&w=1000&q=85"},
    {"id":"p4","name":"Wireless Headphones","category":"Electronics","description":"Comfortable everyday sound with a clean design.","price":64.99,"rating":4.4,"reviews":2107,"stock":14,"image":"https://images.unsplash.com/photo-1505740420928-5e560c06d30e?auto=format&fit=crop&w=1000&q=85"},
    {"id":"p5","name":"Classic Canvas Sneakers","category":"Fashion","description":"Lightweight canvas sneakers for daily wear.","price":44.00,"rating":4.3,"reviews":731,"stock":9,"image":"https://images.unsplash.com/photo-1542291026-7eec264c27ff?auto=format&fit=crop&w=1000&q=85"},
    {"id":"p6","name":"Ceramic Coffee Set","category":"Kitchen","description":"A simple two-piece set for your morning ritual.","price":32.00,"rating":4.8,"reviews":416,"stock":6,"image":"https://images.unsplash.com/photo-1514228742587-6b1558fcca3d?auto=format&fit=crop&w=1000&q=85"},
    {"id":"p7","name":"Everyday Cotton T-Shirt","category":"Fashion","description":"A soft, breathable cotton tee for easy everyday layering.","price":22.00,"rating":4.5,"reviews":384,"stock":18,"image":"https://images.unsplash.com/photo-1521572163474-6864f9cf17ab?auto=format&fit=crop&w=1000&q=85"},
    {"id":"p8","name":"Classic Analog Watch","category":"Accessories","description":"A clean, timeless watch with a comfortable everyday strap.","price":58.00,"rating":4.6,"reviews":529,"stock":11,"image":"https://images.unsplash.com/photo-1523275335684-37898b6baf30?auto=format&fit=crop&w=1000&q=85"},
    {"id":"p9","name":"Polarized Sunglasses","category":"Accessories","description":"Lightweight sunglasses for bright days outdoors.","price":35.50,"rating":4.4,"reviews":296,"stock":15,"image":"https://images.unsplash.com/photo-1511499767150-a48a237f0083?auto=format&fit=crop&w=1000&q=85"},
    {"id":"p10","name":"Compact Everyday Wallet","category":"Accessories","description":"A slim wallet with space for your daily essentials.","price":24.99,"rating":4.3,"reviews":217,"stock":22,"image":"https://images.unsplash.com/photo-1627123424574-724758594e93?auto=format&fit=crop&w=1000&q=85"},
    {"id":"p11","name":"Soft Knit Throw Pillow","category":"Home","description":"A cozy accent pillow to add texture to your favorite space.","price":29.00,"rating":4.7,"reviews":402,"stock":13,"image":"https://images.unsplash.com/photo-1584100936595-c0654b55a2e2?auto=format&fit=crop&w=1000&q=85"},
    {"id":"p12","name":"Small Indoor Green Plant","category":"Home","description":"A cheerful potted plant to bring a little green indoors.","price":19.50,"rating":4.6,"reviews":318,"stock":10,"image":"https://images.unsplash.com/photo-1485955900006-10f4d324d411?auto=format&fit=crop&w=1000&q=85"},
    {"id":"p13","name":"Stainless Steel Chef Knife","category":"Kitchen","description":"A versatile kitchen knife for everyday meal preparation.","price":42.00,"rating":4.8,"reviews":611,"stock":7,"image":"https://images.unsplash.com/photo-1593618998160-e34014e67546?auto=format&fit=crop&w=1000&q=85"},
    {"id":"p14","name":"Portable Bluetooth Speaker","category":"Electronics","description":"Compact wireless sound for your desk, kitchen, or patio.","price":49.99,"rating":4.5,"reviews":743,"stock":16,"image":"https://images.unsplash.com/photo-1608043152269-423dbba4e7e1?auto=format&fit=crop&w=1000&q=85"},
    {"id":"p15","name":"Grip-Texture Yoga Mat","category":"Fitness","description":"A supportive non-slip mat for stretching and home workouts.","price":31.00,"rating":4.6,"reviews":267,"stock":12,"image":"https://images.unsplash.com/photo-1592432678016-e910b452f9a2?auto=format&fit=crop&w=1000&q=85"},
    {"id":"p16","name":"Lightweight Running Shoes","category":"Fashion","description":"Cushioned everyday trainers for walks and light runs.","price":72.00,"rating":4.4,"reviews":956,"stock":9,"image":"https://images.unsplash.com/photo-1542291026-7eec264c27ff?auto=format&fit=crop&w=1000&q=85"},
]
SESSION_COOKIE = "shopsure_session"
SESSION_DURATION = timedelta(hours=1)
password_hasher = PasswordHash.recommended()

class RegisterIn(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: str = Field(min_length=5, max_length=254, pattern=r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
    password: str = Field(min_length=8, max_length=128)

class LoginIn(BaseModel):
    email: str
    password: str

class CartLineIn(BaseModel):
    quantity: int = Field(ge=1, le=99)

class CheckoutIn(BaseModel):
    shipping_name: str = Field(min_length=2, max_length=100)
    address: str = Field(min_length=5, max_length=250)
    city: str = Field(min_length=2, max_length=100)
    postal_code: str = Field(min_length=3, max_length=20)
    payment_method: str = Field(pattern=r"^(card|cash_on_delivery)$")

def create_session(user_id: str, response: Response) -> None:
    session_id = secrets.token_urlsafe(32)
    SESSIONS[session_id] = {"user_id": user_id, "expires_at": datetime.now(timezone.utc) + SESSION_DURATION}
    response.set_cookie(SESSION_COOKIE, session_id, max_age=int(SESSION_DURATION.total_seconds()), httponly=True, secure=False, samesite="lax", path="/")

def get_current_user(session_id: Annotated[str | None, Cookie(alias=SESSION_COOKIE)] = None):
    session = SESSIONS.get(session_id or "")
    if session is None or session["expires_at"] <= datetime.now(timezone.utc):
        SESSIONS.pop(session_id or "", None)
        raise HTTPException(status_code=401, detail="Sign in required")
    user = USERS.get(session["user_id"])
    if user is None:
        SESSIONS.pop(session_id or "", None)
        raise HTTPException(status_code=401, detail="Account no longer exists")
    return user

def public_user(user: dict) -> dict:
    return {"id": user["id"], "name": user["name"], "email": user["email"]}

def calculate_cart(user_id: str) -> dict:
    lines = CARTS.get(user_id, {})
    items = []
    subtotal = Decimal("0.00")
    for product_id, quantity in lines.items():
        product = next(p for p in PRODUCTS if p["id"] == product_id)
        items.append({"product": product, "quantity": quantity})
        subtotal += Decimal(str(product["price"])) * quantity
    return {"items": items, "subtotal": float(subtotal), "item_count": sum(lines.values())}

@app.get("/api/health", tags=["system"])
def health_check():
    return {"status": "ok", "service": "shopsure-api"}

@app.post("/api/auth/register", status_code=201, tags=["authentication"])
def register_account(payload: RegisterIn, response: Response):
    email = payload.email.strip().lower()
    if any(user["email"] == email for user in USERS.values()):
        raise HTTPException(status_code=409, detail="An account with this email already exists")
    user = {"id": str(uuid4()), "name": payload.name.strip(), "email": email, "password_hash": password_hasher.hash(payload.password)}
    USERS[user["id"]] = user
    create_session(user["id"], response)
    return {"user": public_user(user)}

@app.post("/api/auth/login", tags=["authentication"])
def login_account(payload: LoginIn, response: Response):
    email = payload.email.strip().lower()
    user = next((item for item in USERS.values() if item["email"] == email), None)
    if user is None or not password_hasher.verify(payload.password, user["password_hash"]):
        raise HTTPException(status_code=401, detail="Email or password is incorrect")
    create_session(user["id"], response)
    return {"user": public_user(user)}

@app.get("/api/auth/me", tags=["authentication"])
def read_my_profile(user: Annotated[dict, Depends(get_current_user)]):
    return public_user(user)

@app.post("/api/auth/logout", status_code=204, tags=["authentication"])
def logout_account(response: Response, session_id: Annotated[str | None, Cookie(alias=SESSION_COOKIE)] = None):
    if session_id:
        SESSIONS.pop(session_id, None)
    response.delete_cookie(SESSION_COOKIE, path="/")
    return None

@app.get("/api/products", tags=["products"])
def browse_products(q: str | None = None, category: str | None = None):
    products = PRODUCTS
    if q:
        term = q.casefold()
        products = [p for p in products if term in p["name"].casefold() or term in p["description"].casefold()]
    if category and category.casefold() != "all":
        products = [p for p in products if p["category"].casefold() == category.casefold()]
    return products

@app.get("/api/products/{product_id}", tags=["products"])
def read_product(product_id: str):
    product = next((p for p in PRODUCTS if p["id"] == product_id), None)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    return product

@app.get("/api/cart", tags=["cart"])
def read_cart(user: Annotated[dict, Depends(get_current_user)]):
    return calculate_cart(user["id"])

@app.put("/api/cart/items/{product_id}", tags=["cart"])
def update_cart_item(product_id: str, payload: CartLineIn, user: Annotated[dict, Depends(get_current_user)]):
    product = next((p for p in PRODUCTS if p["id"] == product_id), None)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    if payload.quantity > product["stock"]:
        raise HTTPException(status_code=409, detail="Requested quantity exceeds available stock")
    CARTS.setdefault(user["id"], {})[product_id] = payload.quantity
    return calculate_cart(user["id"])

@app.post("/api/cart/items/{product_id}", tags=["cart"])
def add_cart_item(product_id: str, payload: CartLineIn, user: Annotated[dict, Depends(get_current_user)]):
    product = next((p for p in PRODUCTS if p["id"] == product_id), None)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found")
    cart = CARTS.setdefault(user["id"], {})
    new_quantity = cart.get(product_id, 0) + payload.quantity
    if new_quantity > product["stock"]:
        raise HTTPException(status_code=409, detail="Requested quantity exceeds available stock")
    cart[product_id] = new_quantity
    return calculate_cart(user["id"])

@app.delete("/api/cart/items/{product_id}", tags=["cart"])
def delete_cart_item(product_id: str, user: Annotated[dict, Depends(get_current_user)]):
    CARTS.setdefault(user["id"], {}).pop(product_id, None)
    return calculate_cart(user["id"])

@app.post("/api/checkout", status_code=201, tags=["checkout"])
def place_demo_order(payload: CheckoutIn, user: Annotated[dict, Depends(get_current_user)]):
    cart = CARTS.get(user["id"], {})
    if not cart:
        raise HTTPException(status_code=400, detail="Your cart is empty")
    items = []
    total = Decimal("0.00")
    for product_id, quantity in cart.items():
        product = next(p for p in PRODUCTS if p["id"] == product_id)
        if quantity > product["stock"]:
            raise HTTPException(status_code=409, detail=f"Insufficient stock for {product['name']}")
        total += Decimal(str(product["price"])) * quantity
        items.append({"product_id": product_id, "name": product["name"], "quantity": quantity, "unit_price": product["price"]})
    for product_id, quantity in cart.items():
        next(p for p in PRODUCTS if p["id"] == product_id)["stock"] -= quantity
    order_id = f"SS-{uuid4().hex[:10].upper()}"
    order = {"id": order_id, "user_id": user["id"], "items": items, "total": float(total), "status": "confirmed", "payment_method": payload.payment_method, "shipping": payload.model_dump(exclude={"payment_method"}), "created_at": datetime.now(timezone.utc).isoformat()}
    ORDERS[order_id] = order
    CARTS[user["id"]] = {}
    return {key: value for key, value in order.items() if key != "user_id"}

@app.get("/api/orders", tags=["orders"])
def list_my_orders(user: Annotated[dict, Depends(get_current_user)]):
    return [{key: value for key, value in order.items() if key != "user_id"} for order in ORDERS.values() if order["user_id"] == user["id"]]

@app.get("/api/orders/{order_id}", tags=["orders"])
def read_my_order(order_id: str, user: Annotated[dict, Depends(get_current_user)]):
    order = ORDERS.get(order_id)
    if order is None or order["user_id"] != user["id"]:
        raise HTTPException(status_code=404, detail="Order not found")
    return {key: value for key, value in order.items() if key != "user_id"}
