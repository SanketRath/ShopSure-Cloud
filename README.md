# ShopSure

## 1. Project overview

ShopSure is a multi-page shopping demo built for a software testing project. It provides a React storefront backed by a FastAPI API. The application demonstrates user registration and login, product browsing, cart management, a simulated checkout flow, and order history.

This is a demonstration application rather than a production e-commerce system. Checkout is a sample transaction only: it does not connect to a payment provider or accept card numbers.

## 2. Technology stack

| Area | Technology / tool | Purpose |
|---|---|---|
| Frontend | React | Shopping storefront and application pages |
| Frontend tooling | Vite, npm | Frontend development server and package management |
| Backend | Python, FastAPI | Application API |
| Authentication | Argon2, HttpOnly session cookie | Password hashing and session-based login |
| Backend testing | pytest | Automated backend tests |
| Containers | Docker | Build frontend and backend images |
| Local orchestration | Kubernetes, Minikube, kubectl | Deploy and manage the application locally |
| CI/CD | Jenkins | Run tests, build images, deploy containers, and check API health |
| Infrastructure as code | Terraform | Provision the temporary AWS EC2 demonstration environment |
| Cloud infrastructure | AWS EC2, Ubuntu | Host the Jenkins assignment pipeline |

The project README does not specify framework or tool versions.

## 3. Application functionality

### Pages

| Route | Description |
|---|---|
| `/` | Home page with search, category filtering, and product cards |
| `/products/{product_id}` | Product detail page |
| `/register` | User registration |
| `/login` | User login |
| `/cart` | Authenticated cart with quantity controls |
| `/checkout` | Shipping details and simulated payment choice |
| `/order-success` | Order confirmation |
| `/orders` | Order history |

### API routes

- Authentication:
  - `POST /api/auth/register`
  - `POST /api/auth/login`
  - `GET /api/auth/me`
  - `POST /api/auth/logout`
- Products:
  - `GET /api/products`
  - `GET /api/products/{product_id}`
- Cart:
  - `GET /api/cart`
  - `POST /api/cart/items/{product_id}`
  - `PUT /api/cart/items/{product_id}`
  - `DELETE /api/cart/items/{product_id}`
- Checkout and orders:
  - `POST /api/checkout`
  - `GET /api/orders`
  - `GET /api/orders/{order_id}`
- Health:
  - `GET /api/health`

## 4. Authentication and application data

The current phase stores users, sessions, carts, and orders in temporary in-memory stores. These records reset when the API process restarts. The project currently has no database connection.

Passwords are hashed with Argon2 and are not stored as plain text. Login creates a random, server-side session ID that is sent in an HttpOnly cookie. Sessions expire after one hour.

The PostgreSQL service present in `docker-compose.yml` is not used by the current application.

## 5. Testing

Backend tests are located in `backend/tests` and use **pytest**.

The Jenkins assignment pipeline runs the backend tests before building the frontend and backend container images. After deployment, the pipeline checks the API health endpoint.

The project documentation identifies pytest as the test framework but does not list individual test cases or provide test coverage figures.

## 6. Run the application locally

### Backend (PowerShell)

```powershell
cd .\backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Interactive API documentation: <http://localhost:8000/docs>

### Frontend (second terminal)

```powershell
cd .\frontend
npm install
npm run dev
```

Open the local Vite URL printed in the terminal. The API defaults to `http://localhost:8000`; set `VITE_API_URL` in the frontend environment if needed.

## 7. Jenkins and Terraform EC2 demonstration

The assignment pipeline runs on a temporary Ubuntu EC2 instance.

- Terraform provisions the EC2 instance, security group, and SSH key.
- The EC2 startup script installs Jenkins, Java, and Docker.
- Jenkins reads the repository's `Jenkinsfile`.
- Jenkins runs the backend tests, builds the frontend and backend images, runs the containers on EC2, and checks the API health endpoint.

### Before provisioning

1. Configure AWS credentials locally for Terraform. Do not put AWS access keys in this repository.
2. Copy `terraform/terraform.tfvars.example` to `terraform/terraform.tfvars` and replace `admin_cidr` with your public IPv4 address followed by `/32`.
3. From the `terraform` directory, run:

   ```powershell
   terraform init
   terraform plan
   terraform apply
   ```

4. Open the Jenkins URL from Terraform's outputs. Finish Jenkins setup, then create a Pipeline job using **Pipeline script from SCM**, this repository, the `main` branch, and script path `Jenkinsfile`.
5. Run **Build Now**. Jenkins also polls the repository for changes about every two minutes.
6. After collecting evidence, run `terraform destroy` from the same directory and confirm that the EC2 instance is terminated.

Terraform state, generated SSH keys, and `.tfvars` files are excluded from Git. Keep them private and do not commit them.

## 8. Local Docker and Kubernetes deployment

The Kubernetes setup is intended for a local Docker + Minikube classroom demonstration. It does not require Docker Hub, a cloud account, or a paid hosting service.

### Build images and deploy

Run these commands from the project folder in PowerShell:

```powershell
docker build -t shopsure-backend:1.0 .\backend
docker build -t shopsure-frontend:1.0 .\frontend
minikube start --driver=docker
minikube image load shopsure-backend:1.0
minikube image load shopsure-frontend:1.0
kubectl apply -f .\k8s\shopsure.yaml
kubectl get deployments,pods,services
minikube service shopsure-frontend --url
```

Keep the terminal running `minikube service` open. Open the printed URL in a browser. The frontend Nginx server forwards `/api/...` requests to the backend Service inside Kubernetes.

### Verify the API

Check the API at:

```text
<printed-url>/api/health
```

Expected response:

```json
{"status":"ok","service":"shopsure-api"}
```

### Stop and remove the deployment

```powershell
kubectl delete -f .\k8s\shopsure.yaml
minikube stop
```

### Kubernetes demonstration notes

- The backend has one replica because accounts, sessions, carts, and orders are stored in memory and reset when the API restarts.
- The existing PostgreSQL service in `docker-compose.yml` is not used by the current application.
- The setup is a local Minikube demonstration; it does not publish images or source code.
