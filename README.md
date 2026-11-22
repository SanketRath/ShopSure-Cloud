# ShopSure

A multi-page shopping demo for a software testing project. It has a React storefront, a FastAPI API, session-cookie login, hashed passwords, product browsing, cart management, simulated checkout, and order history.

## Current phase

**Users, sessions, carts, and orders are held in temporary in-memory stores**, so they reset when the API process restarts. This project has no database connection. Passwords are never stored as plain text: the demo hashes them with Argon2. Login uses a random, server-side session ID in an HttpOnly cookie; sessions expire after one hour.

The checkout is a sample transaction only. It does not connect to a payment provider or accept card numbers.

## Run locally

### Backend (PowerShell)

```powershell
cd .\backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Interactive API docs: http://localhost:8000/docs

### Frontend (second terminal)

```powershell
cd .\frontend
npm install
npm run dev
```

Open the local Vite URL printed in the terminal. The API defaults to http://localhost:8000; set `VITE_API_URL` in the frontend environment if needed.

## Pages

- `/` Home, search, category filtering, product cards
- `/products/{product_id}` Product detail page
- `/register` Registration
- `/login` Login
- `/cart` Authenticated cart with quantity controls
- `/checkout` Shipping details and simulated payment choice
- `/order-success` Confirmation
- `/orders` Order history

## API routes

- `POST /api/auth/register`, `POST /api/auth/login`, `GET /api/auth/me`, `POST /api/auth/logout`
- `GET /api/products`, `GET /api/products/{product_id}`
- `GET /api/cart`, `POST /api/cart/items/{product_id}`, `PUT /api/cart/items/{product_id}`, `DELETE /api/cart/items/{product_id}`
- `POST /api/checkout`, `GET /api/orders`, `GET /api/orders/{order_id}`
- `GET /api/health`

Tests live in `backend/tests` and use pytest.

## Local Docker and Kubernetes demo

For Docker image builds and a local Minikube deployment, follow [KUBERNETES.md](KUBERNETES.md). This setup runs locally and does not publish images or source code.
