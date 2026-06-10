# CLAUDE.md — guidance for Claude Code agents in this repo

Loaded automatically at the start of every session. Tells Claude what this repo
is, how it's organised, and the conventions that matter. Doubles as onboarding
for a human engineer — keep it lean and accurate.

---

## 1. What this repo is

`odoo-core` produces the **base Odoo image** every customer instance on the
**Odoo Entitlements SaaS Platform** runs. It is the artifact
`InstanceSpec.odoo_image` points at (consumed by the `provisioner` repo's
deployment adapter).

It is a **Docker image + a runtime contract**, not a service and not a
deployment tool. It wraps the official `odoo:17` image with:

- the `platform_entitlements` client module (installed in **every** instance —
  PRD §5.6);
- a contract-driven entrypoint that boots one instance from environment
  variables alone;
- first-party platform addons as they come online.

**The cardinal rule: this image is orchestrator-agnostic.** It contains no
Coolify / Kubernetes / compose concepts. Whoever runs it (the provisioner's
`CoolifyAdapter` in production, `docker-compose` for local smoke) only has to
honour [docs/image-contract.md](docs/image-contract.md). Keeping deployment
concepts out of this repo is what keeps the orchestrator swappable — the mirror
image of the rule in the provisioner's `docs/deployment-adapter.md`.

## 2. Source-of-truth docs (read these first)

- [docs/overview.md](docs/overview.md) — what this is, what it is NOT, where it
  sits between platform-api/provisioner and the customer instance. Read first.
- [docs/image-contract.md](docs/image-contract.md) — **the load-bearing doc.**
  The env-var contract that is the seam with the provisioner. Changing it
  changes the adapter on the other side.
- [docs/modules.md](docs/modules.md) — the module catalog: technical names the
  platform may select via `module_set`, and how to add a first-party module.
- [docs/local-development.md](docs/local-development.md) — the two dev loops
  (image-only compose smoke; full provisioner→Coolify integration).

## 3. Tech stack pins

| Concern | Choice |
|---|---|
| Base image | `odoo:17` (official). Bump via `ODOO_VERSION` build arg. |
| Addons language | Python 3 (Odoo 17 framework; `from odoo import ...`). |
| First-party addons | `addons/<module>/` → baked into `/mnt/extra-addons`. |
| Config | `config/odoo.conf` → `/etc/odoo/odoo.conf`. |
| Entrypoint | `entrypoint/platform-entrypoint.sh` (bash, idempotent). |
| DB | Postgres (Coolify-managed per instance; `postgres:16` for local smoke). |
| Registry | `ghcr.io/topol-3000/odoo-core:<odoo>-<image>` (+ `:<odoo>`). |
| Local smoke | `docker compose` (odoo + postgres). |

> Odoo addons follow **Odoo's** conventions, not the sibling Python services'
> (no uv/ruff/pytest harness here). Match the framework: model files under
> `models/`, `__manifest__.py`, hooks in the package, translations via `_()`.

## 4. Repository layout

```text
odoo-core/
├── Dockerfile                        # FROM odoo:17 + addons + entrypoint + conf
├── docker-compose.yml                # local smoke (odoo + postgres)
├── Makefile                          # build / push / smoke
├── config/odoo.conf
├── entrypoint/platform-entrypoint.sh # env → idempotent first-boot init → exec odoo
├── addons/
│   └── platform_entitlements/        # the entitlements client (every instance)
│       ├── __manifest__.py
│       ├── __init__.py               # exposes post_init_configure
│       ├── hooks.py                  # install-time config (admin + params)
│       └── models/res_users.py       # seat-cap enforcement
├── docs/
└── .github/workflows/build.yml       # build + push to GHCR
```

## 5. Conventions Claude should follow

### 5.1 The contract is sacred
Any change to the env vars the entrypoint reads is a change to
[docs/image-contract.md](docs/image-contract.md) **and** the provisioner's
deployment adapter. Update the doc in the same change and call out the
cross-repo impact. Map new vars back to `InstanceSpec` fields where possible.

### 5.2 Keep the image orchestrator-agnostic
No Coolify/K8s/compose specifics in the Dockerfile, `odoo.conf`, entrypoint, or
any addon. The image must run identically under compose and Coolify — that is
the acceptance test for the abstraction.

### 5.3 Idempotent boot
The entrypoint runs on every container start and must converge: first boot
initialises the DB + modules; subsequent boots just start the server. Never
assume a fresh container. Changing the entitled module set on an existing
instance is the provisioner's `update_instance`, not the entrypoint.

### 5.4 Odoo module hygiene
- A module must be installable on a clean DB. Don't reference data/view files in
  `__manifest__.py` unless they exist — a broken manifest fails image init.
- `platform_entitlements` currently ships **no XML data files** on purpose
  (zero load-time failure surface). If you add views/cron/security, add the
  matching `data` entries and an `ir.model.access.csv` for any new model.
- Odoo 17: `post_init_hook` signature is `(env)`. Use `from odoo import _` for
  translations (not `self.env._`, which is 18+).
- Keep technical names stable — they are the contract with the catalog SKUs.

### 5.5 Secrets
The image bakes **no** secrets. `ODOO_ADMIN_PASSWORD` / DB `PASSWORD` are
generated by the deployment adapter and injected as env. Never log them, never
write them into `odoo.conf` or an addon.

### 5.6 Verify before claiming done
There is no unit-test harness yet. "Done" means at least: `make build` succeeds
and `make smoke` reaches `/web/health` with the modules installed. State plainly
if you could not run Docker to verify.

## 6. Common requests you'll get

**"Add a first-party module"** — create `addons/<module>/` (standard layout:
`__manifest__.py`, `__init__.py`, `models/`, optional `views/`,
`security/ir.model.access.csv`). Rebuild — it lands in `/mnt/extra-addons`.
Register its technical name in [docs/modules.md](docs/modules.md). It becomes
selectable once a `platform-api` catalog SKU references it.

**"Add an env var to the contract"** — read it in
`entrypoint/platform-entrypoint.sh` (or in `platform_entitlements/hooks.py` for
in-Odoo config), document it in [docs/image-contract.md](docs/image-contract.md)
with its `InstanceSpec` mapping, and flag the provisioner adapter change.

**"Extend entitlement enforcement"** — work in
`addons/platform_entitlements/`. Seat cap lives in `models/res_users.py`;
install-time config in `hooks.py`. Live sync (poll/push from platform-api) is
the next iteration — the `api_url` / `instance_token` params are already
captured at install.

**"Bump Odoo / build / publish"** — `make build` /
`make build ODOO_VERSION=18 IMAGE_VERSION=0.2.0` / `make push`. Bumping the base
version means re-verifying stock module names and the provisioner's
`ODOO_BASE_IMAGE` setting.

## 7. Pointers outside this repo

- `provisioner/` — consumes this image. Its `DeploymentAdapter` Protocol
  (`ports/deployment_adapter.py`) and `docs/deployment-adapter.md` define
  `InstanceSpec`; the `CoolifyAdapter` translates it into the env contract here.
  Owns all orchestration — none of it belongs in this repo.
- `platform-api/` — owns the catalog. A module entitlement SKU references a
  technical name that must exist in this image's `addons_path`.
- `platform-infra/` — local Postgres/Valkey/Keycloak for the provisioner (not
  needed for this repo's image-only smoke).
- `docs/PRD.md` (repo root of the platform) — §4.4 Odoo instance, §5.5
  provisioning, §5.6 the entitlements client.

---

End of CLAUDE.md. Keep it current when conventions change.
