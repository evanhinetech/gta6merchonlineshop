#!/usr/bin/env node
// Pushes catalog/products.json and catalog/collections.json to a Shopify store.
//
// Products are created or updated by handle, so running this again is safe.
// Collections are created if missing; existing ones are left alone.
// Everything is published to the Online Store.
//
// Needs these environment variables:
//   SHOPIFY_STORE          e.g. palm-and-pistons.myshopify.com
//   SHOPIFY_CLIENT_ID      } from an app made in Shopify's Dev Dashboard and installed on the
//   SHOPIFY_CLIENT_SECRET  } store, with the scopes read_products, write_products,
//                            read_publications, write_publications
// or, for an older app created in the Shopify admin:
//   SHOPIFY_ADMIN_TOKEN    its Admin API access token
//
// Usage: node scripts/sync-catalog.mjs [--dry-run]

import { loadCatalog, validateCatalog, toProductSetInput } from "./lib/catalog.mjs";

const API_VERSION = process.env.SHOPIFY_API_VERSION ?? "2026-10";
const dryRun = process.argv.includes("--dry-run");

const catalog = await loadCatalog();
const errors = validateCatalog(catalog);
if (errors.length) {
  console.error("Fix the catalogue before syncing:");
  for (const e of errors) console.error(`  - ${e}`);
  process.exit(1);
}

if (dryRun) {
  for (const p of catalog.products.products) {
    console.log(`[dry run] would create/update product ${p.handle} (${p.variants.length} variants)`);
  }
  for (const c of catalog.collections.collections) {
    console.log(`[dry run] would create collection ${c.handle} if missing (tags: ${c.tags.join(", ")})`);
  }
  process.exit(0);
}

const store = process.env.SHOPIFY_STORE?.replace(/^https?:\/\//, "").replace(/\/$/, "");
const { SHOPIFY_CLIENT_ID: clientId, SHOPIFY_CLIENT_SECRET: clientSecret } = process.env;
if (!store || !(process.env.SHOPIFY_ADMIN_TOKEN || (clientId && clientSecret))) {
  console.error(
    "Set SHOPIFY_STORE plus either SHOPIFY_CLIENT_ID and SHOPIFY_CLIENT_SECRET (Dev Dashboard app) " +
      "or SHOPIFY_ADMIN_TOKEN (older admin-created app). See README.md.",
  );
  process.exit(1);
}

// Apps made in Shopify's Dev Dashboard swap their client ID and secret for a token
// that lasts 24 hours (the client credentials grant).
async function getToken() {
  if (process.env.SHOPIFY_ADMIN_TOKEN) return process.env.SHOPIFY_ADMIN_TOKEN;
  const res = await fetch(`https://${store}/admin/oauth/access_token`, {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded", Accept: "application/json" },
    body: new URLSearchParams({ grant_type: "client_credentials", client_id: clientId, client_secret: clientSecret }),
  });
  if (!res.ok) throw new Error(`Could not get an access token: HTTP ${res.status} ${await res.text()}`);
  return (await res.json()).access_token;
}
const token = await getToken();

async function gql(query, variables = {}) {
  const res = await fetch(`https://${store}/admin/api/${API_VERSION}/graphql.json`, {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-Shopify-Access-Token": token },
    body: JSON.stringify({ query, variables }),
  });
  if (!res.ok) throw new Error(`Shopify answered HTTP ${res.status}: ${await res.text()}`);
  const body = await res.json();
  if (body.errors?.length) throw new Error(body.errors.map((e) => e.message).join("; "));
  return body.data;
}

function failOnUserErrors(label, userErrors) {
  if (userErrors?.length) {
    throw new Error(`${label}: ${userErrors.map((e) => `${(e.field ?? []).join(".")} ${e.message}`).join("; ")}`);
  }
}

const { publications } = await gql(
  `{ publications(first: 20) { nodes { id channels(first: 5) { nodes { handle } } } } }`,
);
const onlineStore = publications.nodes.find((p) => p.channels.nodes.some((c) => c.handle === "online_store"));
if (!onlineStore) throw new Error("Could not find the Online Store sales channel.");

async function publish(id) {
  const data = await gql(
    `mutation($id: ID!, $input: [PublicationInput!]!) {
      publishablePublish(id: $id, input: $input) { userErrors { field message } }
    }`,
    { id, input: [{ publicationId: onlineStore.id }] },
  );
  failOnUserErrors(`publishing ${id}`, data.publishablePublish.userErrors);
}

// Images are fetched by Shopify from a public URL: by default this repo on GitHub.
const repo = process.env.GITHUB_REPOSITORY ?? "evanhinetech/gta6merchonlineshop";
const imageBase = (process.env.IMAGE_BASE_URL ?? `https://raw.githubusercontent.com/${repo}/main`).replace(/\/$/, "");
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

// Adds a product's images, but only if it has none yet, so re-running never duplicates them.
async function attachImages(p, product) {
  if (!p.images?.length || product.media.nodes.length > 0) return;
  const added = await gql(
    `mutation($handle: String!, $media: [CreateMediaInput!]) {
      productUpdate(identifier: { handle: $handle }, media: $media) {
        product { media(first: 50) { nodes { id alt } } }
        userErrors { field message }
      }
    }`,
    {
      handle: p.handle,
      media: p.images.map((img) => ({ mediaContentType: "IMAGE", originalSource: `${imageBase}/${img.file}`, alt: img.alt })),
    },
  );
  failOnUserErrors(`images for ${p.handle}`, added.productUpdate.userErrors);
  const mediaByAlt = new Map(added.productUpdate.product.media.nodes.map((m) => [m.alt, m.id]));
  const variantIdBySku = new Map(product.variants.nodes.map((v) => [v.sku, v.id]));
  const variantMedia = [];
  for (const img of p.images) {
    for (const sku of img.variants ?? []) {
      if (mediaByAlt.has(img.alt) && variantIdBySku.has(sku)) {
        variantMedia.push({ variantId: variantIdBySku.get(sku), mediaIds: [mediaByAlt.get(img.alt)] });
      }
    }
  }
  if (variantMedia.length) {
    // Shopify has to finish downloading the images before variants can use them.
    for (let attempt = 0; attempt < 10; attempt++) {
      const linked = await gql(
        `mutation($productId: ID!, $variantMedia: [ProductVariantAppendMediaInput!]!) {
          productVariantAppendMedia(productId: $productId, variantMedia: $variantMedia) {
            userErrors { field message }
          }
        }`,
        { productId: product.id, variantMedia },
      );
      const errs = linked.productVariantAppendMedia.userErrors;
      if (!errs.length) break;
      if (attempt === 9) failOnUserErrors(`variant images for ${p.handle}`, errs);
      await sleep(3000);
    }
  }
  console.log(`  + ${p.images.length} image(s)`);
}

for (const p of catalog.products.products) {
  const data = await gql(
    `mutation($handle: String!, $input: ProductSetInput!) {
      productSet(identifier: { handle: $handle }, input: $input, synchronous: true) {
        product { id handle media(first: 1) { nodes { id } } variants(first: 100) { nodes { id sku } } }
        userErrors { field message }
      }
    }`,
    { handle: p.handle, input: toProductSetInput(p, catalog.products.vendor) },
  );
  failOnUserErrors(`product ${p.handle}`, data.productSet.userErrors);
  await publish(data.productSet.product.id);
  console.log(`✓ product ${p.handle}`);
  await attachImages(p, data.productSet.product);
}

for (const c of catalog.collections.collections) {
  const found = await gql(`query($q: String!) { collections(first: 1, query: $q) { nodes { id handle } } }`, {
    q: `handle:${c.handle}`,
  });
  const existing = found.collections.nodes.find((n) => n.handle === c.handle);
  if (existing) {
    console.log(`• collection ${c.handle} already exists, left unchanged`);
    continue;
  }
  const data = await gql(
    `mutation($collection: CollectionCreateInput!) {
      collectionCreate(collection: $collection) { collection { id handle } userErrors { field message } }
    }`,
    {
      collection: {
        title: c.title,
        handle: c.handle,
        descriptionHtml: c.descriptionHtml ?? "",
        sortOrder: c.sortOrder ?? "BEST_SELLING",
        sources: [
          {
            source: {
              title: `${c.title} tags`,
              inclusion: {
                matchType: "ANY",
                conditions: [{ productTag: { matchType: "ANY", relation: "TAGGED_WITH", values: c.tags } }],
              },
            },
          },
        ],
      },
    },
  );
  failOnUserErrors(`collection ${c.handle}`, data.collectionCreate.userErrors);
  await publish(data.collectionCreate.collection.id);
  console.log(`✓ collection ${c.handle}`);
}

console.log("Catalogue synced.");
