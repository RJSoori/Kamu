"use server";

import { revalidatePath } from "next/cache";
import { redirect } from "next/navigation";
import { requireAdmin } from "@/lib/admin/guard";
import { PHOTO_URL_PREFIX } from "@/lib/photos";
import {
  createRestaurant,
  deleteRestaurant,
  refreshMoodSearchEmbedding,
  setRestaurantHidden,
  setRestaurantPublished,
  updateRestaurant,
} from "@/lib/data/restaurants";
import { parseRestaurantForm } from "@/lib/validation/restaurant";

/** What the restaurant and menu-item forms show after a save. */
export interface FormState {
  error: string | null;
  notice: string | null;
  /** Set on each successful save, so "add another" forms can reset. */
  savedAt: number | null;
}

const EMBED_LAGGING =
  "Saved, but mood search hasn't picked up the vibe description yet. Save again to retry.";

function failure(error: string): FormState {
  return { error, notice: null, savedAt: null };
}

export async function createRestaurantAction(
  _state: FormState,
  formData: FormData,
): Promise<FormState> {
  await requireAdmin();
  const parsed = parseRestaurantForm(formData, PHOTO_URL_PREFIX);
  if (!parsed.ok) {
    return failure(parsed.error);
  }

  let id: string;
  try {
    id = (await createRestaurant(parsed.data)).id;
  } catch (error) {
    return failure(error instanceof Error ? error.message : "Couldn't save the restaurant.");
  }

  if (parsed.data.vibe_description) {
    await refreshMoodSearchEmbedding(id);
  }
  revalidatePath("/restaurants");
  // Outside try: redirect() works by throwing.
  redirect(`/restaurants/${id}/edit?created=1`);
}

export async function updateRestaurantAction(
  id: string,
  _state: FormState,
  formData: FormData,
): Promise<FormState> {
  await requireAdmin();
  const parsed = parseRestaurantForm(formData, PHOTO_URL_PREFIX);
  if (!parsed.ok) {
    return failure(parsed.error);
  }

  try {
    await updateRestaurant(id, parsed.data);
  } catch (error) {
    return failure(error instanceof Error ? error.message : "Couldn't save the restaurant.");
  }

  // Always re-embed: cheap at this scale, and also repairs a missed earlier attempt.
  const embedded = parsed.data.vibe_description
    ? await refreshMoodSearchEmbedding(id)
    : true;

  revalidatePath("/restaurants");
  revalidatePath(`/restaurants/${id}/edit`);
  return {
    error: null,
    notice: embedded ? "Saved." : EMBED_LAGGING,
    savedAt: Date.now(),
  };
}

export async function deleteRestaurantAction(id: string) {
  await requireAdmin();
  await deleteRestaurant(id);
  revalidatePath("/restaurants");
}

export async function setRestaurantPublishedAction(
  id: string,
  isPublished: boolean,
) {
  await requireAdmin();
  await setRestaurantPublished(id, isPublished);
  revalidatePath("/restaurants");
}

/** hidden=true needs a moderation_note in formData: the owner sees it. */
export async function setRestaurantHiddenAction(
  id: string,
  hidden: boolean,
  formData: FormData,
) {
  await requireAdmin();
  const note = String(formData.get("moderation_note") ?? "").trim() || null;

  if (hidden && !note) {
    throw new Error("Tell the owner why it's hidden.");
  }

  await setRestaurantHidden(id, hidden, note);
  revalidatePath("/", "layout");
}
