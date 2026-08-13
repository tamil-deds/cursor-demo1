# Operations: staging, cutover, backups, cluster moves

This site is designed to live entirely on your Kubernetes cluster. Manifests under `k8s/` use only Kubernetes, cert-manager, and CloudNativePG APIs — no AWS or DigitalOcean resources.

## Cluster prerequisites

Install once per cluster:

- A default StorageClass (EBS, DO Block Storage, local-path, etc.)
- An Ingress controller (`ingressClassName: nginx` in the manifests; change the class if you run Traefik)
- cert-manager
- CloudNativePG operator ([upstream install](https://cloudnative-pg.io/documentation/current/installation_upgrade/))
- `kubectl apply -f k8s/cluster/letsencrypt-issuer.yaml`

Replace placeholder values in:

- `k8s/base/web-secret.yaml` (`DJANGO_SECRET_KEY`, SMTP, and `S3_SECRET_KEY`)
- `k8s/base/minio.yaml` (`MINIO_ROOT_PASSWORD` must equal `S3_SECRET_KEY`)
- `k8s/overlays/*/kustomization.yaml` (`images.newName` for your private registry)

`S3_ACCESS_KEY` / `MINIO_ROOT_USER` default to `bpmbi`. Keep them in sync.

## Staging

```bash
kubectl apply -k k8s/overlays/staging
```

Point `staging.bpmbi.com` at the Ingress address (A/AAAA or CNAME). Confirm:

- https://staging.bpmbi.com loads
- `/healthz` returns `{"status":"ok"}`
- `/admin/` accepts the superuser you create (`kubectl exec` into the web pod and run `python manage.py createsuperuser`)
- Contact form writes a row (`Inquiry` in Django admin at `/django-admin/`)

## Production DNS and TLS cutover

1. Lower TTL on `bpmbi.com` and `www` (300s) a day ahead.
2. `kubectl apply -k k8s/overlays/prod`
3. Wait until the `bpmbi-tls` certificate is Ready.
4. Point `www.bpmbi.com` and apex `bpmbi.com` at the same Ingress load balancer you already use for other cluster apps. The app redirects apex → www when `CANONICAL_HOST=www.bpmbi.com`.
5. Keep WordPress up for a short overlap. Spot-check old URLs; legacy blog paths 301 to `/blogs/`.
6. Submit `https://www.bpmbi.com/sitemap.xml` in Search Console.

## WordPress decommission

After the new site has been live and error-free:

1. Export a final WordPress XML/DB dump and store it offline (content already rewritten in Wagtail; this is an archive).
2. Remove PHP/MySQL hosting, plugins, and the old theme.
3. Cancel the old host only after DNS and Search Console show the new origin.
4. Leave the 301s in Wagtail (`seed_site` installs them) so indexed URLs do not 404.

## Backups (travel with the cluster)

Postgres (CloudNativePG primary service `bpmbi-pg-rw`):

```bash
kubectl -n bpmbi exec -it bpmbi-pg-1 -- \
  pg_dump -U bpmbi bpmbi > bpmbi-$(date +%Y%m%d).sql
```

MinIO media (from a jump pod or `mc` locally tunneled):

```bash
kubectl -n bpmbi port-forward svc/minio 9000:9000
mc alias set bpmbi http://127.0.0.1:9000 bpmbi 'YOUR_MINIO_PASSWORD'
mc mirror bpmbi/bpmbi-media ./media-backup
```

Store dumps somewhere you control (object storage, encrypted disk). They are what you restore on a new cluster.

## Moving the cluster (AWS ↔ DigitalOcean or anywhere else)

1. Take a `pg_dump` and MinIO mirror as above.
2. Build a new cluster with the same prerequisites (StorageClass, Ingress, cert-manager, CloudNativePG operator, ClusterIssuer).
3. `kubectl apply -k k8s/overlays/prod` (same YAML).
4. Restore:

   ```bash
   kubectl -n bpmbi exec -i bpmbi-pg-1 -- psql -U bpmbi bpmbi < bpmbi-YYYYMMDD.sql
   mc mirror ./media-backup bpmbi/bpmbi-media
   ```

5. Recreate `ghcr-pull` and `bpmbi-web` secrets.
6. Flip DNS to the new Ingress address. No application rewrite.

## Creating an editor

```bash
kubectl -n bpmbi exec -it deploy/web -- python manage.py createsuperuser
```

Use `/admin/` for page edits. Contact-form rows are in `/django-admin/contact/inquiry/`.
