/**
 * How a dish-recogniser suggestion fills the menu item form: only fields
 * that are empty, or that an earlier suggestion filled (so picking another
 * of the top-3 names replaces it). Anything the owner typed is never
 * overwritten. Price is never suggested.
 */
export type SuggestedField = "item_name" | "category" | "description";

export type SuggestFields = Record<SuggestedField, { value: string; ai: boolean }>;

export interface DishSuggestionValues {
  name: string | null;
  category: string | null;
  description: string | null;
}

export function fieldsFrom(values: Partial<Record<SuggestedField, string | null>>): SuggestFields {
  return {
    item_name: { value: values.item_name ?? "", ai: false },
    category: { value: values.category ?? "", ai: false },
    description: { value: values.description ?? "", ai: false },
  };
}

export function applySuggestion(fields: SuggestFields, suggestion: DishSuggestionValues): SuggestFields {
  const offered: Record<SuggestedField, string | null> = {
    item_name: suggestion.name,
    category: suggestion.category,
    description: suggestion.description,
  };
  const next = { ...fields };
  for (const key of Object.keys(offered) as SuggestedField[]) {
    const value = offered[key]?.trim();
    if (value && (!fields[key].value.trim() || fields[key].ai)) {
      next[key] = { value, ai: true };
    }
  }
  return next;
}
