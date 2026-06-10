# Module catalog

The technical names the platform may put in `InstanceSpec.module_set` must
resolve to addons present in this image's `addons_path`. Two sources:

1. **Stock Odoo CE modules** — shipped by the base `odoo:17` image (in
   `/usr/lib/python3/dist-packages/odoo/addons`).
2. **First-party platform addons** — baked from this repo's `addons/` into
   `/mnt/extra-addons`.

## Always installed

| Technical name | Source | Notes |
|---|---|---|
| `base` | stock | Odoo core; implicit. |
| `platform_entitlements` | first-party | The entitlements client; installed in every instance. See [`addons/platform_entitlements`](../addons/platform_entitlements/README.md). |

## Iteration-1 entitlement modules (stock)

Used to prove `module_set` selection without writing custom business logic yet:

| Technical name | What it is |
|---|---|
| `crm` | Leads / pipeline. |
| `sale` | Sales orders / quotations. |
| `project` | Projects / tasks. |

## Adding a first-party module

1. Add it under `addons/<module>/` (standard Odoo module layout).
2. Rebuild the image — it lands in `/mnt/extra-addons` automatically.
3. It's now selectable by putting `<module>` in a catalog SKU's module set in
   `platform-api`. Keep technical names stable; they are the contract with the
   catalog.

> Each first-party module must be installable on a clean DB and pass its own
> tests before a catalog SKU references it.
