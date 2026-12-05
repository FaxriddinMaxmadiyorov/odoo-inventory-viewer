{
    "name": "Inventory Viewer",
    "summary": "Read-only viewer of inventories imported from the inventory application",
    "description": """
Imports an inventory from the inventory application by its API token and shows
its fields with aggregated values (average, minimum, maximum, popular values).
    """,
    "version": "18.0.1.0.0",
    "category": "Inventory",
    "author": "Fakhriddin Makhmadiyorov",
    "license": "LGPL-3",
    "depends": ["base"],
    "data": [
        "security/ir.model.access.csv",
        "data/config.xml",
        "views/inventory_views.xml",
        "wizard/import_wizard_views.xml",
        "views/menus.xml",
    ],
    "application": True,
    "installable": True,
}
