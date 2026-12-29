// node --experimental-strip-types --test supabase/functions/recognise-dish/dish.test.ts
import assert from "node:assert/strict";
import { test } from "node:test";
import { type CatalogRow, cleanGeminiSuggestion, decide, isModelResult, type ModelResult } from "./dish.ts";

const catalog = new Map<string, CatalogRow>([
  ["pizza", { label: "pizza", name: "Pizza", category: "Mains", description: "A baked flatbread." }],
  ["sushi", { label: "sushi", name: "Sushi", category: "Mains", description: "Japanese rolls." }],
  ["ramen", { label: "ramen", name: "Ramen", category: "Mains", description: "A Japanese soup." }],
  ["not_food", { label: "not_food", name: null, category: null, description: null }],
]);

const result = (over: Partial<ModelResult>): ModelResult => ({
  label: "pizza",
  confidence: 0.95,
  accepted: true,
  top3: [{ label: "pizza", confidence: 0.95 }, { label: "sushi", confidence: 0.03 }, { label: "not_food", confidence: 0.01 }],
  model_version: "1.0.0",
  ...over,
});

test("a sure dish uses its catalogue row", () => {
  assert.deepEqual(decide(result({}), catalog), {
    kind: "dish",
    suggestion: { name: "Pizza", category: "Mains", description: "A baked flatbread." },
  });
});

test("sure not_food is only a warning", () => {
  assert.deepEqual(decide(result({ label: "not_food" }), catalog), { kind: "not_food" });
});

test("unsure gives the top dish names, without not_food", () => {
  const d = decide(result({ accepted: false, confidence: 0.4 }), catalog);
  assert.equal(d.kind, "unsure");
  assert.deepEqual(d.kind === "unsure" && d.alternatives.map((a) => a.name), ["Pizza", "Sushi"]);
});

test("unsure not_food is unsure, not a warning", () => {
  assert.equal(decide(result({ label: "not_food", accepted: false }), catalog).kind, "unsure");
});

test("a label missing from the catalogue is treated as unsure", () => {
  assert.equal(decide(result({ label: "mystery" }), catalog).kind, "unsure");
});

test("the service reply is shape-checked", () => {
  assert.equal(isModelResult(result({})), true);
  assert.equal(isModelResult({ label: "pizza" }), false);
  assert.equal(isModelResult(null), false);
});

test("Gemini's safety fields are removed even when it sends them", () => {
  const cleaned = cleanGeminiSuggestion({
    name: "Chicken Kottu",
    category: "Kottu",
    description: "Chopped roti stir-fried with vegetables.",
    visible_ingredients: ["roti"],
    is_food: true,
    price: 1200,
    is_halal: true,
    is_vegetarian: false,
    allergens: ["egg"],
    spice_level: "hot",
    portion: "large",
  });
  assert.deepEqual(cleaned, {
    name: "Chicken Kottu",
    category: "Kottu",
    description: "Chopped roti stir-fried with vegetables.",
    is_food: true,
  });
});

test("claims and marketing words in the text are dropped", () => {
  const cleaned = cleanGeminiSuggestion({
    name: "Vegan Curry",
    category: "Mains",
    description: "A delicious, fresh and spicy curry.",
    is_food: true,
  });
  assert.equal(cleaned?.name, null);
  assert.equal(cleaned?.description, null);
  assert.equal(cleaned?.category, "Mains");
});

test("an unknown category and over-long text are cleaned", () => {
  const cleaned = cleanGeminiSuggestion({ name: "x".repeat(300), category: "Snacks", description: "  ", is_food: true });
  assert.equal(cleaned?.name?.length, 120);
  assert.equal(cleaned?.category, null);
  assert.equal(cleaned?.description, null);
});

test("not food is passed on, and junk replies give nothing", () => {
  assert.equal(cleanGeminiSuggestion({ is_food: false, name: null })?.is_food, false);
  assert.equal(cleanGeminiSuggestion("not json"), null);
  assert.equal(cleanGeminiSuggestion(null), null);
});
