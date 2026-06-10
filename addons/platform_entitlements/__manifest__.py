{
    "name": "Platform Entitlements Client",
    "version": "17.0.1.0.0",
    "summary": "Enforces platform entitlements (seat caps, instance config) per subscription.",
    "description": """
Platform Entitlements Client
============================

The "entitlements client" the SaaS platform installs in every customer Odoo
instance (PRD §5.6). In this first iteration it:

* configures the admin account and stores the seat cap + platform connection
  parameters from the container environment at install time (post_init_hook);
* enforces the seat cap by blocking creation/activation of internal users
  beyond the entitled number.

Future iterations add live entitlement sync (poll/push from platform-api) and
module-access enforcement.
""",
    "category": "Technical",
    "author": "Odoo Entitlements SaaS Platform",
    "website": "https://github.com/topol-3000/odoo-core",
    "license": "LGPL-3",
    "depends": ["base"],
    "data": [],
    "installable": True,
    "application": False,
    "auto_install": False,
    "post_init_hook": "post_init_configure",
}
