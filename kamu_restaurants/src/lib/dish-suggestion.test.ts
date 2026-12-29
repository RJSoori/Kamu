import { describe, expect, it } from "vitest";
import { applySuggestion, fieldsFrom } from "./dish-suggestion";

const pizza = { name: "Pizza", category: "Mains", description: "A baked flatbread." };

describe("applySuggestion", () => {
  it("fills empty fields and marks them as AI suggestions", () => {
    const next = applySuggestion(fieldsFrom({}), pizza);
    expect(next.item_name).toEqual({ value: "Pizza", ai: true });
    expect(next.category).toEqual({ value: "Mains", ai: true });
    expect(next.description).toEqual({ value: "A baked flatbread.", ai: true });
  });

  it("never overwrites what the owner typed", () => {
    const next = applySuggestion(fieldsFrom({ item_name: "Devilled Chicken Pizza", category: " " }), pizza);
    expect(next.item_name).toEqual({ value: "Devilled Chicken Pizza", ai: false });
    expect(next.category).toEqual({ value: "Mains", ai: true });
  });

  it("a second suggestion replaces only AI-filled fields", () => {
    const first = applySuggestion(fieldsFrom({ description: "Our house special." }), pizza);
    const next = applySuggestion(first, { name: "Sushi", category: "Mains", description: "Japanese rolls." });
    expect(next.item_name.value).toBe("Sushi");
    expect(next.description).toEqual({ value: "Our house special.", ai: false });
  });

  it("empty or missing suggestion values leave the field alone", () => {
    const next = applySuggestion(fieldsFrom({}), { name: "  ", category: null, description: null });
    expect(next).toEqual(fieldsFrom({}));
  });
});
