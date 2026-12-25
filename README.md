# Car Rental Microservices

Application de location de voitures construite avec Spring Boot, Docker, Kubernetes et Istio.

## Architecture

Trois services communiquent entre eux :

- **car-service** : gère le catalogue de voitures (REST + JPA)
- **rental-service** : gère les locations, appelle car-service et publie des événements dans Redis
- **notification-service** : consomme les événements Redis et stocke les notifications

```
navigateur --> Gateway Istio --/cars-----------> car-service
                              +-/rentals-------> rental-service --> car-service
                              |                       | Redis LPUSH
                              |                  rental-events
                              |                       | Redis BRPOP
                              +-/notifications-> notification-service
```

Chaque service a sa propre base PostgreSQL (`cardb`, `rentaldb`, `notificationdb`).

## Lancer le projet

### En local (sans Docker)

```bash
cd car-service
./gradlew bootRun
curl http://localhost:8080/cars
```

### Avec Kubernetes (minikube)

```bash
minikube start --driver=docker
istioctl install --set profile=demo -y
kubectl label namespace default istio-injection=enabled

kubectl create secret generic postgres-credentials \
  --from-literal=username=carrental \
  --from-literal=password="$(openssl rand -hex 12)"

kubectl apply -f k8s/postgres.yaml -f k8s/redis.yaml
kubectl apply -f car-service/k8s/ -f rental-service/k8s/ -f notification-service/k8s/
kubectl apply -f k8s/gateway.yaml -f k8s/security/

kubectl -n istio-system port-forward svc/istio-ingressgateway 8090:80
```

L'application est alors accessible sur `http://localhost:8090`.

## API

### car-service

| Méthode | URL | Description |
|---|---|---|
| GET | `/cars` | liste toutes les voitures |
| GET | `/cars?available=true` | voitures disponibles |
| GET | `/cars/{plate}` | détail d'une voiture |
| POST | `/cars` | ajouter une voiture |
| PUT | `/cars/{plate}?rent=true` | louer une voiture |
| PUT | `/cars/{plate}?rent=false` | rendre une voiture |

### rental-service

| Méthode | URL | Description |
|---|---|---|
| GET | `/rentals` | liste toutes les locations |
| GET | `/rentals/{id}` | détail d'une location |
| POST | `/rentals` | créer une location |
| PUT | `/rentals/{id}/return` | retourner une voiture |

### notification-service

| Méthode | URL | Description |
|---|---|---|
| GET | `/notifications` | liste des notifications |

## Sécurité

- Conteneurs non-root (UID 10001)
- mTLS strict entre tous les pods via Istio
- RBAC Kubernetes : un ServiceAccount par service sans droits sur l'API
- AuthorizationPolicy : seules les communications nécessaires sont autorisées
- Mot de passe PostgreSQL dans un Secret Kubernetes (non commité)

## Images Docker

Disponibles sur Docker Hub : [yacinelo38](https://hub.docker.com/u/yacinelo38)
