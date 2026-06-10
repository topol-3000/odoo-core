"""Install-time configuration for the platform entitlements client.

The ``post_init_configure`` hook runs once, when ``platform_entitlements`` is
installed during first-boot initialisation. It reads the container environment
(the image contract — see ``docs/image-contract.md``) and persists the values
Odoo needs as ``ir.config_parameter`` entries, then applies the admin account
the deployment adapter generated.

Secrets (the admin password) arrive via env, are written straight into Odoo's
own credential store, and are never logged or echoed back.
"""

import logging
import os

_logger = logging.getLogger(__name__)

# Config-parameter keys owned by this module.
PARAM_SEAT_CAP = "platform_entitlements.seat_cap"
PARAM_API_URL = "platform_entitlements.api_url"
PARAM_INSTANCE_TOKEN = "platform_entitlements.instance_token"


def post_init_configure(env):
    """Seed entitlement parameters and the admin account from the environment.

    Args:
        env: The Odoo environment provided by the Odoo 17 post-init hook.

    Side effects:
        Writes ``ir.config_parameter`` rows for the seat cap and (optionally)
        the platform API URL + instance token, and updates the admin user's
        login/email/password when supplied.
    """
    params = env["ir.config_parameter"].sudo()

    seat_cap = os.environ.get("ODOO_SEAT_CAP", "0").strip() or "0"
    params.set_param(PARAM_SEAT_CAP, seat_cap)

    api_url = os.environ.get("PLATFORM_API_URL", "").strip()
    if api_url:
        params.set_param(PARAM_API_URL, api_url)

    instance_token = os.environ.get("PLATFORM_INSTANCE_TOKEN", "").strip()
    if instance_token:
        params.set_param(PARAM_INSTANCE_TOKEN, instance_token)

    _configure_admin(env)
    _logger.info("platform_entitlements configured (seat_cap=%s)", seat_cap)


def _configure_admin(env):
    """Apply the adapter-supplied admin email and password to the admin user."""
    admin = env.ref("base.user_admin", raise_if_not_found=False)
    if not admin:
        _logger.warning("admin user (base.user_admin) not found; skipping admin setup")
        return

    admin_email = os.environ.get("ODOO_ADMIN_EMAIL", "").strip()
    admin_password = os.environ.get("ODOO_ADMIN_PASSWORD", "").strip()

    values = {}
    if admin_email:
        values["login"] = admin_email
        values["email"] = admin_email
    if admin_password:
        values["password"] = admin_password
    if values:
        admin.write(values)
