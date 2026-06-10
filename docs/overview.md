# odoo-core — overview

`odoo-core` produces the **base Odoo image** that every customer instance on the
Entitlements SaaS platform runs. It is the artifact `InstanceSpec.odoo_image`
points at.

## What it is

A thin wrapper around the official `odoo:17` image that adds:

- the **`platform_entitlements`** client module, installed in every instance
  (PRD §5.6) — seat-cap enforcement now, live entitlement sync later;
- a **contract-driven entrypoint** that boots an instance from environment
  variables alone (see [image-contract.md](image-contract.md));
- the platform's **first-party addons** as they come online (sold as module
  entitlements; see [modules.md](modules.md)).

## What it is NOT

- **Not a deployment tool.** It contains no Coolify/K8s/compose concepts. The
  provisioner's deployment adapter runs this image; the image is agnostic to
  who runs it. That boundary is what keeps the orchestrator swappable.
- **Not the catalog.** Which modules a given customer gets is decided by their
  subscription/entitlements in `platform-api`; this image only needs to
  *contain* the modules so `ODOO_MODULES` can select them at boot.
- **Not the source of customer custom modules.** Bespoke per-customer modules
  are out of MVP scope (PRD §2.3); first-party platform modules live here.

## Where it sits

```
platform-api  --subscription.activated-->  provisioner (CoolifyAdapter)
                                                  |
                                                  | creates Coolify app from
                                                  v  ghcr.io/topol-3000/odoo-core:<tag>
                                          customer Odoo instance  <-- this image
                                          (+ Coolify-managed Postgres)
```

## Iteration 1 scope

Prove the loop end-to-end: build & publish the image with stock modules
(`crm`, `sale`, `project`) + `platform_entitlements`, and have the provisioner's
`CoolifyAdapter` deploy it to a local Coolify (Ubuntu VM) from a
`subscription.activated` event, reaching `instance.provisioned`. See
[local-development.md](local-development.md).
