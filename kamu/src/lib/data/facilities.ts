import "server-only";
import { createClient } from "@/lib/supabase/server";

/** One row of facility_types: the fixed list restaurants.facilities uses. */
export interface FacilityType {
  key: string;
  label: string;
  /** Offered as a filter on the home page. */
  is_filter: boolean;
}

/** Every facility, in display order. Public data (RLS: anyone can read). */
export async function getFacilityTypes(): Promise<FacilityType[]> {
  const supabase = await createClient();
  const { data, error } = await supabase
    .from("facility_types")
    .select("key, label, is_filter")
    .order("sort");

  if (error) {
    throw new Error(error.message);
  }

  return (data ?? []) as FacilityType[];
}
