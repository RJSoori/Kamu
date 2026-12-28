/** Shown wherever fictional demo listings (restaurants.is_demo) appear. */
export function DemoDataNote({ single = false }: { single?: boolean }) {
  return (
    <p className="rounded-2xl border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-900">
      <span className="font-semibold">Demo data:</span>{" "}
      {single
        ? "this place is fictional, made up for testing Kamu. Its menu, reviews and ratings are invented."
        : "some places shown here are fictional, made up for testing Kamu."}
    </p>
  );
}
