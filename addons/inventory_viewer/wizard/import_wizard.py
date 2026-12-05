from odoo import api, fields, models

BASE_URL_PARAMETER = "inventory_viewer.base_url"


class ImportWizard(models.TransientModel):
    """The "Import inventory" dialog: asks for the token and runs the import."""

    _name = "inventory.viewer.import.wizard"
    _description = "Import an inventory by its API token"

    base_url = fields.Char("Application address", required=True, default=lambda self: self._default_base_url())
    api_token = fields.Char("API token", required=True)

    @api.model
    def _default_base_url(self):
        return self.env["ir.config_parameter"].sudo().get_param(BASE_URL_PARAMETER, "")

    def action_import(self):
        self.ensure_one()
        inventory = self.env["inventory.viewer.inventory"].import_from_api(self.base_url, self.api_token)
        return {
            "type": "ir.actions.act_window",
            "res_model": "inventory.viewer.inventory",
            "res_id": inventory.id,
            "view_mode": "form",
            "target": "current",
        }
