# Palm & Pistons: online merch shop

Code and data for the Palm & Pistons Shopify store, which sells custom-made merch
(keyrings, magnets, posters, car air fresheners, mousepads and more) to customers in the
UK and Sweden.

The store itself runs on Shopify. This repo holds everything about it that can live as
code:

| Where | What |
| --- | --- |
| `catalog/products.json` | Every product, option, variant, SKU, price (GBP, VAT included) and weight |
| `catalog/collections.json` | The smart collections and the tags that fill them |
| `catalog/shopify-products-import.csv` | The same products as a Shopify import file (generated) |
| `scripts/` | Check the catalogue, push it to Shopify, rebuild the CSV |
| `catalog/images/` | Product mockup images shown in the store |
| `artwork/` | Draws the three designs, the mockups (`generate.py`) and the print files (`print_files.py`) |
| `print/` | Print-ready PDFs and 300 dpi PNGs for every printed product, with sizes in `print/README.md` |
| `tests/` | Tests for the catalogue and scripts |
| `.github/workflows/` | GitHub Actions that check, sync and pull the theme |
| `shopify-theme` branch | The store's theme code, once you run **Pull theme from Shopify** (see below) |
| `docs/launch-checklist.md` | What's left before taking real orders in the UK and Sweden |

## Day-to-day

Change a price, add a product or rename a variant by editing `catalog/products.json`,
then:

```sh
npm run check     # catches typos: duplicate SKUs, bad prices, options that don't match
npm test
npm run csv       # refresh the import CSV
npm run sync      # push to Shopify (needs the secrets below)
```

You can also skip your computer entirely: edit the file on GitHub, then run
**Actions > Sync catalogue to Shopify**. Every push runs **Check catalogue** automatically.

`npm run sync` matches products by handle, so running it again only updates what changed.
It never deletes products. Collections are created if missing and otherwise left alone.

Needs Node.js 20 or newer. There are no dependencies to install.

## One-time setup

Do these after you've saved the store to your Shopify account.

### 1. Let GitHub change products (for the sync)

1. Open Shopify's Dev Dashboard and create an app.
2. Give it the Admin API scopes `read_products`, `write_products`, `read_publications` and
   `write_publications`, release a version, then install it on your store.
3. In this repo, go to **Settings > Secrets and variables > Actions** and add:
   - `SHOPIFY_STORE`: your store's `something.myshopify.com` address
   - `SHOPIFY_CLIENT_ID` and `SHOPIFY_CLIENT_SECRET`: from the app's settings in the Dev Dashboard

To run the sync from your own computer instead, set the same three values as environment
variables.

### 2. Put the theme code in GitHub

1. In your Shopify admin, install the **Theme Access** app (made by Shopify) and create a
   password for yourself.
2. Add it to this repo's Actions secrets as `SHOPIFY_CLI_THEME_TOKEN` (alongside
   `SHOPIFY_STORE` from step 1).
3. Run **Actions > Pull theme from Shopify**. It copies your live theme into the
   `shopify-theme` branch.
4. In Shopify admin go to **Online Store > Themes > Add theme > Connect from GitHub**, pick this
   repo and the `shopify-theme` branch, and publish the theme it creates. Shopify asks you to
   install its GitHub app the first time.

After that, Shopify keeps the branch and the theme in sync both ways: edits in the Shopify
theme editor are committed to the branch, and commits to the branch update the theme.

## About the name and designs

Everything here uses original names and artwork descriptions on purpose. Rockstar Games'
owner, Take-Two, enforces its trademarks, and Shopify removes stores after trademark
complaints, so keep "GTA", "Grand Theft Auto", "Vice City", Rockstar logos and game
characters out of product names, tags, descriptions and images. This isn't legal advice.
