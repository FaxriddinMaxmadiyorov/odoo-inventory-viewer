#!/bin/sh
# Starts Odoo on a hosting platform.
#
# Required environment variables:
#   DB_HOST, DB_USER, DB_PASSWORD, DB_NAME   PostgreSQL connection (the database must exist and be empty at first)
#   ODOO_ADMIN_PASSWORD                      password of the "admin" user, set when the database is created
# Optional:
#   DB_PORT (5432), DB_SSLMODE (prefer), PORT (8069), ODOO_ADMIN_LOGIN (admin),
#   ODOO_UPDATE=1 to upgrade the module on this start
set -e

: "${DB_HOST:?DB_HOST is not set}"
: "${DB_USER:?DB_USER is not set}"
: "${DB_PASSWORD:?DB_PASSWORD is not set}"
: "${DB_NAME:?DB_NAME is not set}"

CONF="${ODOO_CONF:-/tmp/odoo.conf}"
umask 077
cat > "$CONF" <<EOF
[options]
db_host = $DB_HOST
db_port = ${DB_PORT:-5432}
db_user = $DB_USER
db_password = $DB_PASSWORD
db_name = $DB_NAME
db_sslmode = ${DB_SSLMODE:-prefer}
dbfilter = ^$DB_NAME\$
list_db = False
addons_path = ${ADDONS_PATH:-/mnt/extra-addons}
data_dir = ${DATA_DIR:-/var/lib/odoo}
http_port = ${PORT:-8069}
proxy_mode = True
workers = 0
max_cron_threads = 0
without_demo = all
log_level = warn
EOF

initialized() {
  python3 - <<'PY'
import os, sys, psycopg2
connection = psycopg2.connect(
    host=os.environ["DB_HOST"], port=os.environ.get("DB_PORT", "5432"), user=os.environ["DB_USER"],
    password=os.environ["DB_PASSWORD"], dbname=os.environ["DB_NAME"], sslmode=os.environ.get("DB_SSLMODE", "prefer"),
)
cursor = connection.cursor()
cursor.execute("SELECT to_regclass('public.ir_module_module')")
sys.exit(0 if cursor.fetchone()[0] else 1)
PY
}

if ! initialized; then
  : "${ODOO_ADMIN_PASSWORD:?ODOO_ADMIN_PASSWORD is not set}"
  echo "start.sh: creating the Odoo database structure (takes a few minutes)"
  odoo -c "$CONF" -i base,inventory_viewer --stop-after-init
  odoo shell -c "$CONF" --no-http < "${AFTER_INIT:-/after_init.py}"
  echo "start.sh: database is ready"
elif [ "$ODOO_UPDATE" = "1" ]; then
  echo "start.sh: upgrading inventory_viewer"
  odoo -c "$CONF" -u inventory_viewer --stop-after-init
fi

exec odoo -c "$CONF"