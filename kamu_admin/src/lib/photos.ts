import { env } from "@/lib/env";

/**
 * Admin photo uploads go straight from the browser to Supabase Storage
 * (src/components/PhotoUploadField.tsx): Next's server actions cap request
 * bodies at 1 MB, too small for phone photos. The admin storage policies
 * (foundations migration) let admins write anywhere in the bucket; uploads
 * go under admin/ to keep them apart from owners/<uid>/.
 */
export const PHOTO_BUCKET = "restaurant-photos";
export const ADMIN_PHOTO_FOLDER = "admin";
export const MAX_PHOTO_BYTES = 5 * 1024 * 1024;
export const ALLOWED_PHOTO_TYPES = ["image/jpeg", "image/png", "image/webp"];

// The customer site only renders images from our own Supabase Storage
// (images.remotePatterns in kamu/next.config.ts); anything else shows broken.
export const PHOTO_URL_PREFIX = `${env.NEXT_PUBLIC_SUPABASE_URL}/storage/v1/object/public/`;
