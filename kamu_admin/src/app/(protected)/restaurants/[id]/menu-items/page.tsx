import Link from "next/link";
import { notFound } from "next/navigation";
import { getRestaurantById } from "@/lib/data/restaurants";
import { getMenuItemsByRestaurant } from "@/lib/data/menu-items";
import { HiddenBadge, HideControl } from "@/components/HideControl";
import { MenuItemForm } from "@/components/MenuItemForm";
import {
  createMenuItemAction,
  deleteMenuItemAction,
  setMenuItemHiddenAction,
} from "./actions";

export default async function MenuItemsPage({
  params,
}: {
  params: Promise<{ id: string }>;
}) {
  const { id } = await params;
  const [restaurant, menuItems] = await Promise.all([
    getRestaurantById(id),
    getMenuItemsByRestaurant(id),
  ]);

  if (!restaurant) {
    notFound();
  }

  const categories = [
    ...new Set(menuItems.map((item) => item.category).filter((c): c is string => Boolean(c))),
  ];

  return (
    <div className="space-y-8">
      <div>
        <Link
          href={`/restaurants/${id}/edit`}
          className="text-sm font-medium text-slate-500 hover:text-slate-700"
        >
          ← Back to {restaurant.name}
        </Link>
        <h1 className="mt-2 text-2xl font-semibold text-slate-900">
          {restaurant.name}: menu ({menuItems.length})
        </h1>
      </div>

      <ul className="space-y-3">
        {menuItems.map((item) => (
          <li
            key={item.id}
            className="space-y-2 rounded-2xl border border-slate-200 bg-white p-4"
          >
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div>
                <p className="flex items-center gap-2 font-medium text-slate-900">
                  {item.item_name}
                  {item.hidden_by_admin ? <HiddenBadge /> : null}
                </p>
                <p className="text-sm text-slate-500">
                  {item.category ?? "Uncategorized"}
                  {item.price !== null ? ` · LKR ${item.price.toLocaleString("en-LK")}` : ""}
                </p>
              </div>
              <div className="flex gap-4 text-sm">
                <Link
                  href={`/restaurants/${id}/menu-items/${item.id}`}
                  className="font-medium text-slate-700 hover:text-slate-900"
                >
                  Edit
                </Link>
                <HideControl
                  hidden={item.hidden_by_admin}
                  hideAction={setMenuItemHiddenAction.bind(null, item.id, id, true)}
                  unhideAction={setMenuItemHiddenAction.bind(null, item.id, id, false)}
                />
                {/* Two clicks on purpose, like deleting a restaurant. */}
                <details className="relative">
                  <summary className="cursor-pointer font-medium text-rose-600 hover:text-rose-700">
                    Delete
                  </summary>
                  <form
                    action={deleteMenuItemAction.bind(null, item.id, id)}
                    className="absolute right-0 z-10 mt-2 w-64 space-y-2 rounded-2xl border border-slate-200 bg-white p-4 text-left shadow-lg"
                  >
                    <p className="text-sm text-slate-700">
                      Delete {item.item_name} for good? To take it offline instead, use Hide.
                    </p>
                    <button
                      type="submit"
                      className="rounded-full bg-rose-600 px-4 py-1.5 text-sm font-semibold text-white transition hover:bg-rose-700"
                    >
                      Delete forever
                    </button>
                  </form>
                </details>
              </div>
            </div>
            {item.hidden_by_admin && item.moderation_note ? (
              <p className="rounded-xl bg-rose-50 p-2 text-sm text-rose-900">
                Note shown to the owner: {item.moderation_note}
              </p>
            ) : null}
          </li>
        ))}
        {menuItems.length === 0 ? (
          <p className="text-sm text-slate-500">No menu items yet.</p>
        ) : null}
      </ul>

      <MenuItemForm
        action={createMenuItemAction.bind(null, id)}
        categories={categories}
        title="Add menu item"
        submitLabel="Add item"
      />
    </div>
  );
}
