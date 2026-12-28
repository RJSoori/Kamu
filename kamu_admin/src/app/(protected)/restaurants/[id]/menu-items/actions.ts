"use server";

import { revalidatePath } from "next/cache";
import { redirect } from "next/navigation";
import { requireAdmin } from "@/lib/admin/guard";
import { PHOTO_URL_PREFIX } from "@/lib/photos";
import {
  createMenuItem,
  deleteMenuItem,
  setMenuItemHidden,
  updateMenuItem,
} from "@/lib/data/menu-items";
import { parseMenuItemForm } from "@/lib/validation/restaurant";
import type { FormState } from "../../actions";

export async function createMenuItemAction(
  restaurantId: string,
  state: FormState,
  formData: FormData,
): Promise<FormState> {
  await requireAdmin();
  // Failures keep the last savedAt: the form is keyed on it, and a new key
  // would wipe what the admin typed.
  const failed = (error: string) => ({ error, notice: null, savedAt: state.savedAt });

  const parsed = parseMenuItemForm(formData, PHOTO_URL_PREFIX);
  if (!parsed.ok) {
    return failed(parsed.error);
  }

  try {
    await createMenuItem({ ...parsed.data, restaurant_id: restaurantId });
  } catch (error) {
    return failed(error instanceof Error ? error.message : "Couldn't add the item.");
  }

  revalidatePath(`/restaurants/${restaurantId}/menu-items`);
  return { error: null, notice: `Added ${parsed.data.item_name}.`, savedAt: Date.now() };
}

export async function updateMenuItemAction(
  itemId: string,
  restaurantId: string,
  _state: FormState,
  formData: FormData,
): Promise<FormState> {
  await requireAdmin();
  const parsed = parseMenuItemForm(formData, PHOTO_URL_PREFIX);
  if (!parsed.ok) {
    return { error: parsed.error, notice: null, savedAt: null };
  }

  try {
    await updateMenuItem(itemId, parsed.data);
  } catch (error) {
    return {
      error: error instanceof Error ? error.message : "Couldn't save the item.",
      notice: null,
      savedAt: null,
    };
  }

  revalidatePath(`/restaurants/${restaurantId}/menu-items`);
  // Outside try: redirect() works by throwing.
  redirect(`/restaurants/${restaurantId}/menu-items`);
}

export async function deleteMenuItemAction(
  itemId: string,
  restaurantId: string,
) {
  await requireAdmin();
  await deleteMenuItem(itemId);
  revalidatePath(`/restaurants/${restaurantId}/menu-items`);
}

/** hidden=true needs a moderation_note in formData: the owner sees it. */
export async function setMenuItemHiddenAction(
  itemId: string,
  restaurantId: string,
  hidden: boolean,
  formData: FormData,
) {
  await requireAdmin();
  const note = String(formData.get("moderation_note") ?? "").trim() || null;

  if (hidden && !note) {
    throw new Error("Tell the owner why it's hidden.");
  }

  await setMenuItemHidden(itemId, hidden, note);
  revalidatePath("/", "layout");
}
