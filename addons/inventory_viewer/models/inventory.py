from datetime import datetime

import requests

from odoo import Command, _, api, fields, models
from odoo.exceptions import UserError

API_PATH = "/api/v1/inventory"
TIMEOUT = 15  # seconds
FIELD_TYPES = ("string", "text", "number", "link", "bool", "select")


class Inventory(models.Model):
    """An inventory imported from the inventory application. Never edited by hand."""

    _name = "inventory.viewer.inventory"
    _description = "Imported inventory"
    _order = "name"

    name = fields.Char("Title", required=True)
    external_id = fields.Integer("ID in the application", required=True)
    description = fields.Text()
    category = fields.Char()
    items_count = fields.Integer("Items")
    source_updated_at = fields.Datetime("Changed in the application")
    imported_at = fields.Datetime("Imported")
    base_url = fields.Char("Application address", required=True)
    api_token = fields.Char("API token", groups="base.group_system")
    field_ids = fields.One2many("inventory.viewer.field", "inventory_id", string="Fields")
    field_count = fields.Integer("Fields count", compute="_compute_field_count")

    _sql_constraints = [
        ("source_unique", "unique(base_url, external_id)", "This inventory is already imported."),
    ]

    @api.depends("field_ids")
    def _compute_field_count(self):
        for inventory in self:
            inventory.field_count = len(inventory.field_ids)

    # ------------------------------------------------------------------ import

    @api.model
    def import_from_api(self, base_url, token):
        """Reads one inventory by its API token and creates or updates its copy here."""
        base_url = (base_url or "").strip().rstrip("/")
        token = (token or "").strip()
        if not base_url or not token:
            raise UserError(_("Enter the application address and the API token."))

        data = self._fetch(base_url, token)
        values = self._values_from_api(data, base_url, token)

        # Users have read access only; the import itself writes as the system.
        inventory = self.sudo().search(
            [("base_url", "=", base_url), ("external_id", "=", values["external_id"])], limit=1
        )
        if inventory:
            inventory.field_ids.unlink()
            inventory.write(values)
        else:
            inventory = self.sudo().create(values)
        return self.browse(inventory.id)

    def action_refresh(self):
        """Imports the same inventory again with the stored token."""
        self.ensure_one()
        source = self.sudo()
        if not source.api_token:
            raise UserError(_("The token is not stored. Import the inventory again."))
        self.import_from_api(source.base_url, source.api_token)
        return True

    @api.model
    def _fetch(self, base_url, token):
        url = base_url + API_PATH
        try:
            response = requests.get(
                url,
                headers={"Authorization": "Bearer %s" % token, "Accept": "application/json"},
                timeout=TIMEOUT,
            )
        except requests.RequestException as error:
            raise UserError(_("Could not reach %(url)s (%(error)s).", url=url, error=type(error).__name__))

        if response.status_code == 401:
            raise UserError(_("The API token was not accepted."))
        if response.status_code != 200:
            raise UserError(_("The application answered with HTTP %s.", response.status_code))
        try:
            data = response.json()
        except ValueError:
            raise UserError(_("The application did not answer with JSON."))
        if not isinstance(data, dict) or not data.get("id") or not data.get("title"):
            raise UserError(_("The answer of the application has an unexpected format."))
        return data

    @api.model
    def _values_from_api(self, data, base_url, token):
        field_values = [
            Command.create(self._field_values(index, field))
            for index, field in enumerate(data.get("fields") or [])
            if isinstance(field, dict)
        ]
        return {
            "name": data["title"],
            "external_id": int(data["id"]),
            "description": data.get("description") or False,
            "category": data.get("category") or False,
            "items_count": data.get("items_count") or 0,
            "source_updated_at": self._parse_time(data.get("updated_at")),
            "imported_at": fields.Datetime.now(),
            "base_url": base_url,
            "api_token": token,
            "field_ids": field_values,
        }

    @api.model
    def _field_values(self, index, field):
        field_type = field.get("type") if field.get("type") in FIELD_TYPES else "other"
        popular = [
            (entry.get("value"), entry.get("count") or 0)
            for entry in field.get("popular") or []
            if isinstance(entry, dict)
        ]
        values = {
            "sequence": index,
            "name": field.get("title") or _("Field"),
            "field_type": field_type,
            "description": field.get("description") or False,
            "filled": field.get("filled") or 0,
            "checked": field.get("checked") or 0,
            "has_numbers": field.get("average") is not None,
            "average": field.get("average") or 0.0,
            "minimum": field.get("min") or 0.0,
            "maximum": field.get("max") or 0.0,
            "popular_values": "\n".join("%s (%s)" % (value, count) for value, count in popular) or False,
        }
        values["summary"] = self._summary(field_type, values, popular)
        return values

    @api.model
    def _summary(self, field_type, values, popular):
        """One line for the list of fields."""
        if field_type == "number":
            if not values["has_numbers"]:
                return _("no values")
            return _(
                "average %(average)s, min %(minimum)s, max %(maximum)s",
                average=self._number(values["average"]),
                minimum=self._number(values["minimum"]),
                maximum=self._number(values["maximum"]),
            )
        if field_type in ("string", "select"):
            return ", ".join("%s (%s)" % (value, count) for value, count in popular[:3]) or _("no values")
        if field_type == "bool":
            return _("checked: %s", values["checked"])
        return _("filled: %s", values["filled"])

    @staticmethod
    def _number(value):
        return ("%.4f" % value).rstrip("0").rstrip(".")

    @staticmethod
    def _parse_time(value):
        """ISO 8601 in UTC ("2026-12-04T13:50:00Z") to the naive UTC datetime Odoo stores."""
        try:
            return datetime.strptime((value or "")[:19], "%Y-%m-%dT%H:%M:%S")
        except ValueError:
            return False
