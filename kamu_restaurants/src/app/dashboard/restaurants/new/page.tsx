import Link from "next/link";
import { redirect } from "next/navigation";
import { RestaurantForm } from "@/components/owner/RestaurantForm";
import { requireOwner } from "@/lib/auth/guard";
import { getFacilityTypes, getKnownAreas } from "@/lib/data/restaurants";
import { canOwnerEdit } from "@/lib/owner-status";
import { hoursFromStored } from "@/lib/validation/restaurant";
import { createRestaurantAction } from "../actions";

// The description helper's actions wait on Gemini (up to ~90s for the coach).
export const maxDuration = 120;

export default async function NewRestaurantPage() {
  const { owner } = await requireOwner();
  if (!canOwnerEdit(owner.status)) {
    redirect("/dashboard");
  }

  const [knownAreas, facilityTypes] = await Promise.all([
    getKnownAreas(),
    getFacilityTypes(),
  ]);

  return (
    <div className="space-y-6">
      <Link
        href="/dashboard"
        className="text-sm font-medium text-slate-500 hover:text-slate-900"
      >
        ← Your restaurants
      </Link>
      <h1 className="text-2xl font-semibold text-slate-900">
        Add your restaurant
      </h1>

      <RestaurantForm
        action={createRestaurantAction}
        hours={hoursFromStored(null)}
        ownerId={owner.id}
        ownerStatus={owner.status}
        knownAreas={knownAreas}
        facilityTypes={facilityTypes}
        submitLabel="Create listing"
      />
    </div>
  );
}
