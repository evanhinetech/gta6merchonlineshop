#!/usr/bin/env node
// Writes catalog/shopify-products-import.csv from catalog/products.json.
// Import it in Shopify admin: Products > Import. Handy if you ever rebuild the store by hand.
import { writeFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";
import path from "node:path";
import { loadCatalog, validateCatalog } from "./lib/catalog.mjs";

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const catalog = await loadCatalog();
const errors = validateCatalog(catalog);
if (errors.length) {
  console.error("Fix the catalogue first:");
  for (const e of errors) console.error(`  - ${e}`);
  process.exit(1);
}

const headers = [
  "Handle", "Title", "Body (HTML)", "Vendor", "Type", "Tags", "Published",
  "Option1 Name", "Option1 Value", "Option2 Name", "Option2 Value", "Option3 Name", "Option3 Value",
  "Variant SKU", "Variant Grams", "Variant Inventory Tracker", "Variant Inventory Policy",
  "Variant Fulfillment Service", "Variant Price", "Variant Compare At Price",
  "Variant Requires Shipping", "Variant Taxable", "Variant Weight Unit", "Status",
];

const cell = (v) => {
  const s = v == null ? "" : String(v);
  return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
};

const rows = [headers];
for (const p of catalog.products.products) {
  const options = p.options?.length ? p.options : [{ name: "Title", values: ["Default Title"] }];
  p.variants.forEach((v, i) => {
    const first = i === 0;
    const opt = (n) => {
      const o = options[n];
      if (!o) return ["", ""];
      const value = p.options?.length ? v.options[o.name] : "Default Title";
      return [first ? o.name : "", value];
    };
    rows.push([
      p.handle,
      first ? p.title : "",
      first ? p.descriptionHtml : "",
      first ? (p.vendor ?? catalog.products.vendor) : "",
      first ? p.productType : "",
      first ? (p.tags ?? []).join(", ") : "",
      first ? "TRUE" : "",
      ...opt(0), ...opt(1), ...opt(2),
      v.sku, v.grams, "", "continue", "manual",
      v.price, v.compareAtPrice ?? "", "TRUE", "TRUE", "g",
      first ? "active" : "",
    ]);
  });
}

const out = path.join(root, "catalog/shopify-products-import.csv");
await writeFile(out, rows.map((r) => r.map(cell).join(",")).join("\n") + "\n");
console.log(`Wrote ${rows.length - 1} variant rows to ${path.relative(root, out)}`);
