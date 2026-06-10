"""Seat-cap enforcement on ``res.users``.

The seat cap is the number of internal (non-portal) users a subscription
entitles the customer to. It is stored as an ``ir.config_parameter`` by the
install hook and refreshed by the platform on entitlement changes.

Enforcement is intentionally simple in this iteration: after any user is
created or (re)activated, the count of active internal users must not exceed
the cap. A cap of ``0`` means unlimited.
"""

import logging

from odoo import _, api, models
from odoo.exceptions import ValidationError

from ..hooks import PARAM_SEAT_CAP

_logger = logging.getLogger(__name__)


class ResUsers(models.Model):
    """Extend ``res.users`` with platform seat-cap enforcement."""

    _inherit = "res.users"

    @api.model_create_multi
    def create(self, vals_list):
        """Create users, then enforce the seat cap.

        Args:
            vals_list: List of value dicts for the users to create.

        Returns:
            The created ``res.users`` recordset.

        Raises:
            ValidationError: If the new active internal user count exceeds the
                entitled seat cap.
        """
        users = super().create(vals_list)
        self._check_seat_cap()
        return users

    def write(self, vals):
        """Write users, then re-check the cap when activation may have changed."""
        result = super().write(vals)
        if "active" in vals or "share" in vals or "groups_id" in vals:
            self._check_seat_cap()
        return result

    @api.model
    def _check_seat_cap(self):
        """Raise if active internal users exceed the entitled seat cap."""
        cap = self._seat_cap()
        if cap <= 0:
            return  # 0 = unlimited
        active_internal = self.env["res.users"].sudo().search_count(
            [("share", "=", False), ("active", "=", True)]
        )
        if active_internal > cap:
            raise ValidationError(
                _(
                    "Seat cap reached: this subscription allows %(cap)s internal "
                    "users (currently %(count)s). Remove a user or upgrade the "
                    "subscription to add more.",
                    cap=cap,
                    count=active_internal,
                )
            )

    @api.model
    def _seat_cap(self):
        """Return the configured seat cap as an int (0 when unset/invalid)."""
        raw = self.env["ir.config_parameter"].sudo().get_param(PARAM_SEAT_CAP, "0")
        try:
            return int(raw)
        except (TypeError, ValueError):
            _logger.warning("invalid seat cap parameter %r; treating as unlimited", raw)
            return 0
