# ShopSure local Kubernetes deployment

This project is prepared for a local Docker + Minikube classroom demonstration. It does not require Docker Hub, a cloud account, or a paid hosting service.

## Build and run

From this project folder in PowerShell:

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

Check the API at `<printed-url>/api/health`. The expected response is `{"status":"ok","service":"shopsure-api"}`.

## Stop and remove

```powershell
kubectl delete -f .\k8s\shopsure.yaml
minikube stop
```

## Demo notes

- The backend has one replica because accounts, sessions, carts, and orders are stored in memory and reset when the API restarts.
- The existing PostgreSQL service in `docker-compose.yml` is not used by the current application.
