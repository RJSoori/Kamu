-- search_chunks is meant to be read-only for clients (20261025120000 grants
-- only select), but Supabase's default privileges on the public schema also
-- give anon/authenticated insert, update, delete and truncate. RLS already
-- blocks row writes; truncate skips RLS, so take the extra privileges away.
-- The chunk writers (sync_menu_item_chunk, sync_review_chunk) are SECURITY
-- DEFINER and embed-chunks uses the service role, so neither needs them.
revoke insert, update, delete, truncate, references, trigger
  on table search_chunks from anon, authenticated;
