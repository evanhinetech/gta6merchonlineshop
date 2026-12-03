import { test } from "node:test";
import assert from "node:assert/strict";
import { loadCatalog, validateCatalog, toProductSetInput } from "../scripts/lib/catalog.mjs";

test("the committed catalogue is valid", async () => {
  const catalog = await loadCatalog();
  assert.deepEqual(validateCatalog(catalog), []);
});

test("a product without options gets Shopify's default Title option", async () => {
  const { products } = await loadCatalog();
  const mug = products.products.find((p) => p.handle === "ceramic-mug");
  const input = toProductSetInput(mug, products.vendor);
  assert.deepEqual(input.productOptions, [{ name: "Title", values: [{ name: "Default Title" }] }]);
  assert.deepEqual(input.variants[0].optionValues, [{ optionName: "Title", name: "Default Title" }]);
  assert.equal(input.vendor, "Palm & Pistons");
});

test("variant options map to Shopify option values", async () => {
  const { products } = await loadCatalog();
  const poster = products.products.find((p) => p.handle === "neon-coast-art-poster");
  const input = toProductSetInput(poster, products.vendor);
  assert.equal(input.variants.length, 6);
  assert.deepEqual(input.variants[0].optionValues, [
    { optionName: "Size", name: "A4" },
    { optionName: "Design", name: "Sunset Strip" },
  ]);
  assert.equal(input.variants[0].inventoryItem.measurement.weight.value, 120);
});

test("the validator catches common mistakes", () => {
  const bad = {
    products: {
      products: [
        {
          handle: "Bad Handle",
          title: "x",
          options: [{ name: "Size", values: ["S"] }],
          variants: [
            { options: { Size: "M" }, sku: "A", price: "4.9.9", grams: 10 },
            { options: { Size: "S" }, sku: "A", price: "5.00", compareAtPrice: "4.00", grams: 0 },
          ],
        },
      ],
    },
    collections: { collections: [{ handle: "c", title: "C", tags: [] }] },
  };
  const errors = validateCatalog(bad).join("\n");
  assert.match(errors, /handle must be lowercase/);
  assert.match(errors, /"Size" must be one of S/);
  assert.match(errors, /duplicate sku/);
  assert.match(errors, /price must look like/);
  assert.match(errors, /compareAtPrice should be higher/);
  assert.match(errors, /grams must be a positive number/);
  assert.match(errors, /needs at least one tag/);
});
