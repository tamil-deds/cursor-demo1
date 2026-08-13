# BPM BI website

Public site for [BPM BI](https://www.bpmbi.com), rebuilt as a Wagtail (Django) CMS. The whole runtime — app, PostgreSQL, media, TLS — is meant to run on a custom Kubernetes cluster using portable APIs only, so the same manifests work if the cluster moves between AWS, DigitalOcean, or another provider.

## Local development

You need Python 3.12 and Docker (for Postgres).

```bash
cp .env.example .env
docker compose up -d db
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
export DJANGO_ENV=dev DATABASE_URL=postgres://bpmbi:bpmbi@127.0.0.1:5432/bpmbi_dev
python manage.py migrate
python manage.py seed_site
python manage.py createsuperuser
python manage.py runserver
```

- Public site: http://localhost:8000
- Wagtail admin: http://localhost:8000/admin/

`DJANGO_ENV` selects settings: `dev`, `test`, or `prod`. Each environment uses its own `DATABASE_URL`.

## Tests

```bash
docker compose up -d db   # also creates bpmbi_test on first init
export DJANGO_ENV=test DATABASE_URL=postgres://bpmbi:bpmbi@127.0.0.1:5432/bpmbi_test
pytest
```

## Docker image

```bash
docker compose up --build
```

The image listens on port 8080 (nginx in front of Gunicorn). CI builds and pushes `ghcr.io/<github-owner>/bpmbi-web:<git-sha>` on push. Override `IMAGE_REPOSITORY` if you use Harbor or another private registry.

## Kubernetes

Cluster plumbing (install once, still cloud-agnostic):

1. Default StorageClass
2. Ingress controller that implements the Ingress API (nginx or Traefik; manifests set `ingressClassName: nginx`)
3. cert-manager
4. [CloudNativePG operator](https://cloudnative-pg.io/documentation/current/installation_upgrade/)
5. `kubectl apply -f k8s/cluster/letsencrypt-issuer.yaml`

Then:

```bash
# Edit secrets in k8s/base/web-secret.yaml and k8s/base/minio.yaml
# Point kustomize image at your registry
kubectl apply -k k8s/overlays/staging
kubectl apply -k k8s/overlays/prod
```

Create the registry pull secret (do not commit real credentials):

```bash
kubectl create secret docker-registry ghcr-pull \
  --docker-server=ghcr.io \
  --docker-username=YOUR_USER \
  --docker-password=YOUR_PAT \
  --namespace=bpmbi
```

See [docs/operations.md](docs/operations.md) for staging, DNS cutover, WordPress shutdown, and moving the cluster between clouds.
