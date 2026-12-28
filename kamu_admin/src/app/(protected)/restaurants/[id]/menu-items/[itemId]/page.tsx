import Link from "next/link";
import { notFound } from "next/navigation";
import { MenuItemForm } from "@/components/MenuItemForm";
import { getMenuItem, getMenuItemsByRestaurant } from "@/lib/data/menu-items";
import { updateMenuItemAction } from "../actions";

export default async function EditMenuItemPage({
  params,
}: {
  params: Promise<{ id: string; itemId: string }>;
}) {
  const { id, itemId } = await params;
  const [item, menuItems] = await Promise.all([
    getMenuItem(itemId),
    getMenuItemsByRestaurant(id),
  ]);

  // The item must belong to the restaurant in the URL.
  if (!item || item.restaurant_id !== id) {
    notFound();
  }

  const categories = [
    ...new Set(menuItems.map((m) => m.category).filter((c): c is string => Boolean(c))),
  ];

  return (
    <div className="space-y-6">
      <Link
        href={`/restaurants/${id}/menu-items`}
        className="text-sm font-medium text-slate-500 hover:text-slate-700"
      >
        ← Back to the menu
      </Link>
      <MenuItemForm
        action={updateMenuItemAction.bind(null, itemId, id)}
        item={item}
        categories={categories}
        title={`Edit ${item.item_name}`}
        submitLabel="Save changes"
      />
    </div>
  );
}
