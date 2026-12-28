import Link from "next/link";
import { notFound } from "next/navigation";
import { RestaurantForm } from "@/components/RestaurantForm";
import { getKnownAreas, getRestaurantById } from "@/lib/data/restaurants";
import { updateRestaurantAction } from "../../actions";

export default async function EditRestaurantPage({
  params,
  searchParams,
}: {
  params: Promise<{ id: string }>;
  searchParams: Promise<{ created?: string }>;
}) {
  const [{ id }, { created }] = await Promise.all([params, searchParams]);
  const [restaurant, knownAreas] = await Promise.all([
    getRestaurantById(id),
    getKnownAreas(),
  ]);

  if (!restaurant) {
    notFound();
  }

  return (
    <div className="space-y-6">
      <div>
        <Link href="/restaurants" className="text-sm font-medium text-slate-500 hover:text-slate-700">
          ← All restaurants
        </Link>
        <div className="mt-2 flex flex-wrap items-center justify-between gap-3">
          <h1 className="text-2xl font-semibold text-slate-900">Edit {restaurant.name}</h1>
          <Link
            href={`/restaurants/${id}/menu-items`}
            className="rounded-full border border-slate-300 bg-white px-4 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-50"
          >
            Manage menu
          </Link>
        </div>
      </div>

      {created ? (
        <p className="rounded-2xl bg-emerald-50 p-4 text-sm text-emerald-800">
          Restaurant created. Add its menu next.
        </p>
      ) : null}
      {restaurant.hidden_by_admin ? (
        <p className="rounded-2xl bg-rose-50 p-4 text-sm text-rose-900">
          Hidden from customers. Note shown to the owner: {restaurant.moderation_note ?? "none"}
        </p>
      ) : null}

      <RestaurantForm
        restaurant={restaurant}
        action={updateRestaurantAction.bind(null, id)}
        submitLabel="Save changes"
        knownAreas={knownAreas}
      />
    </div>
  );
}
