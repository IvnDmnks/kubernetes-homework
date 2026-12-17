# Kubernetes Homework (e4phip)

Author: Iván Domonkos
Neptun: E4PHIP

## 1. Application Overview
Two-tier web application running on Kubernetes in the e4phip namespace:
- Nginx frontend (1 replica, NodePort 31121 on node 10.254.0.88): serves the HTML page and forwards requests to the backend.
- Python (Flask) backend (2-5 replicas via HPA): provides /api/message, /api/info, /api/compute, and /health.
- Python load generator (1 replica): runs from the same image with APP_MODE=load-generator.
- Helm chart (e4phiphw): installs, upgrades, and uninstalls the resources (webapp release).

## 2. Architecture
Browser / HTTP client (http://10.254.0.88:31121)
  -> NodePort 31121 -> Nginx frontend (1 replica) [ConfigMap: nginx.conf, index.html]
  -> http://python-backend:8080 (ClusterIP Service) -> Python backend (2-5 replicas) [HPA: 50% CPU]
  <- http://python-backend:8080 <- Python load generator (1 replica) [ConfigMap: load-generator-config]

## 3. Building the Docker Image
docker buildx build --platform linux/amd64 -t ivandmnks/python-homework:1.0 --push python-app/

APP_MODE selects server or load-generator mode.

## 4. Kubernetes Deployment
Apply manifests in k8s/ in order: python-service, python-deployment, python-hpa, nginx-configmap, nginx-deployment, nginx-service.
Frontend URL: http://10.254.0.88:31121

## 5. Load Generation
ConfigMap parameters in load-generator-config: BACKEND_URL, REQUEST_INTERVAL, COMPUTE_DURATION, CONCURRENT_REQUESTS.

| Experiment | REQUEST_INTERVAL | COMPUTE_DURATION | CONCURRENT_REQUESTS | Observed Result |
| :--- | :--- | :--- | :--- | :--- |
| Low | 1.0 | 5.0 | 3 | status=200 responses, ~5s requests, low/moderate load |
| Medium | 0.2 | 5.0 | 3 | Continuous status=200 batches, backend CPU 202m-443m/Pod (5 replicas) |
| High | 1.0 | 10.0 | 10 | High CPU load, backend CPU 190m-462m/Pod (5 replicas) |

## 6. Resource Management
| Component | CPU request | CPU limit | Memory request | Memory limit |
| :--- | :--- | :--- | :--- | :--- |
| Python backend | 100m | 500m | 128Mi | 256Mi |
| Nginx frontend | 50m | 250m | 64Mi | 128Mi |
| Load generator | 50m | 200m | 64Mi | 128Mi |

Request sets the minimum guaranteed resources for scheduling and serves as the baseline for HPA CPU utilization. Limit sets the upper bound (CPU throttling or OOMKilled on memory limit breach).

## 7. HPA
python-hpa uses minReplicas: 2, maxReplicas: 5, and target averageUtilization: 50% on CPU. Higher load scales replicas up, and lower load scales back down to 2 replicas.

## 8. Fault Tolerance
When a Pod is deleted, the ReplicaSet managed by the Deployment creates a replacement Pod, and the Service keeps routing traffic to healthy Pods.

## 9. Helm
Install / upgrade: NAMESPACE=e4phip ./deploy.sh
Uninstall: helm uninstall webapp -n e4phip
Configurable sections in values.yaml: python.*, nginx.*, loadGenerator.*.

## 10. Test Results
- Local Python container & endpoints: screenshots/01-python-docker-local-test.png
- Docker buildx push & Docker Hub repository: screenshots/02-docker-buildx-push.png, screenshots/03-dockerhub-repo-tag.png
- GitHub repository & cleanup: screenshots/04-github-init-repo.png, screenshots/05-github-dsstore-cleanup.png
- Nginx frontend & backend endpoints: screenshots/06-nginx-curl-idx.png, screenshots/07-frontend-api-message.png, screenshots/08-frontend-api-info.png, screenshots/09-frontend-api-compute.png
- Load generator logs & env: screenshots/10-loadgen-logs-batches.png, screenshots/19-loadgen-env-vars.png, screenshots/20-loadgen-concurrency-10.png, screenshots/30-loadgen-interval-02-top-hpa.png
- Resource usage (kubectl top pods / nodes): screenshots/15-top-pods-and-nodes.png, screenshots/21-top-pods-nodes-hpa-358.png, screenshots/30-loadgen-interval-02-top-hpa.png
- HPA scale-up & scale-down: screenshots/11-hpa-deployment-base.png, screenshots/12-hpa-scale-up-3-pods.png, screenshots/13-hpa-max-5-pods.png, screenshots/14-hpa-scale-down-watch.png, screenshots/21-top-pods-nodes-hpa-358.png, screenshots/30-loadgen-interval-02-top-hpa.png
- Fault tolerance (pod deletion): screenshots/16-failover-delete-pod-nodes.png
- ConfigMap & rolling updates: screenshots/12-hpa-scale-up-3-pods.png, screenshots/13-hpa-max-5-pods.png, screenshots/17-nginx-html-configmap-rollout.png, screenshots/18-backend-rolling-update-v2.png
- Helm lint, template, deploy, upgrade & uninstall: screenshots/22-helm-tree-and-lint.png, screenshots/23-k8s-delete-and-helm-template.png, screenshots/24-helm-template-services.png, screenshots/25-helm-template-loadgen-nginx.png, screenshots/26-helm-template-backend-hpa.png, screenshots/27-helm-deploy-sh-install-v1.png, screenshots/28-helm-list-status-values.png, screenshots/29-helm-upgrade.png, screenshots/31-helm-uninstall-and-reinstall.png