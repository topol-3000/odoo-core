# Local development

Two loops: a fast **image-only** loop (compose), and the full **provisioner +
Coolify** integration loop.

## 1. Image-only smoke (no Coolify, no provisioner)

Exercises the image and the env contract on your machine.

```bash
cp .env.example .env        # optional; tweak ODOO_MODULES etc.
make smoke                  # build, start odoo + postgres, wait for /web/health
# → open http://localhost:8069  (admin@example.com / change-me-locally)
make logs                   # tail Odoo
make smoke-down             # tear down + drop volumes
```

First boot installs `base,platform_entitlements,crm,sale,project`, so allow a
couple of minutes before health passes.

What to verify:

- `/web/health` returns 200.
- Login works with `ODOO_ADMIN_EMAIL` / `ODOO_ADMIN_PASSWORD`.
- Apps menu shows CRM, Sales, Project installed.
- Creating internal users beyond `ODOO_SEAT_CAP` is blocked (seat-cap
  enforcement).

## 2. Full integration loop (provisioner → Coolify → this image)

Iteration-1 target. Prereqs:

- **Coolify** running on a local Ubuntu 24.04 VM (its localhost server is the
  deploy destination). Create an API token (`Keys & Tokens`).
- **platform-infra** up (Postgres + Valkey) for the provisioner.
- **provisioner** configured with `DEPLOYMENT_ADAPTER=coolify` and the Coolify
  API URL/token, with `ODOO_BASE_IMAGE=ghcr.io/topol-3000/odoo-core:17-0.1.0`.

Flow:

```bash
# in odoo-core
make build && make push                 # publish the image to GHCR

# in provisioner (see its docs/local-development.md)
make run                                # start the worker with the Coolify adapter
valkey-cli XADD events.subscription '*' envelope '<subscription.activated ...>'
```

Expected: the provisioner converges `deploying → configuring → ready`, Coolify
shows a running app + Postgres for the instance, the Odoo URL serves the
installed modules, and an `instance.provisioned` envelope lands on
`events.instance`.

> The image is identical in both loops — only *who runs it* differs (compose vs
> Coolify). That is the contract holding.

## Building / tagging

```bash
make build                              # ghcr.io/topol-3000/odoo-core:17-0.1.0 (+ :17)
make build IMAGE_VERSION=0.2.0          # bump the image version
make build ODOO_VERSION=18              # try a different Odoo base
```
