# platform_entitlements

The platform's "entitlements client" — a small Odoo module installed in **every**
customer instance (PRD §5.6). It is baked into the `odoo-core` image at
`/mnt/extra-addons/platform_entitlements` and always installed by the entrypoint.

## What it does (iteration 1)

- **Install-time config** (`hooks.post_init_configure`): reads the container
  environment (the [image contract](../../docs/image-contract.md)) and stores
  `seat_cap`, optional `api_url`, and optional `instance_token` as
  `ir.config_parameter`; applies the adapter-generated admin email/password.
- **Seat-cap enforcement** (`models/res_users.py`): blocks creating or
  activating internal users beyond the entitled seat count (`0` = unlimited).

## Not yet (later iterations)

- Live entitlement sync (poll/push from `platform-api` via `api_url` +
  `instance_token`).
- Module-access enforcement (gate features by active module entitlements).
- A scheduled audit (`ir.cron`) reconciling state with the platform.

These are deliberately deferred; the parameters they need are already captured
at install time.
