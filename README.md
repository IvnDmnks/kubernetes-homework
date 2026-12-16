# Kubernetes Homework (e4phip)

Author: **Ivan Domonkos**, Neptun: **e4phip**

## 1. Application Overview
Two-tier cloud-native web application running on Kubernetes in the `e4phip` namespace:
- **Nginx frontend** (1 replica, NodePort `31121` on node `10.254.0.88`): serves the static HTML page and acts as a reverse proxy to the backend.
- **Python (Flask) backend** (2–5 replicas, HPA): exposes `/api/message`, `/api/info`, `/api/compute`, and `/health`.
- **Python load generator**: runs from the same image in `APP_MODE=load-generator` mode.
- **Helm chart (`e4phiphw`)**: handles installation, upgrade, and uninstallation of the application resources (`webapp` release).

## 2. Architecture
Browser / HTTP client (`http://10.254.0.88:31121`)
  | NodePort 31121
  v
Nginx frontend (1 replica) <-- ConfigMap: nginx.conf, index.html
  | http://python-backend:8080 (ClusterIP Service)
  v
Python backend (2-5 replicas) <-- HPA (target CPU: 50%)
  ^
  | http://python-backend:8080
Python load generator (1 replica) <-- ConfigMap: load-generator-config

## 3. Building the Docker Image
Command:
`docker buildx build --platform linux/amd64 -t ivandmnks/python-homework:1.0 --push python-app/`
The `APP_MODE` environment variable selects `server` or `load-generator`.

## 4. Kubernetes Deployment
Deployed using the manifests in `k8s/` in this order: `python-service`, `python-deployment`, `python-hpa`, `nginx-configmap`, `nginx-deployment`, `nginx-service`. Frontend URL: `http://10.254.0.88:31121`.

## 5. Load Generation
Parameters in the `load-generator-config` ConfigMap: `BACKEND_URL`, `REQUEST_INTERVAL`, `COMPUTE_DURATION`, `CONCURRENT_REQUESTS`.

| Experiment | `REQUEST_INTERVAL` | `COMPUTE_DURATION` | `CONCURRENT_REQUESTS` | Observed Result |
| :--- | :--- | :--- | :--- | :--- |
| Low | `1.0` | `5.0` | `3` | `status=200` responses, ~5s requests, low/moderate load |
| Medium | `0.2` | `5.0` | `3` | Continuous `status=200` batches, backend CPU 202m–443m/Pod (5 replicas) |
| High | `1.0` | `10.0` | `10` | High CPU load, backend CPU 190m–462m/Pod (5 replicas) |

## 6. Resource Management
| Component | CPU request | CPU limit | Memory request | Memory limit |
| :--- | :--- | :--- | :--- | :--- |
| Python backend | `100m` | `500m` | `128Mi` | `256Mi` |
| Load generator | `50m` | `200m` | `64Mi` | `128Mi` |

A **request** guarantees the minimum resources required for Pod scheduling (and serves as the baseline for HPA CPU utilization), while a **limit** caps resource usage (CPU throttling or `OOMKilled` on memory exhaustion).

## 7. HPA
The `python-hpa` configuration sets `minReplicas: 2`, `maxReplicas: 5`, and a `50%` CPU target. Increased CPU utilization under load scales replicas up, and once load drops, the HPA scales back down to `2` replicas.

## 8. Fault Tolerance
When a Python or Nginx Pod is deleted, the **ReplicaSet** managed by the **Deployment** creates a replacement Pod, while the **Service** maintains a stable internal address/DNS endpoint for the active Pods.

## 9. Helm
Install and upgrade: `NAMESPACE=e4phip ./deploy.sh`. Uninstall: `helm uninstall webapp -n e4phip`. Key `values.yaml` sections: `python.*`, `nginx.*`, `loadGenerator.*`.

## 10. Test Results
![Frontend](screenshots/frontend.png)
- Successful communication with the Python backend: `![Backend message](screenshots/api-message.png)`
- At least two distinct backend hostnames: `![Backend info](screenshots/api-info.png)`
- CPU consumption under load (`kubectl top pods`): `![Top pods](screenshots/top-pods.png)`
- HPA scale-up from 2 to more replicas: `![HPA scale up](screenshots/hpa-up.png)`
- HPA scale-down back to 2 replicas: `![HPA scale down](screenshots/hpa-down.png)`
- Successful Helm install and upgrade: `![Helm upgrade](screenshots/helm-upgrade.png)`
