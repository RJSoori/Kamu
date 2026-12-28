"use client";

import { useActionState, useState } from "react";
import type { FormState } from "@/app/(protected)/restaurants/actions";
import type { Restaurant } from "@/lib/data/restaurants";
import { PRICE_RANGES, VIBE_MIN_LENGTH, hoursFromStored } from "@/lib/validation/restaurant";
import { OpeningHoursEditor } from "./OpeningHoursEditor";
import { PhotoUploadField } from "./PhotoUploadField";
import { submitWithoutReset } from "./submit-without-reset";

type FormAction = (state: FormState, formData: FormData) => Promise<FormState>;

const PRICE_LABELS: Record<(typeof PRICE_RANGES)[number], string> = {
  $: "$ (budget)",
  $$: "$$ (mid-range)",
  $$$: "$$$ (premium)",
};

const initialState: FormState = { error: null, notice: null, savedAt: null };

const inputClass =
  "mt-1 w-full rounded-xl border border-slate-300 px-3 py-2 text-sm font-normal text-slate-900";

export function RestaurantForm({
  restaurant,
  action,
  submitLabel,
  knownAreas,
}: {
  restaurant?: Restaurant;
  action: FormAction;
  submitLabel: string;
  /** Areas already in use, offered as suggestions so filters stay consistent. */
  knownAreas: string[];
}) {
  const [state, formAction, isPending] = useActionState(action, initialState);
  const [uploading, setUploading] = useState(false);

  return (
    <form
      onSubmit={(event) => submitWithoutReset(event, formAction)}
      className="space-y-6 rounded-3xl border border-slate-200 bg-white p-6"
    >
      <div className="grid gap-4 sm:grid-cols-2">
        <label className="block text-sm font-medium text-slate-700">
          Name
          <input name="name" required maxLength={120} defaultValue={restaurant?.name} className={inputClass} />
        </label>
        <label className="block text-sm font-medium text-slate-700">
          Area
          <input
            name="area"
            required
            maxLength={80}
            list="known-areas"
            defaultValue={restaurant?.area}
            placeholder="Colombo 03"
            className={inputClass}
          />
          <datalist id="known-areas">
            {knownAreas.map((area) => (
              <option key={area} value={area} />
            ))}
          </datalist>
        </label>
        <label className="block text-sm font-medium text-slate-700">
          Address
          <input name="address" maxLength={200} defaultValue={restaurant?.address ?? ""} className={inputClass} />
        </label>
        <label className="block text-sm font-medium text-slate-700">
          Price range
          <select name="price_range" defaultValue={restaurant?.price_range ?? ""} className={inputClass}>
            <option value="">Not set</option>
            {PRICE_RANGES.map((price) => (
              <option key={price} value={price}>
                {PRICE_LABELS[price]}
              </option>
            ))}
          </select>
        </label>
        <label className="block text-sm font-medium text-slate-700">
          Latitude
          <input
            name="latitude"
            type="number"
            step="any"
            min={-90}
            max={90}
            defaultValue={restaurant?.latitude ?? ""}
            className={inputClass}
          />
        </label>
        <label className="block text-sm font-medium text-slate-700">
          Longitude
          <input
            name="longitude"
            type="number"
            step="any"
            min={-180}
            max={180}
            defaultValue={restaurant?.longitude ?? ""}
            className={inputClass}
          />
        </label>
        <label className="block text-sm font-medium text-slate-700 sm:col-span-2">
          Cuisine types (comma separated, up to 6)
          <input
            name="cuisine_type"
            defaultValue={restaurant?.cuisine_type?.join(", ") ?? ""}
            placeholder="Sri Lankan, Cafe"
            className={inputClass}
          />
        </label>
      </div>

      <PhotoUploadField
        name="cover_photo_url"
        label="Cover photo"
        defaultUrl={restaurant?.cover_photo_url}
        onUploadingChange={setUploading}
      />

      <label className="block text-sm font-medium text-slate-700">
        Vibe description
        <textarea
          name="vibe_description"
          rows={4}
          maxLength={1000}
          defaultValue={restaurant?.vibe_description ?? ""}
          placeholder="Laid-back rooftop cafe, great sunset views, quiet mornings, popular with students, affordable coffee"
          className={inputClass}
        />
        <span className="mt-1 block text-xs font-normal text-slate-500">
          Mood search reads this. At least {VIBE_MIN_LENGTH} characters: the feel, who it suits and a dish to try.
        </span>
      </label>

      <OpeningHoursEditor initial={hoursFromStored(restaurant?.opening_hours)} />

      <label className="flex items-center gap-2 text-sm font-medium text-slate-700">
        <input
          type="checkbox"
          name="is_published"
          defaultChecked={restaurant?.is_published ?? false}
          className="h-4 w-4 rounded border-slate-300"
        />
        Published (visible to customers)
      </label>

      {state.error ? (
        <p role="alert" className="text-sm text-rose-600">
          {state.error}
        </p>
      ) : null}
      {state.notice ? <p className="text-sm text-emerald-700">{state.notice}</p> : null}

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
