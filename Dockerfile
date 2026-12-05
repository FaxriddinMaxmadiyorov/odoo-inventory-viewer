# Image for a hosted Odoo (for example Render). Local development uses docker-compose.yml instead.
FROM odoo:18.0

COPY --chown=odoo:odoo addons /mnt/extra-addons
COPY --chown=odoo:odoo --chmod=755 deploy/start.sh /start.sh
COPY --chown=odoo:odoo deploy/after_init.py /after_init.py

USER odoo
# The stock entrypoint reads PORT as the database port, but hosting platforms use
# PORT for the web server, so start.sh builds the configuration itself.
ENTRYPOINT []
CMD ["/start.sh"]