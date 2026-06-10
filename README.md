# odoo-core

The **base Odoo image** for the Odoo Entitlements SaaS Platform. Wraps the
official `odoo:17` image with the `platform_entitlements` client and a
contract-driven entrypoint so the provisioner's deployment adapter can boot one
customer's instance from environment variables alone.

This is the artifact `InstanceSpec.odoo_image` points at. It is deliberately
**orchestrator-agnostic** — it knows nothing about Coolify/K8s/compose; whoever
runs it only has to honour the [image contract](docs/image-contract.md).

## Quick start (local smoke)

```bash
cp .env.example .env
make smoke         # build + run odoo & postgres, wait for /web/health
# open http://localhost:8069  (admin@example.com / change-me-locally)
make smoke-down
```

## Layout

```text
odoo-core/
├── Dockerfile                       # FROM odoo:17 + addons + entrypoint + conf
├── docker-compose.yml               # local single-instance smoke (odoo + postgres)
├── Makefile                         # build / push / smoke
├── config/odoo.conf                 # addons_path, proxy_mode, list_db=False …
├── entrypoint/platform-entrypoint.sh# env → idempotent init → exec odoo
├── addons/
│   └── platform_entitlements/       # the entitlements client (every instance)
├── docs/
│   ├── overview.md                  # what this is, where it sits
│   ├── image-contract.md            # ← the env-var seam with the provisioner
│   ├── modules.md                   # technical-name → module catalog
│   └── local-development.md         # both dev loops
├── tests/smoke.sh
└── .github/workflows/build.yml      # build + push to GHCR
```

## Docs

Start with [docs/overview.md](docs/overview.md), then
[docs/image-contract.md](docs/image-contract.md) (the contract with the
provisioner) and [docs/local-development.md](docs/local-development.md).

## Image

`ghcr.io/topol-3000/odoo-core:<odoo-version>-<image-version>` (e.g. `17-0.1.0`),
also tagged `:<odoo-version>` (e.g. `17`).

## Status

Iteration 1: image + `platform_entitlements` (seat-cap enforcement) + stock
entitlement modules (`crm`, `sale`, `project`), deployed via the provisioner's
`CoolifyAdapter` to a local Coolify. Live entitlement sync and module-access
enforcement are later iterations.
