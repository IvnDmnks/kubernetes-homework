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

## Eltávolítás (`helm uninstall`) és névtér
A `helm uninstall` a release-hez tartozó összes Kubernetes-erőforrást törli (Deploymentek, Podok, Service-ek, HPA, ConfigMapek). Maga a névtér (`e4phip`) megmarad, mert nem a chart hozta létre (hanem a `--create-namespace` kapcsoló / korábbi lépés), és a Helm nem törli a névteret — így az `e4phip` névtérben lévő korábbi erőforrások érintetlenek maradnak. Emiatt a `./deploy.sh` futtatásakor a release ugyanúgy újratelepíthető.
