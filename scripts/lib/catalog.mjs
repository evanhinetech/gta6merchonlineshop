// Loads and validates catalog/products.json and catalog/collections.json.
import { readFile } from "node:fs/promises";
import { existsSync } from "node:fs";
import { fileURLToPath } from "node:url";
import path from "node:path";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "../..");

export async function loadCatalog() {
  const products = JSON.parse(await readFile(path.join(root, "catalog/products.json"), "utf8"));
  const collections = JSON.parse(await readFile(path.join(root, "catalog/collections.json"), "utf8"));
  return { products, collections };
}

const MONEY = /^\d+(\.\d{1,2})?$/;
const HANDLE = /^[a-z0-9]+(-[a-z0-9]+)*$/;

// Returns a list of human-readable problems. An empty list means the catalogue is valid.
export function validateCatalog({ products, collections }) {
  const errors = [];
  const handles = new Set();
  const skus = new Set();

  for (const p of products.products ?? []) {
    const where = `product "${p.handle ?? p.title ?? "?"}"`;
    if (!p.handle || !HANDLE.test(p.handle)) errors.push(`${where}: handle must be lowercase words joined by hyphens`);
    if (handles.has(p.handle)) errors.push(`${where}: duplicate handle`);
    handles.add(p.handle);
    if (!p.title) errors.push(`${where}: missing title`);
    if (!Array.isArray(p.variants) || p.variants.length === 0) {
      errors.push(`${where}: needs at least one variant`);
      continue;
    }
    const options = p.options ?? [];
    if (options.length > 3) errors.push(`${where}: Shopify allows at most 3 options`);
    if (options.length === 0 && p.variants.length > 1) errors.push(`${where}: several variants need at least one option`);

    const combos = new Set();
    for (const v of p.variants) {
      const vw = `${where}, variant ${v.sku ?? "?"}`;
      if (!v.sku) errors.push(`${vw}: missing sku`);
      else if (skus.has(v.sku)) errors.push(`${vw}: duplicate sku`);
      skus.add(v.sku);
      if (!MONEY.test(String(v.price ?? ""))) errors.push(`${vw}: price must look like 4.99`);
      if (v.compareAtPrice != null && !MONEY.test(String(v.compareAtPrice))) errors.push(`${vw}: compareAtPrice must look like 4.99`);
      if (v.compareAtPrice != null && Number(v.compareAtPrice) <= Number(v.price)) errors.push(`${vw}: compareAtPrice should be higher than price`);
      if (!(Number(v.grams) > 0)) errors.push(`${vw}: grams must be a positive number`);
      const chosen = v.options ?? {};
      for (const o of options) {
        if (!o.values.includes(chosen[o.name])) errors.push(`${vw}: "${o.name}" must be one of ${o.values.join(", ")}`);
      }
      for (const name of Object.keys(chosen)) {
        if (!options.some((o) => o.name === name)) errors.push(`${vw}: unknown option "${name}"`);
      }
      const key = options.map((o) => chosen[o.name]).join(" / ");
      if (combos.has(key)) errors.push(`${vw}: same options as another variant (${key || "no options"})`);
      combos.add(key);
    }

    const productSkus = new Set(p.variants.map((v) => v.sku));
    for (const img of p.images ?? []) {
      if (!img.file || !existsSync(path.join(root, img.file))) errors.push(`${where}: image file not found: ${img.file}`);
      if (!img.alt) errors.push(`${where}: image ${img.file} needs alt text`);
      for (const sku of img.variants ?? []) {
        if (!productSkus.has(sku)) errors.push(`${where}: image ${img.file} names unknown variant ${sku}`);
      }
    }
  }

  const collectionHandles = new Set();
  for (const c of collections.collections ?? []) {
    const where = `collection "${c.handle ?? c.title ?? "?"}"`;
    if (!c.handle || !HANDLE.test(c.handle)) errors.push(`${where}: handle must be lowercase words joined by hyphens`);
    if (collectionHandles.has(c.handle)) errors.push(`${where}: duplicate handle`);
    collectionHandles.add(c.handle);
    if (!c.title) errors.push(`${where}: missing title`);
    if (!Array.isArray(c.tags) || c.tags.length === 0) errors.push(`${where}: needs at least one tag`);
  }
  return errors;
}

// Converts one catalogue product into Shopify's ProductSetInput.
export function toProductSetInput(p, vendor) {
  const options = p.options?.length ? p.options : [{ name: "Title", values: ["Default Title"] }];
  return {
    handle: p.handle,
    title: p.title,
    vendor: p.vendor ?? vendor,
    productType: p.productType ?? "",
    tags: p.tags ?? [],
    status: p.status ?? "ACTIVE",
    descriptionHtml: p.descriptionHtml ?? "",
    productOptions: options.map((o) => ({ name: o.name, values: o.values.map((name) => ({ name })) })),
    variants: p.variants.map((v) => ({
      sku: v.sku,
      price: String(v.price),
      ...(v.compareAtPrice != null ? { compareAtPrice: String(v.compareAtPrice) } : {}),
      inventoryPolicy: "CONTINUE",
      optionValues: options.map((o) => ({
        optionName: o.name,
        name: p.options?.length ? v.options[o.name] : "Default Title",
      })),
      inventoryItem: {
        tracked: false,
        requiresShipping: true,
        measurement: { weight: { unit: "GRAMS", value: Number(v.grams) } },
      },
    })),
  };
}
