from odoo import fields, models


class InventoryField(models.Model):
    """A custom field of an imported inventory with its aggregated values."""

    _name = "inventory.viewer.field"
    _description = "Field of an imported inventory"
    _order = "sequence, id"

    inventory_id = fields.Many2one("inventory.viewer.inventory", required=True, ondelete="cascade", index=True)
    sequence = fields.Integer(default=0)
    name = fields.Char("Title", required=True)
    field_type = fields.Selection(
        [
            ("string", "Single-line text"),
            ("text", "Multi-line text"),
            ("number", "Number"),
            ("link", "Link"),
            ("bool", "Checkbox"),
            ("select", "Choice"),
            ("other", "Other"),
        ],
        string="Type",
        required=True,
        default="other",
    )
    description = fields.Text()
    summary = fields.Char("Aggregated result")

    # Which numbers are filled depends on the type; see the form view.
    filled = fields.Integer("Items with a value")
    checked = fields.Integer("Checked items")
    has_numbers = fields.Boolean()
    average = fields.Float(digits=(16, 4))
    minimum = fields.Float(digits=(16, 4))
    maximum = fields.Float(digits=(16, 4))
    popular_values = fields.Text("Most popular values")
