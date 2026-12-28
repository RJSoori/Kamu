-- Undo for migrations/20261229120000_facilities_and_demo.sql, in case it has
-- to come off the live project. Run the demo_dataset_remove.sql first if the
-- 500 demo places are loaded (dropping is_demo would lose the marker).
-- The old function bodies are copied from 20261001120000 (restaurants_guard)
-- and 20261027120000 (match_restaurants). After running it, also delete the
-- migration's row: delete from supabase_migrations.schema_migrations
--   where version = '20261229120000';
-- 20261229120100 (search_chunks read-only) is a security fix; keep it.
begin;

drop trigger restaurants_stale_embedding on restaurants;
drop function restaurants_clear_stale_embedding();
drop trigger restaurants_check_facilities on restaurants;
drop function restaurants_check_facilities();
drop function restaurant_embedding_text(restaurants);

drop function match_restaurants(vector, int, text, text, text[]);
create function match_restaurants(
  query_embedding vector(384),
  match_count int default 8,
  filter_area text default null,
  filter_price text default null
)
returns table (
  id uuid,
  name text,
  area text,
  cuisine_type text[],
  price_range text,
  vibe_description text,
  cover_photo_url text,
  similarity float,
  evidence text[],
  matched_on_evidence boolean
)
language sql
stable
as $$
  with chunk_hits as (
    select
      c.restaurant_id,
      c.content,
      1 - (c.embedding <=> query_embedding) as sim,
      row_number() over (
        partition by c.restaurant_id
        order by c.embedding <=> query_embedding
      ) as rn
    from search_chunks c
    where c.embedding is not null
  ),
  best_chunks as (
    select
      restaurant_id,
      max(sim) as sim,
      array_agg(content order by sim desc) filter (where rn <= 2) as evidence
    from chunk_hits
    group by restaurant_id
  ),
  scored as (
    select
      r.*,
      1 - (r.vibe_embedding <=> query_embedding) as vibe_sim,
      b.sim as chunk_sim,
      b.evidence as chunk_evidence
    from restaurants r
    left join best_chunks b on b.restaurant_id = r.id
    where (r.vibe_embedding is not null or b.restaurant_id is not null)
      and (filter_area is null or r.area = filter_area)
      and (filter_price is null or r.price_range = filter_price)
  )
  select
    s.id,
    s.name,
    s.area,
    s.cuisine_type,
    s.price_range,
    s.vibe_description,
    s.cover_photo_url,
    -- greatest() skips nulls: a restaurant with no vibe embedding can still
    -- match on its menu or reviews, and vice versa.
    greatest(s.vibe_sim, s.chunk_sim) as similarity,
    coalesce(s.chunk_evidence, '{}') as evidence,
    coalesce(s.chunk_sim >= s.vibe_sim or s.vibe_sim is null, false)
      as matched_on_evidence
  from scored s
  order by similarity desc
  limit match_count;
$$;

grant execute on function match_restaurants(vector, int, text, text) to anon, authenticated;

create or replace function restaurants_guard()
returns trigger
language plpgsql
set search_path = public, pg_temp
as $$
begin
  if current_user in ('anon', 'authenticated') and not is_admin() then
    if tg_op = 'INSERT' then
      -- vibe_embedding is only ever written by the embed-restaurant Edge
      -- Function (service role). Letting owners write it directly would let
      -- them hand-pick a vector that ranks first for every mood search.
      new.vibe_embedding := null;
      new.hidden_by_admin := false;
      new.moderation_note := null;
    else
      new.vibe_embedding := old.vibe_embedding;
      new.hidden_by_admin := old.hidden_by_admin;
      new.moderation_note := old.moderation_note;
      new.created_at := old.created_at;
    end if;
  end if;

  return new;
end;
$$;

alter table restaurants
  drop column facilities,
  drop column noise_level,
  drop column is_demo;
drop table facility_types;

commit;
