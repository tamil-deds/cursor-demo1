# AGENTS.md

## Cursor Cloud specific instructions

This repo is a single product: the **BPM BI marketing website**, a Wagtail (Django 6) CMS backed by PostgreSQL. Standard commands live in `Readme.md`; the notes below only cover things that are non-obvious in the Cloud VM.

### Services

- **PostgreSQL 16** — installed natively (not Docker; Docker is not available in this VM). It does **not** auto-start on VM boot. Start it each session with:
  ```bash
  sudo pg_ctlcluster 16 main start   # check with: sudo pg_lsclusters
  ```
  Credentials: user `bpmbi` / password `bpmbi`, on `127.0.0.1:5432`. Databases `bpmbi_dev` and `bpmbi_test` already exist (owned by `bpmbi`).
- **Django / Wagtail web app** — the only app service. Public site + Wagtail admin (`/admin/`) + Django admin (`/django-admin/`). MinIO, nginx, and Gunicorn are only used in the Docker/K8s prod path and are not needed for local dev or tests.

### Running things

- Always activate the virtualenv first: `source .venv/bin/activate` (created by the update script at `.venv/`).
- **There is no dotenv loader** — settings read directly from `os.environ`, so `.env` is only consumed by Docker Compose, not by `runserver`/`pytest`. Export env vars in the shell instead. The defaults in `config/settings/base.py` already point at `bpmbi_dev`/`bpmbi_test` on `127.0.0.1:5432`, so exports are mainly needed to select the environment:
  ```bash
  export DJANGO_ENV=dev   DATABASE_URL=postgres://bpmbi:bpmbi@127.0.0.1:5432/bpmbi_dev    # dev / runserver
  export DJANGO_ENV=test  DATABASE_URL=postgres://bpmbi:bpmbi@127.0.0.1:5432/bpmbi_test   # pytest
  ```
- Dev server: `python manage.py runserver 0.0.0.0:8000` → http://localhost:8000
- Tests: `pytest` (uses `config.settings.test` and reuses the DB via `--reuse-db`).
- System check (lint-equivalent): `python manage.py check`.
- Migrate + seed content on a fresh DB: `python manage.py migrate` then `python manage.py seed_site`.
- A dev superuser was created during setup: `admin` / `admin12345` (only exists if the DB volume is preserved; recreate with `python manage.py createsuperuser` if missing).

### Gotchas

- The `No directory at: /workspace/static/` warning during tests/runserver is harmless in dev (static isn't collected); ignore it.
- `python manage.py createsuperuser --noinput` needs `DJANGO_SUPERUSER_PASSWORD` set in the environment.
