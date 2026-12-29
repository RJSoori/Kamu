import Link from "next/link";

/**
 * Plain GET form -- no client-side JS needed. Submitting re-requests the
 * page with ?area=&cuisine=&facility=wifi&facility=... search params, which
 * page.tsx reads server-side to filter the query. Options come from getRestaurantFilterOptions(), so a
 * combination that would return zero rows is never offered.
 */
export function RestaurantFilters({
  areas,
  cuisines,
  facilities,
  selectedArea,
  selectedCuisine,
  selectedFacilities,
}: {
  areas: string[];
  cuisines: string[];
  /** Facilities offered as filters (facility_types.is_filter). */
  facilities: { key: string; label: string }[];
  selectedArea?: string;
  selectedCuisine?: string;
  selectedFacilities: string[];
}) {
  const hasFilters = Boolean(
    selectedArea || selectedCuisine || selectedFacilities.length > 0,
  );

  return (
    <form className="flex flex-wrap items-end gap-4 rounded-3xl border border-slate-200 bg-white/70 p-5 shadow-sm shadow-slate-900/5">
      <SelectField
        label="Area"
        name="area"
        defaultValue={selectedArea ?? ""}
        options={areas}
      />
      <SelectField
        label="Cuisine"
        name="cuisine"
        defaultValue={selectedCuisine ?? ""}
        options={cuisines}
      />
      {facilities.length > 0 ? (
        <fieldset className="w-full">
          <legend className="text-xs font-semibold uppercase tracking-[0.15em] text-slate-500">
            Has
          </legend>
          <div className="mt-2 flex flex-wrap gap-2">
            {facilities.map((facility) => (
              <label
                key={facility.key}
                className="flex cursor-pointer items-center gap-1.5 rounded-full border border-slate-300 bg-white px-3 py-1.5 text-sm text-slate-700 transition hover:border-slate-400 has-checked:border-slate-900 has-checked:bg-slate-900 has-checked:text-white"
              >
                <input
                  type="checkbox"
                  name="facility"
                  value={facility.key}
                  defaultChecked={selectedFacilities.includes(facility.key)}
                  className="sr-only"
                />
                {facility.label}
              </label>
            ))}
          </div>
        </fieldset>
      ) : null}
      <div className="flex gap-2">
        <button
          type="submit"
          className="rounded-full bg-slate-900 px-5 py-2.5 text-sm font-semibold text-white transition hover:bg-slate-800"
        >
          Apply filters
        </button>
        {hasFilters ? (
          <Link
            href="/"
            className="flex items-center rounded-full border border-slate-300 bg-white px-5 py-2.5 text-sm font-semibold text-slate-700 transition hover:bg-slate-100"
          >
            Clear
          </Link>
        ) : null}
      </div>
    </form>
  );
}

function SelectField({
  label,
  name,
  defaultValue,
  options,
}: {
  label: string;
  name: string;
  defaultValue: string;
  options: string[];
}) {
  return (
    <label className="block text-xs font-semibold uppercase tracking-[0.15em] text-slate-500">
      {label}
      <select
        name={name}
        defaultValue={defaultValue}
        className="mt-1 block w-48 rounded-full border border-slate-300 bg-white px-4 py-2 text-sm font-normal text-slate-900 transition hover:border-slate-400"
      >
        <option value="">All</option>
        {options.map((option) => (
          <option key={option} value={option}>
            {option}
          </option>
        ))}
      </select>
    </label>
  );
}
