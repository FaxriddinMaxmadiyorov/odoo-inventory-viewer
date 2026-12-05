# Runs once in "odoo shell" right after the database is created (see start.sh).
import os

# The hosting platform has no persistent disk, so attachments (including the compiled
# CSS and JS of the interface) are kept in the database instead of the file store.
env["ir.config_parameter"].set_param("ir_attachment.location", "db")
env["ir.attachment"].force_storage()

# A new database comes with the well-known admin / admin account.
env.ref("base.user_admin").write({
    "login": os.environ.get("ODOO_ADMIN_LOGIN") or "admin",
    "password": os.environ["ODOO_ADMIN_PASSWORD"],
})
env.cr.commit()
print("after_init: attachments are stored in the database, admin password is set")