"use client";

import { useActionState, useState } from "react";
import type { DashboardFormState } from "@/app/dashboard/restaurants/actions";
import { recogniseDishAction } from "@/app/dashboard/restaurants/ai-actions";
import type { DishRecognition, DishSuggestion } from "@/lib/data/ai-help";
import {
  applySuggestion,
  fieldsFrom,
  type SuggestFields,
  type SuggestedField,
} from "@/lib/dish-suggestion";
import { SUGGESTED_MENU_CATEGORIES } from "@/lib/validation/restaurant";
import { PhotoUploadField } from "./PhotoUploadField";
import { submitWithoutReset } from "./submit-without-reset";

type FormAction = (
  state: DashboardFormState,
  formData: FormData,
) => Promise<DashboardFormState>;

export interface MenuItemFormValues {
  item_name: string;
  description: string | null;
  price: number | null;
  category: string | null;
  photo_url: string | null;
}

const initialState: DashboardFormState = {
  error: null,
  notice: null,
  savedAt: null,
};

const inputClass =
  "mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm font-normal text-slate-900";

export function MenuItemForm({
  action,
  item,
  ownerId,
  restaurantId,
  categories,
  submitLabel,
}: {
  action: FormAction;
  item?: MenuItemFormValues;
  ownerId: string;
  /** Turns on dish suggestions from an uploaded photo. */
  restaurantId?: string;
  /** Categories already used on this menu, offered before the defaults. */
  categories: string[];
  submitLabel: string;
}) {
  const [state, formAction, isPending] = useActionState(action, initialState);
  const [uploading, setUploading] = useState(false);
  const categoryOptions = [...new Set([...categories, ...SUGGESTED_MENU_CATEGORIES])];

  return (
    // Re-keyed after each successful save so the "add item" form (and the
    // fields' and photo's internal state) comes back empty for the next item.
    <form
      key={state.savedAt ?? "initial"}
      onSubmit={(event) => submitWithoutReset(event, formAction)}
      className="space-y-4 rounded-3xl border border-slate-200 bg-white p-6"
    >
      <MenuItemFields
        item={item}
        ownerId={ownerId}
        restaurantId={restaurantId}
        categoryOptions={categoryOptions}
        onUploadingChange={setUploading}
      />

      {state.error ? (
        <p className="text-sm text-rose-600">{state.error}</p>
      ) : null}
      {state.notice ? (
        <p className="text-sm text-emerald-700">{state.notice}</p>
      ) : null}

      <button
        type="submit"
        disabled={isPending || uploading}
        className="rounded-full bg-slate-900 px-5 py-2.5 text-sm font-semibold text-white transition hover:bg-slate-800 disabled:opacity-60"
      >
        {isPending ? "Saving…" : uploading ? "Waiting for photo…" : submitLabel}
      </button>
    </form>
  );
}

type Recognition =
  | { status: "idle" }
  | { status: "loading" }
  | { status: "failed"; message: string }
  | ({ status: "done" } & DishRecognition);

function MenuItemFields({
  item,
  ownerId,
  restaurantId,
  categoryOptions,
  onUploadingChange,
}: {
  item?: MenuItemFormValues;
  ownerId: string;
  restaurantId?: string;
  categoryOptions: string[];
  onUploadingChange: (uploading: boolean) => void;
}) {
  const [fields, setFields] = useState<SuggestFields>(() => fieldsFrom(item ?? {}));
  const [price, setPrice] = useState(item?.price?.toString() ?? "");
  const [recognition, setRecognition] = useState<Recognition>({ status: "idle" });

  const anyAi = Object.values(fields).some((f) => f.ai);

  function edit(key: SuggestedField, value: string) {
    setFields((prev) => ({ ...prev, [key]: { value, ai: false } }));
  }

  function fill(suggestion: DishSuggestion) {
    // Functional update: the owner may have typed while the photo was being read.
    setFields((prev) => applySuggestion(prev, suggestion));
  }

  async function suggestFrom(photoUrl: string) {
    if (!restaurantId) return;
    setRecognition({ status: "loading" });
    const result = await recogniseDishAction(restaurantId, photoUrl);
    if (!result.ok) {
      setRecognition({ status: "failed", message: result.error });
      return;
    }
    setRecognition({ status: "done", ...result.data });
    if (result.data.suggestion) fill(result.data.suggestion);
  }

  const aiBadge = (key: SuggestedField) =>
    fields[key].ai ? (
      <span className="ml-2 rounded-full bg-violet-50 px-2 py-0.5 text-xs font-medium text-violet-700">
        AI suggestion
      </span>
    ) : null;

  return (
    <>
      <PhotoUploadField
        name="photo_url"
        label="Photo (optional)"
        ownerId={ownerId}
        defaultUrl={item?.photo_url}
        onUploadingChange={onUploadingChange}
        onUploaded={suggestFrom}
      />

      {restaurantId ? <SuggestionNotice recognition={recognition} onPick={fill} /> : null}
      {recognition.status === "done" && recognition.prediction_id ? (
        <input type="hidden" name="dish_prediction_id" value={recognition.prediction_id} />
      ) : null}

      <div className="grid gap-4 sm:grid-cols-2">
        <label className="block text-sm font-medium text-slate-700 sm:col-span-2">
          Item name{aiBadge("item_name")}
          <input
            name="item_name"
            required
            maxLength={120}
            value={fields.item_name.value}
            onChange={(e) => edit("item_name", e.target.value)}
            className={inputClass}
          />
        </label>

        <label className="block text-sm font-medium text-slate-700">
          Category{aiBadge("category")}
          <input
            name="category"
            maxLength={40}
            list="menu-categories"
            value={fields.category.value}
            onChange={(e) => edit("category", e.target.value)}
            placeholder="Mains"
            className={inputClass}
          />
          <datalist id="menu-categories">
            {categoryOptions.map((category) => (
              <option key={category} value={category} />
            ))}
          </datalist>
        </label>

        <label className="block text-sm font-medium text-slate-700">
          Price (LKR)
          {anyAi && !price ? (
            <span className="ml-2 rounded-full bg-amber-50 px-2 py-0.5 text-xs font-medium text-amber-800">
              Please add
            </span>
          ) : null}
          <input
            name="price"
            type="number"
            min={0}
            step="any"
            value={price}
            onChange={(e) => setPrice(e.target.value)}
            placeholder="1250"
            className={inputClass}
          />
        </label>

        <label className="block text-sm font-medium text-slate-700 sm:col-span-2">
          Description{aiBadge("description")}
          <textarea
            name="description"
            rows={2}
            maxLength={500}
            value={fields.description.value}
            onChange={(e) => edit("description", e.target.value)}
            className={inputClass}
          />
        </label>
      </div>
    </>
  );
}

function SuggestionNotice({
  recognition,
  onPick,
}: {
  recognition: Recognition;
  onPick: (suggestion: DishSuggestion) => void;
}) {
  let body: React.ReactNode = null;
  if (recognition.status === "loading") {
    body = <p className="text-slate-600">Looking at your photo for a suggestion…</p>;
  } else if (recognition.status === "failed") {
    body = <p className="text-slate-600">{recognition.message}</p>;
  } else if (recognition.status === "done") {
    const { not_food, suggestion, alternatives } = recognition;
    body = (
      <div className="space-y-2">
        {not_food ? (
          <p className="text-amber-800">
            This photo doesn&apos;t look like food. You can still use it.
          </p>
        ) : suggestion ? (
          <p className="text-slate-600">
            We filled the empty fields with a suggestion. Check them, add a price, then save.
          </p>
        ) : alternatives.length === 0 ? (
          <p className="text-slate-600">No suggestion this time. Fill in the details as usual.</p>
        ) : null}
        {!not_food && alternatives.length > 0 ? (
          <div>
            <p className="text-slate-600">
              {suggestion ? "Or is it one of these?" : "We're not sure. Is it one of these?"}
            </p>
            <div className="mt-2 flex flex-wrap gap-2">
              {alternatives.map((alt) => (
                <button
                  key={alt.name}
                  type="button"
                  onClick={() => onPick(alt)}
                  className="rounded-full border border-slate-300 px-3 py-1.5 font-medium text-slate-700 transition hover:border-slate-400 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-slate-900"
                >
                  {alt.name}
                </button>
              ))}
            </div>
          </div>
        ) : null}
      </div>
    );
  }

  // aria-live: screen readers hear the suggestion arrive.
  return (
    <div aria-live="polite" className="text-sm">
      {body}
    </div>
  );
}
