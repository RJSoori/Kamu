import { RestaurantForm } from "@/components/RestaurantForm";
import { getKnownAreas } from "@/lib/data/restaurants";
import { createRestaurantAction } from "../actions";

export default async function NewRestaurantPage() {
  const knownAreas = await getKnownAreas();

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-semibold text-slate-900">Add restaurant</h1>
      <RestaurantForm
        action={createRestaurantAction}
        submitLabel="Create restaurant"
        knownAreas={knownAreas}
      />
    </div>
  );
}
