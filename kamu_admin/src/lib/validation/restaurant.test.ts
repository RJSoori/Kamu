import { describe, expect, it } from "vitest";
import {
  hoursFromStored,
  parseMenuItemForm,
  parseOpeningHours,
  parsePhotoUrl,
  parseRestaurantForm,
} from "./restaurant";

const PREFIX = "https://example.supabase.co/storage/v1/object/public/";

function form(fields: Record<string, string>): FormData {
  const formData = new FormData();
  for (const [key, value] of Object.entries(fields)) {
    formData.set(key, value);
  }
  return formData;
}

const validRestaurant = {
  name: "  Ceylon Leaf Cafe ",
  area: "Colombo 03",
  address: "",
  price_range: "$$",
  latitude: "",
  longitude: "",
  cuisine_type: "Cafe, Sri Lankan, ",
  vibe_description: "Quiet garden cafe with soft lighting, good for reading alone. Try the pol roti with lunu miris.",
  is_published: "on",
};

describe("parseRestaurantForm", () => {
  it("parses and normalizes a valid form", () => {
    expect(parseRestaurantForm(form(validRestaurant), PREFIX)).toEqual({
      ok: true,
      data: {
        name: "Ceylon Leaf Cafe",
        area: "Colombo 03",
        address: null,
        price_range: "$$",
        latitude: null,
        longitude: null,
        cuisine_type: ["Cafe", "Sri Lankan"],
        vibe_description: validRestaurant.vibe_description,
        is_published: true,
        opening_hours: null,
        cover_photo_url: null,
      },
    });
  });

  it("lets an admin save a draft without a vibe description", () => {
    const result = parseRestaurantForm(form({ ...validRestaurant, vibe_description: "  " }), PREFIX);
    expect(result.ok && result.data.vibe_description).toBeNull();
  });

  it.each([
    ["name", { name: "  " }, "Restaurant name is required."],
    ["area", { area: "" }, "Area is required"],
    ["price range", { price_range: "$$$$" }, "Choose a price range."],
    ["latitude", { latitude: "abc", longitude: "79.8" }, "Latitude must be"],
    ["only one coordinate", { latitude: "6.9", longitude: "" }, "both latitude and longitude"],
    ["short vibe", { vibe_description: "Nice food!" }, "at least 80 characters"],
    ["long vibe", { vibe_description: "x".repeat(1001) }, "at most 1000 characters"],
  ])("rejects a bad %s", (_label, override, message) => {
    const result = parseRestaurantForm(form({ ...validRestaurant, ...override }), PREFIX);
    expect(!result.ok && result.error).toContain(message);
  });

  it("accepts a photo from Kamu's storage, owners' folders included, but nothing external", () => {
    const ownerPhoto = `${PREFIX}restaurant-photos/owners/o1/a.jpg`;
    const kept = parseRestaurantForm(form({ ...validRestaurant, cover_photo_url: ownerPhoto }), PREFIX);
    expect(kept.ok && kept.data.cover_photo_url).toBe(ownerPhoto);

    const external = parseRestaurantForm(
      form({ ...validRestaurant, cover_photo_url: "https://evil.example/x.jpg" }),
      PREFIX,
    );
    expect(external.ok).toBe(false);
  });
});

describe("parsePhotoUrl", () => {
  it("rejects path traversal", () => {
    expect(parsePhotoUrl(`${PREFIX}../x.jpg`, PREFIX).ok).toBe(false);
  });
});

describe("opening hours", () => {
  it("round-trips the stored format", () => {
    const stored = { mon: "7:30-19:00", sun: "Closed" };
    const week = hoursFromStored(stored);
    const formData = new FormData();
    for (const [day, hours] of Object.entries(week)) {
      formData.set(`hours.${day}.open`, hours.open);
      formData.set(`hours.${day}.close`, hours.close);
      if (hours.closed) formData.set(`hours.${day}.closed`, "on");
    }
    expect(parseOpeningHours(formData)).toEqual({ ok: true, data: stored });
  });

  it("rejects a half-filled day", () => {
    const result = parseOpeningHours(form({ "hours.mon.open": "08:00" }));
    expect(!result.ok && result.error).toContain("Monday: enter both");
  });
});

describe("parseMenuItemForm", () => {
  it.each([
    ["missing name", { item_name: "" }, "Item name is required."],
    ["non-numeric price", { item_name: "Tea", price: "free" }, "Price must be"],
  ])("rejects a %s", (_label, fields, message) => {
    const result = parseMenuItemForm(form(fields), PREFIX);
    expect(!result.ok && result.error).toContain(message);
  });
});
