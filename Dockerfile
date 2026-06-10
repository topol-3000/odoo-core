# syntax=docker/dockerfile:1
#
# odoo-core — the base Odoo image for the Entitlements SaaS platform.
#
# Wraps the official Odoo image with the platform_entitlements client and a
# contract-driven entrypoint so the provisioner's deployment adapter can boot
# one customer's instance purely from environment variables.
#
# The runtime contract (env vars → behaviour) is documented in
# docs/image-contract.md and is the seam between this repo and the provisioner.
#
ARG ODOO_VERSION=17
FROM odoo:${ODOO_VERSION}

LABEL org.opencontainers.image.source="https://github.com/topol-3000/odoo-core" \
      org.opencontainers.image.description="Odoo base image for the Entitlements SaaS platform (bundles platform_entitlements)." \
      org.opencontainers.image.licenses="LGPL-3.0"

USER root

# postgresql-client → idempotent first-boot DB check in the entrypoint.
# curl             → container HEALTHCHECK against Odoo's /web/health.
RUN apt-get update \
    && apt-get install -y --no-install-recommends postgresql-client curl \
    && rm -rf /var/lib/apt/lists/*

# First-party addons baked into every instance, plus the platform config and
# the contract-driven entrypoint.
COPY addons/ /mnt/extra-addons/
COPY config/odoo.conf /etc/odoo/odoo.conf
COPY entrypoint/platform-entrypoint.sh /usr/local/bin/platform-entrypoint.sh

RUN chmod +x /usr/local/bin/platform-entrypoint.sh \
    && chown -R odoo:odoo /mnt/extra-addons /etc/odoo/odoo.conf

USER odoo

EXPOSE 8069 8072

HEALTHCHECK --interval=30s --timeout=5s --start-period=180s --retries=5 \
    CMD curl -fsS http://localhost:8069/web/health || exit 1

ENTRYPOINT ["/usr/local/bin/platform-entrypoint.sh"]
# Cleared so the base image's CMD ["odoo"] is not appended to our entrypoint.
CMD []
