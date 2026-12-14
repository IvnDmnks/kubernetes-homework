cat <<'EOF' > README.md
# Kubernetes házi feladat (e4phip)

Készítette: **Ivan Domonkos**, Neptun: **e4phip**

## 1. Alkalmazás áttekintése
Kétrétegű cloud native webalkalmazás Kubernetesen, az `e4phip` névtérben:
- **Nginx frontend** (1 replika, NodePort `31121` a `10.254.0.88` node-on): HTML oldal kiszolgálása és reverse proxy a backend felé.
- **Python (Flask) backend** (2–5 replika, HPA): `/api/message`, `/api/info`, `/api/compute`, `/health`.
- **Python terhelésgenerátor**: ugyanabból az image-ből fut `APP_MODE=load-generator` módban.
- **Helm chart (`e4phiphw`)**: az összes erőforrás telepítése, frissítése és eltávolítása (`webapp` release).

## 2. Architektúra
Böngésző / HTTP kliens (`http://10.254.0.88:31121`)
  | NodePort 31121
  v
Nginx frontend (1 replika) <-- ConfigMap: nginx.conf, index.html
  | http://python-backend:8080 (ClusterIP Service)
  v
Python backend (2-5 replika) <-- HPA (CPU cél: 50%)
  ^
  | http://python-backend:8080
Python load generator (1 replika) <-- ConfigMap: load-generator-config

## 3. Docker image készítése
Parancs:
`docker buildx build --platform linux/amd64 -t ivandmnks/python-homework:1.0 --push python-app/`
Az `APP_MODE` környezeti változó dönt: `server` vagy `load-generator`.

## 4. Kubernetes-telepítés
A `k8s/` mappa manifestjeivel, ebben a sorrendben: `python-service`, `python-deployment`, `python-hpa`, `nginx-configmap`, `nginx-deployment`, `nginx-service`. A frontend: `http://10.254.0.88:31121`.

## 5. Terheléskeltés
A `load-generator-config` ConfigMap paraméterei: `BACKEND_URL`, `REQUEST_INTERVAL`, `COMPUTE_DURATION`, `CONCURRENT_REQUESTS`.

| Kísérlet | `REQUEST_INTERVAL` | `COMPUTE_DURATION` | `CONCURRENT_REQUESTS` | Eredmény |
| :--- | :--- | :--- | :--- | :--- |
| Low | `[érték]` | `[érték]` | `[érték]` | `[eredmény]` |
| Medium | `[érték]` | `[érték]` | `[érték]` | `[eredmény]` |
| High | `[érték]` | `[érték]` | `[érték]` | `[eredmény]` |

## 6. Erőforrás-kezelés
| Komponens | CPU request | CPU limit | Memória request | Memória limit |
| :--- | :--- | :--- | :--- | :--- |
| Python backend | `[érték]` | `[érték]` | `[érték]` | `[érték]` |
| Nginx frontend | `[érték]` | `[érték]` | `[érték]` | `[érték]` |
| Load generator | `[érték]` | `[érték]` | `[érték]` | `[érték]` |

A **request** garantálja a Pod ütemezéséhez szükséges minimális erőforrást (és ehhez viszonyít a HPA), a **limit** pedig a felső korlát (CPU-nál lassítás/throttling, memóriánál `OOMKilled`).

## 7. HPA
A `python-hpa` beállításai: `minReplicas: 2`, `maxReplicas: 5`, CPU cél `50%`. A terhelés hatására emelkedő CPU-kihasználtság skálázza fel a replikákat, a terhelés csökkenése után pedig visszaskáláz `2` replikára.

## 8. Hibatűrés
A Python vagy Nginx Pod törlésekor a **Deployment** által felügyelt **ReplicaSet** új Podot indít, a **Service** pedig stabil belső címet/DNS-t tart fenn az új Podok felé.

## 9. Helm
Telepítés és frissítés: `NAMESPACE=e4phip ./deploy.sh`. Eltávolítás: `helm uninstall webapp -n e4phip`. Főbb `values.yaml` paraméterek: `python.*`, `nginx.*`, `loadGenerator.*`.

## 10. Tesztek eredményei
![Frontend](screenshots/frontend.png)
- Sikeres kommunikáció a Python backenddel: `![Backend message](screenshots/api-message.png)`
- Legalább két különböző backend hostname: `![Backend info](screenshots/api-info.png)`
- CPU-fogyasztás terhelés közben (`kubectl top pods`): `![Top pods](screenshots/top-pods.png)`
- HPA felskálázás 2-ről több replikára: `![HPA scale up](screenshots/hpa-up.png)`
- HPA visszaskálázás 2 replikára: `![HPA scale down](screenshots/hpa-down.png)`
- Sikeres Helm telepítés és upgrade: `![Helm upgrade](screenshots/helm-upgrade.png)`
