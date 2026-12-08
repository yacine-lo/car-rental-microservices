# Car Rental – projet Programmation distribuée (Master MLSD)

Application de location de voitures en microservices (Spring Boot, Docker, Kubernetes).

## Services

| Service | Rôle | Port |
|---|---|---|
| `car-service` | Catalogue des voitures, location / retour (REST + JPA) | 8080 |
| `rental-service` | Locations (client, dates, prix) ; appelle `car-service` en REST, publie des événements | 8080 |
| `notification-service` | Lit les événements Redis et garde l'historique des notifications | 8080 |
| `redis` | File d'événements `rental-events` | 6379 |
| `postgres` | PostgreSQL, une base par service : `cardb`, `rentaldb`, `notificationdb` | 5432 |

```
navigateur ──> Gateway Istio ──/cars──────────> car-service
                            ├─/rentals───────> rental-service ──REST──> car-service
                            │                        │ LPUSH
                            │                        v
                            │                  Redis "rental-events"
                            │                        │ BRPOP
                            └─/notifications─> notification-service
```

## API car-service

| Méthode | URL | Description |
|---|---|---|
| GET | `/cars` | toutes les voitures |
| GET | `/cars?available=true` | voitures non louées |
| GET | `/cars/{plateNumber}` | une voiture |
| POST | `/cars` | ajouter une voiture `{"plateNumber":"99ZZ00","brand":"BMW","price":90}` |
| PUT | `/cars/{plateNumber}?rent=true` | louer, corps `{"begin":"01/01/2027","end":"10/01/2027"}` |
| PUT | `/cars/{plateNumber}?rent=false` | rendre la voiture |

## 1. Lancer en local (sans Docker)

```bash
cd car-service
./gradlew bootRun
curl http://localhost:8080/cars
curl -X PUT "http://localhost:8080/cars/11AA22?rent=true" -H "Content-Type: application/json" -d '{"begin":"01/01/2027","end":"10/01/2027"}'
```
Console H2 : http://localhost:8080/h2-console (JDBC URL `jdbc:h2:mem:cardb`).

## 2. Image Docker + Docker Hub

```bash
cd car-service
docker build -t yacinelo38/car-service:1.0 .
docker run -p 8080:8080 yacinelo38/car-service:1.0
docker login
docker push yacinelo38/car-service:1.0
```

## 3. Kubernetes (minikube)

Image publiée : `yacinelo38/car-service:1.0` (Docker Hub).
```bash
minikube start --driver=docker
kubectl apply -f car-service/k8s/car-service.yaml
kubectl get pods,svc
kubectl port-forward svc/car-service 8080:8080   # puis http://localhost:8080/cars
# ou : minikube service car-service --url  (laisser le terminal ouvert sur Mac)
```

## 4. Gateway Istio (palier 12/20)

```bash
brew install istioctl
istioctl install --set profile=demo -y
kubectl label namespace default istio-injection=enabled   # ajoute un proxy Envoy à chaque pod
kubectl apply -f car-service/k8s/car-service.yaml -f k8s/gateway.yaml
kubectl rollout restart deployment/car-service
kubectl get pods                                          # car-service doit être 2/2

kubectl -n istio-system port-forward svc/istio-ingressgateway 8090:80
curl http://localhost:8090/cars                           # en-tête "server: istio-envoy"
```
`k8s/gateway.yaml` : la `Gateway` ouvre le port 80 du cluster, le `VirtualService` envoie `/cars` vers `car-service`.

## 5. Deuxième service : rental-service (palier 14/20)

`rental-service` appelle `car-service` en REST (`RestCarClient`, URL donnée par la variable
d'environnement `CAR_SERVICE_URL=http://car-service:8080`, le nom DNS du Service Kubernetes).

| Méthode | URL | Description |
|---|---|---|
| GET | `/rentals` | toutes les locations |
| GET | `/rentals/{id}` | une location |
| POST | `/rentals` | louer `{"plateNumber":"77DD88","customerName":"Yacine","beginDate":"2027-01-01","endDate":"2027-01-05"}` |
| PUT | `/rentals/{id}/return` | rendre la voiture |

```bash
docker build -t yacinelo38/rental-service:1.0 rental-service
docker push yacinelo38/rental-service:1.0
kubectl apply -f rental-service/k8s/rental-service.yaml -f k8s/gateway.yaml

# via la gateway (port-forward 8090 actif)
curl -X POST http://localhost:8090/rentals -H "Content-Type: application/json" \
  -d '{"plateNumber":"77DD88","customerName":"Yacine","beginDate":"2027-01-01","endDate":"2027-01-05"}'
curl http://localhost:8090/cars/77DD88          # "rented": true
curl -X PUT http://localhost:8090/rentals/1/return
```

## 6. Troisième service + événements Redis

Événements : `RENTAL_CREATED` (location créée) et `CAR_RETURNED` (voiture rendue), en JSON :
```json
{"type":"RENTAL_CREATED","rentalId":1,"plateNumber":"11AA22","customerName":"Yacine","totalPrice":500,"timestamp":"..."}
```
- Émetteur : `rental-service` → `RedisRentalEventPublisher` (LPUSH dans la liste `rental-events`).
- Récepteur : `notification-service` → `RedisEventListener` (BRPOP en boucle), puis `GET /notifications`.
- Si `notification-service` est arrêté, les événements restent dans Redis et sont traités au redémarrage.

```bash
docker build -t yacinelo38/rental-service:1.1 rental-service && docker push yacinelo38/rental-service:1.1
docker build -t yacinelo38/notification-service:1.0 notification-service && docker push yacinelo38/notification-service:1.0
kubectl apply -f k8s/redis.yaml -f rental-service/k8s/rental-service.yaml \
  -f notification-service/k8s/notification-service.yaml -f k8s/gateway.yaml

curl http://localhost:8090/notifications

# Tester avec les commandes Redis
kubectl scale deployment/notification-service --replicas=0          # on coupe le récepteur
curl -X POST http://localhost:8090/rentals -H "Content-Type: application/json" \
  -d '{"plateNumber":"55CC66","customerName":"Yacine","beginDate":"2027-03-01","endDate":"2027-03-04"}'
kubectl exec deploy/redis -c redis -- redis-cli LRANGE rental-events 0 -1   # l'événement attend
kubectl scale deployment/notification-service --replicas=1          # il est traité au redémarrage
```

## 7. Base de données PostgreSQL (palier 16/20)

- `k8s/postgres.yaml` : ConfigMap (création des 3 bases),
  PersistentVolumeClaim (disque de 1 Go), Deployment et Service. Le Secret des identifiants
  est créé par `kubectl create secret` (jamais commité).
- Chaque service garde H2 en local et pour les tests ; dans Kubernetes il reçoit
  `DB_URL`, `DB_USER`, `DB_PASSWORD` (lus dans le Secret) et `DDL_AUTO=update`.
- Limites mémoire (`resources`) et `JAVA_TOOL_OPTIONS=-XX:MaxRAMPercentage=70` :
  sans elles les JVM saturent les 4 Go de minikube.
- `readinessProbe` : un pod ne reçoit du trafic qu'une fois Spring démarré.

```bash
# Le mot de passe n'est pas versionné : on crée le Secret à la main
kubectl create secret generic postgres-credentials \
  --from-literal=username=carrental --from-literal=password="$(openssl rand -hex 12)"
kubectl apply -f k8s/postgres.yaml
kubectl apply -f car-service/k8s/car-service.yaml -f rental-service/k8s/rental-service.yaml \
  -f notification-service/k8s/notification-service.yaml

# Voir les données dans PostgreSQL
kubectl exec deploy/postgres -c postgres -- psql -U carrental -d rentaldb -c "select * from rental;"
kubectl exec deploy/postgres -c postgres -- psql -U carrental -d cardb -c "select * from car;"

# Prouver la persistance : on redémarre tout, les données restent
kubectl rollout restart deployment/car-service deployment/rental-service deployment/notification-service deployment/postgres
curl http://localhost:8090/rentals
```

## 8. Sécurité du cluster (palier 18/20)

| Couche | Fichier | Effet |
|---|---|---|
| Conteneurs non-root | `*/Dockerfile`, `securityContext` | utilisateur `app` (UID 10001), pas d'escalade de privilèges, capacités Linux supprimées |
| RBAC Kubernetes | `k8s/security/rbac.yaml` | un ServiceAccount par service, **aucun droit** sur l'API et pas de token monté ; un compte `developer-readonly` en lecture seule (pas de Secrets) |
| mTLS strict | `k8s/security/mtls.yaml` | tout le trafic entre pods est chiffré ; un pod sans proxy Istio est refusé |
| Autorisations Istio | `k8s/security/authorization.yaml` | tout est refusé par défaut, puis on autorise seulement : gateway → services (GET / POST selon le cas), rental-service → car-service (PUT), rental + notification → Redis, les 3 services → PostgreSQL |
| Secrets | `k8s/postgres.yaml` | mot de passe PostgreSQL dans un Secret Kubernetes |

```bash
kubectl apply -f k8s/security/rbac.yaml -f k8s/security/mtls.yaml -f k8s/security/authorization.yaml

# Depuis l'extérieur, modifier une voiture sans passer par rental-service -> 403
curl -X PUT "http://localhost:8090/cars/11AA22?rent=false"

# Pod "pirate" dans le maillage (identité default) -> 403 RBAC: access denied
kubectl run attacker --image=curlimages/curl --restart=Never -- sleep 3600
kubectl exec attacker -c attacker -- curl -s http://car-service:8080/cars

# Pod "pirate" hors du maillage (pas de certificat mTLS) -> connexion refusée
kubectl create namespace outsider
kubectl -n outsider run attacker --image=curlimages/curl --restart=Never -- sleep 3600
kubectl -n outsider exec attacker -- curl -s -m 5 http://car-service.default:8080/cars

# RBAC
kubectl auth can-i get pods    --as=system:serviceaccount:default:rental-service      # no
kubectl auth can-i get pods    --as=system:serviceaccount:default:developer-readonly  # yes
kubectl auth can-i get secrets --as=system:serviceaccount:default:developer-readonly  # no
```
