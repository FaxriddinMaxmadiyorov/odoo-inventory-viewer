# Inventory Viewer for Odoo

An Odoo 18 module that imports an inventory from the inventory application
(https://www.mfakhriddin.uz) by its API token and shows it read-only: the title,
the fields with their types and aggregated values (average, minimum, maximum,
most popular values).

## Run locally

    docker compose up -d

Open http://localhost:8069, create a database, then Apps > search for
"Inventory Viewer" > Activate. If it is not in the list, turn on developer mode
(Settings > Developer Tools) and use Apps > Update Apps List.

After changing the module code:

    docker compose restart odoo

and upgrade the module in Apps (or start Odoo with `-u inventory_viewer`).

## Use

1. In the inventory application open an inventory > Settings > Generate API token.
2. In Odoo: Inventory Viewer > Import, paste the token, Import.
3. Inventory Viewer > Inventories lists everything imported; a row opens the details,
   a line of the Fields tab opens the aggregated values of that field.
4. "Import again" on the form reads fresh data with the stored token.

The default application address is the system parameter `inventory_viewer.base_url`.

## How it talks to the application

    GET <address>/api/v1/inventory
    Authorization: Bearer <token>

The token selects the inventory, so one token gives access to one inventory only.
