#!/usr/bin/env node
// Validates the catalogue files. Exits with code 1 if anything is wrong.
import { loadCatalog, validateCatalog } from "./lib/catalog.mjs";

const catalog = await loadCatalog();
const errors = validateCatalog(catalog);
if (errors.length) {
  console.error(`Catalogue has ${errors.length} problem(s):`);
  for (const e of errors) console.error(`  - ${e}`);
  process.exit(1);
}
const variants = catalog.products.products.reduce((n, p) => n + p.variants.length, 0);
console.log(
  `Catalogue OK: ${catalog.products.products.length} products, ${variants} variants, ${catalog.collections.collections.length} collections.`,
);
