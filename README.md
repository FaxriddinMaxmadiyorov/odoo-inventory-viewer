# Inventory Viewer for Odoo

An Odoo 18 module that imports an inventory from the inventory application
(https://www.mfakhriddin.uz) by its API token and shows it read-only: the title,
the fields with their types and aggregated values (average, minimum, maximum,
most popular values).

Live instance: https://odoo.mfakhriddin.uz

The instance runs on a free plan and sleeps when idle, so the first request can
take about a minute. A demo account is available on request.

## Use

1. In the inventory application open an inventory > Settings > Generate API token.
2. In Odoo: Inventory Viewer > Import, paste the token, Import.
3. Inventory Viewer > Inventories lists everything imported; a row opens the details,
   a line of the Fields tab opens the aggregated values of that field.
4. "Import again" on the form reads fresh data with the stored token.

The default application address is the system parameter `inventory_viewer.base_url`.

A regular Odoo user can view the imported data and run the import. Only an
administrator can delete imported inventories or see the stored token.

## How it talks to the application

    GET <address>/api/v1/inventory
    Authorization: Bearer <token>

The token selects the inventory, so one token gives access to one inventory only.
Odoo users have read access; records are written only by the import.

The API is part of the inventory application:
https://github.com/FaxriddinMaxmadiyorov/inventory_app

## Structure

    addons/inventory_viewer/
      models/inventory.py          imported inventory and the import itself
      models/inventory_field.py    a field with its aggregated values
      wizard/import_wizard.py      the Import dialog
      views/                       list, form, menu
      security/ir.model.access.csv access rights
      data/config.xml              default application address
    deploy/                        start script for hosting
    Dockerfile                     image for hosting
    docker-compose.yml             local development

## Run locally

    docker compose up -d

Open http://localhost:8069, create a database, then Apps > search for
"Inventory Viewer" > Activate. If it is not in the list, turn on developer mode
(Settings > Developer Tools) and use Apps > Update Apps List.

After changing the module code:

    docker compose restart odoo

and upgrade the module in Apps.

The database password in `docker-compose.yml` is for a local machine only.

## Deploy to Render

The `Dockerfile` differs from the local setup in three ways: the web server
listens on `$PORT`, attachments are stored in the database (the free plan has no
persistent disk) and the database manager is off.

1. Create a Render Postgres database in the same workspace and region as the web service.
2. New > Web Service > this repository, Language: Docker.
3. Environment variables:

   | Name | Value |
   |---|---|
   | `DB_HOST` | internal hostname of the database |
   | `DB_USER`, `DB_PASSWORD` | its user and password |
   | `DB_NAME` | its database name |
   | `ODOO_ADMIN_PASSWORD` | password for the `admin` user |

4. Deploy. The first start creates the database structure and installs the module
   (a few minutes). Log in as `admin` with `ODOO_ADMIN_PASSWORD`.

To upgrade the module after a code change, set `ODOO_UPDATE=1` for one deploy.
