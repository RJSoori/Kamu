// Dish recogniser: an owner uploads a dish photo and gets a suggested name,
// category and description. See docs/kamu-dish-recogniser-guide.md.
//
// A fixed workflow, not an agent:
//   check login, ownership and daily limit
//     -> our model (dish service, 5 s timeout)
//          sure              -> name, category, description from dish_catalog
//          not food          -> warning only
//          unsure or down    -> Gemini -> cleaned like user input
//          Gemini also fails -> nothing (the owner fills the form as normal)
// Every call is logged in dish_predictions, without the photo. Nothing is
// saved to the menu here; the owner app saves only when the owner presses Save.
import { callGemini, hasGeminiKey, textOf } from "../_shared/gemini.ts";
import { activeOwner, LIMIT_REACHED, takeDailyQuota } from "../_shared/owner.ts";
import {
  type CatalogRow,
  cleanGeminiSuggestion,
  decide,
  GEMINI_PROMPT,
  GEMINI_SCHEMA,
  isModelResult,
  type ModelResult,
  type Suggestion,
} from "./dish.ts";

const UUID = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
const MAX_BYTES = 5 * 1024 * 1024;
const TYPES = ["image/jpeg", "image/png", "image/webp"];
const MODEL_TIMEOUT_MS = 5_000;
const GEMINI_TIMEOUT_MS = 25_000;

interface Reply {
  source: "model" | "gemini" | "none";
  not_food: boolean;
  suggestion: Suggestion | null;
  /** Top-3 dish names from our model when it was unsure. */
  alternatives: Suggestion[];
  prediction_id: number | null;
}

Deno.serve(async (req: Request) => {
  if (req.method !== "POST") {
    return new Response("Method not allowed", { status: 405 });
  }
  const started = Date.now();

  let restaurantId: string;
  let photoPath: string;
  try {
    const body = await req.json();
    restaurantId = String(body.restaurant_id ?? "");
    photoPath = String(body.photo_path ?? "");
    if (!UUID.test(restaurantId)) throw new Error();
  } catch {
    return json({ error: "Body must be { restaurant_id, photo_path }" }, 400);
  }

  const owner = await activeOwner(req);
  if (owner instanceof Response) return owner;

  // Only a photo this owner uploaded into their own folder.
  const ownPhoto = new RegExp(`^owners/${owner.ownerId}/[0-9a-f-]{36}\\.(jpg|png|webp)$`);
  if (!ownPhoto.test(photoPath)) {
    return json({ error: "Upload the photo again." }, 400);
  }
  const { data: canEdit } = await owner.caller.rpc("can_edit_restaurant", { rid: restaurantId });
  if (!canEdit) return json({ error: "Not your restaurant" }, 403);

  if (!(await takeDailyQuota(owner, "dish_recognise"))) {
    return json({ error: LIMIT_REACHED }, 429);
  }

  const photo = await fetch(
    `${Deno.env.get("SUPABASE_URL")}/storage/v1/object/public/restaurant-photos/${photoPath}`,
  );
  const mimeType = photo.headers.get("content-type") ?? "";
  const bytes = new Uint8Array(await photo.arrayBuffer());
  if (!photo.ok || !TYPES.includes(mimeType) || bytes.length > MAX_BYTES) {
    return json({ error: "That photo couldn't be read. Try a JPEG, PNG or WebP under 5 MB." }, 400);
  }

  const reply: Reply = { source: "none", not_food: false, suggestion: null, alternatives: [], prediction_id: null };
  let label: string | null = null;
  let confidence: number | null = null;
  let modelVersion: string | null = null;

  // 1. Our model.
  const result = await askModel(bytes, mimeType);
  if (result) {
    label = result.label;
    confidence = result.confidence;
    modelVersion = result.model_version;
    const { data: rows } = await owner.caller
      .from("dish_catalog")
      .select("label, name, category, description")
      .in("label", [result.label, ...result.top3.map((t) => t.label)]);
    const decision = decide(result, new Map((rows ?? []).map((r: CatalogRow) => [r.label, r])));
    if (decision.kind === "dish") {
      reply.source = "model";
      reply.suggestion = decision.suggestion;
    } else if (decision.kind === "not_food") {
      reply.source = "model";
      reply.not_food = true;
    } else {
      reply.alternatives = decision.alternatives;
    }
  }

  // 2. Gemini, only when the model was unsure or down.
  if (reply.source === "none" && hasGeminiKey()) {
    const gemini = await askGemini(bytes, mimeType);
    if (gemini) {
      reply.source = "gemini";
      reply.not_food = !gemini.is_food;
      reply.suggestion = gemini.is_food && gemini.name
        ? { name: gemini.name, category: gemini.category, description: gemini.description }
        : null;
      label = gemini.name;
      confidence = null;
    }
  }

  const { data: logged, error: logError } = await owner.service
    .from("dish_predictions")
    .insert({
      owner_id: owner.ownerId,
      restaurant_id: restaurantId,
      source: reply.source,
      suggested_label: label?.slice(0, 120) ?? null,
      confidence,
      model_version: reply.source === "gemini" ? "gemini" : modelVersion,
      latency_ms: Date.now() - started,
    })
    .select("id")
    .single();
  if (logError) console.error("recognise-dish: logging failed", logError);
  reply.prediction_id = logged?.id ?? null;

  return json(reply);
});

/** The dish service's answer, or null when it is not set up, down, slow or odd. */
async function askModel(bytes: Uint8Array, mimeType: string): Promise<ModelResult | null> {
  const url = Deno.env.get("DISH_SERVICE_URL");
  const secret = Deno.env.get("DISH_SERVICE_SECRET");
  if (!url || !secret) return null;
  try {
    const response = await fetch(`${url.replace(/\/$/, "")}/predict`, {
      method: "POST",
      headers: { "Content-Type": mimeType, "X-Service-Secret": secret },
      body: bytes,
      signal: AbortSignal.timeout(MODEL_TIMEOUT_MS),
    });
    if (!response.ok) {
      console.error("recognise-dish: model service", response.status);
      return null;
    }
    const body = await response.json();
    return isModelResult(body) ? body : null;
  } catch (err) {
    console.error("recognise-dish: model service unreachable", err);
    return null;
  }
}

async function askGemini(bytes: Uint8Array, mimeType: string) {
  try {
    const reply = await callGemini(
      {
        generationConfig: {
          temperature: 0,
          maxOutputTokens: 1024,
          responseMimeType: "application/json",
          responseSchema: GEMINI_SCHEMA,
        },
      },
      GEMINI_PROMPT,
      [{
        role: "user",
        parts: [{ inlineData: { mimeType, data: toBase64(bytes) } }, { text: "Suggest this dish." }],
      }],
      GEMINI_TIMEOUT_MS,
    );
    return cleanGeminiSuggestion(JSON.parse(textOf(reply)));
  } catch (err) {
    console.error("recognise-dish: Gemini failed", err);
    return null;
  }
}

function toBase64(bytes: Uint8Array): string {
  let binary = "";
  // Chunked: String.fromCharCode(...bytes) overflows the stack on big photos.
  for (let i = 0; i < bytes.length; i += 0x8000) {
    binary += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
  }
  return btoa(binary);
}

function json(body: unknown, status = 200): Response {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}
