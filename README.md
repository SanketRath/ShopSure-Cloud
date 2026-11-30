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

## Jenkins and Terraform EC2 demo

The assignment pipeline runs on a temporary Ubuntu EC2 instance. Terraform provisions the instance, security group, and SSH key. The EC2 startup script installs Jenkins, Java, and Docker. Jenkins reads this repository's `Jenkinsfile`, runs the backend tests, builds the frontend and backend images, runs the containers on EC2, and checks the API health endpoint.

### Before provisioning

1. Configure AWS credentials locally for Terraform. Do not put AWS access keys in this repository.
2. Copy `terraform/terraform.tfvars.example` to `terraform/terraform.tfvars` and replace `admin_cidr` with your public IPv4 address followed by `/32`.
3. From the `terraform` directory run `terraform init`, `terraform plan`, and `terraform apply`.
4. Open the Jenkins URL from Terraform's outputs. Finish Jenkins setup, then create a Pipeline job using **Pipeline script from SCM**, this repository, the `main` branch, and script path `Jenkinsfile`.
5. Run **Build Now**. Jenkins also polls the repository for changes about every two minutes.
6. After collecting evidence, run `terraform destroy` from the same directory and confirm that the EC2 instance is terminated.

Terraform state, generated SSH keys, and `.tfvars` files are excluded from Git. Keep them private and do not commit them.

The separate [KUBERNETES.md](KUBERNETES.md) guide describes the local Minikube demonstration.

