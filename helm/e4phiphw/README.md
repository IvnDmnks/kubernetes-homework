# e4phiphw Helm chart

Kétrétegű webalkalmazást (Nginx frontend + Python backend, HPA és terhelésgenerátor) telepít.

## Főbb `values.yaml` paraméterek
- `python.image.repository`, `python.image.tag`, `python.replicas`, `python.service.port`, `python.resources`
- `python.hpa.minReplicas`, `python.hpa.maxReplicas`, `python.hpa.targetCPUUtilizationPercentage`
- `nginx.image.repository`, `nginx.image.tag`, `nginx.replicas`, `nginx.service.nodePort`, `nginx.resources`
- `loadGenerator.replicas`, `loadGenerator.resources`, `loadGenerator.config.*`

## Használat
- Telepítés / frissítés: `NAMESPACE=e4phiphw ./deploy.sh` vagy `helm upgrade --install webapp ./helm/e4phiphw -n e4phiphw --create-namespace`
- Eltávolítás: `helm uninstall webapp -n e4phiphw`
