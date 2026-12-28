-- Facilities, noise level and a demo flag on restaurants, for the 500-place
-- demo dataset (kamu_dataset/) and for real listings alike.
--
--   * facility_types: the one fixed list of facilities (from FAC in
--     kamu_dataset/types_data.py). Apps read labels and filters from it;
--     restaurants.facilities may only hold its keys.
--   * restaurants.facilities / noise_level: owners edit them like any other
--     listing field. Cuisines already live in restaurants.cuisine_type.
--   * restaurants.is_demo: marks fictional listings. Only admins (or SQL)
--     can set it, so an owner can't hide a real listing as "demo" or the
--     other way round.
--   * restaurant_embedding_text(): vibe description + one sentence listing
--     the facilities. embed-restaurant embeds exactly this, so a search for
--     "pool table" finds places whose vibe text never mentions one.
--   * Changing the vibe or the facilities clears vibe_embedding; the apps
--     re-embed after saving (they already do when it's missing).
--   * match_restaurants gets a facilities filter (all must be present).
--
-- Meant to be applied once, like the other migrations.

-- ---------------------------------------------------------------------
-- 1. Facility list
-- ---------------------------------------------------------------------

create table facility_types (
  key text primary key,
  -- Short label for filters, checklists and the restaurant page.
  label text not null,
  -- How the embedding sentence says it (the dataset's first phrase).
  phrase text not null,
  -- Shown as a filter on the customer site.
  is_filter boolean not null default false,
  sort int not null
);

alter table facility_types enable row level security;

create policy "facility_types_select_all"
  on facility_types for select
  using (true);

grant select on table facility_types to anon, authenticated;
grant all on table facility_types to service_role;

insert into facility_types (key, label, phrase, is_filter, sort) values
  ('wifi', 'Wi-Fi', 'free Wi-Fi', true, 1),
  ('reading_corner', 'Reading corner', 'a reading corner with a shelf of books to borrow', true, 2),
  ('board_games', 'Board games', 'a shelf of board games to borrow', true, 3),
  ('pool_table', 'Pool table', 'a pool table at the back', true, 4),
  ('live_music', 'Live music', 'live music on weekend nights', true, 5),
  ('kids_play_area', 'Kids play area', 'a small play area for kids', true, 6),
  ('garden', 'Garden', 'garden seating under the trees', true, 7),
  ('rooftop', 'Rooftop', 'a rooftop deck', true, 8),
  ('sea_view', 'Sea view', 'a view of the sea', true, 9),
  ('parking', 'Parking', 'its own parking', true, 10),
  ('power_outlets', 'Plug points', 'plug points at most tables', false, 11),
  ('darts', 'Darts', 'a dartboard', false, 12),
  ('karaoke', 'Karaoke', 'a karaoke night every week', false, 13),
  ('sports_screens', 'Sports screens', 'big screens for cricket and rugby', false, 14),
  ('gaming_pcs', 'Gaming PCs', 'a row of gaming PCs', false, 15),
  ('consoles', 'Game consoles', 'consoles hooked up to large TVs', false, 16),
  ('outdoor_seating', 'Outdoor seating', 'outdoor tables', false, 17),
  ('lake_view', 'Lake view', 'a view over the lake', false, 18),
  ('mountain_view', 'Mountain view', 'a view of the hills', false, 19),
  ('private_room', 'Private room', 'a private room for groups', false, 20),
  ('resident_cats', 'Resident cats', 'resident cats that wander between the tables', false, 21),
  ('workshops', 'Workshops', 'weekend workshops', false, 22),
  ('tabletop_grill', 'Tabletop grill', 'grills built into the tables', false, 23),
  ('open_kitchen', 'Open kitchen', 'an open kitchen', false, 24),
  ('counter_seating', 'Counter seating', 'counter seats', false, 25),
  ('hammocks', 'Hammocks', 'hammocks and floor cushions', false, 26),
  ('art_display', 'Local art', 'work by local artists on the walls', false, 27),
  ('air_conditioning', 'Air conditioning', 'air conditioning', false, 28),
  ('takeaway', 'Takeaway', 'quick takeaway', false, 29),
  ('delivery', 'Delivery', 'delivery', false, 30),
  ('pet_friendly', 'Pet friendly', 'space for pets outside', false, 31),
  ('wheelchair_access', 'Step-free entry', 'step-free entry', false, 32),
  ('late_night', 'Open late', 'late opening hours', false, 33),
  ('serves_alcohol', 'Bar', 'a full bar', false, 34),
  ('buffet', 'Buffet', 'a buffet spread', false, 35);

-- ---------------------------------------------------------------------
-- 2. New restaurant columns
-- ---------------------------------------------------------------------

alter table restaurants
  add column facilities text[] not null default '{}',
  add column noise_level text check (noise_level in ('quiet', 'moderate', 'lively', 'loud')),
  add column is_demo boolean not null default false;

-- "Has all of these" filters (@>) use this.
create index restaurants_facilities_idx on restaurants using gin (facilities);

-- The 58 fictional places from demo_data.sql are demo data too.
update restaurants set is_demo = true where id::text like 'd3000000-%';

-- Only keys from facility_types. A trigger, not a check constraint, because
-- the list lives in a table.
create or replace function restaurants_check_facilities()
returns trigger
language plpgsql
set search_path = public, pg_temp
as $$
declare
  unknown text;
begin
  select f into unknown
  from unnest(new.facilities) as f
  where f not in (select key from facility_types)
  limit 1;

  if unknown is not null then
    raise exception 'Unknown facility: %', unknown using errcode = 'check_violation';
  end if;

  return new;
end;
$$;

create trigger restaurants_check_facilities
  before insert or update of facilities on restaurants
  for each row execute function restaurants_check_facilities();

-- ---------------------------------------------------------------------
-- 3. Guard: owners can't set is_demo
-- ---------------------------------------------------------------------

-- Same as 20261001120000_owner_verification_and_reports.sql, plus is_demo.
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
      new.is_demo := false;
    else
      new.vibe_embedding := old.vibe_embedding;
      new.hidden_by_admin := old.hidden_by_admin;
      new.moderation_note := old.moderation_note;
      new.is_demo := old.is_demo;
      new.created_at := old.created_at;
    end if;
  end if;

  return new;
end;
$$;

-- ---------------------------------------------------------------------
-- 4. What gets embedded, and keeping the embedding fresh
-- ---------------------------------------------------------------------

-- Vibe description + "Facilities: a, b." (null when both are empty). Takes
-- the row, so PostgREST exposes it as a computed column:
-- .select("id, restaurant_embedding_text"). Phrases are joined in key order
-- (collate "C", like Python's sorted()), matching the dataset's
-- facilities_text exactly.
create or replace function restaurant_embedding_text(r restaurants)
returns text
language sql
stable
set search_path = public, pg_temp
as $$
  select nullif(concat_ws(' ',
    nullif(trim(r.vibe_description), ''),
    (
      select 'Facilities: ' || string_agg(f.phrase, ', ' order by f.key collate "C") || '.'
      from facility_types f
      where f.key = any(r.facilities)
    )
  ), '');
$$;

grant execute on function restaurant_embedding_text(restaurants) to anon, authenticated, service_role;

-- Runs after restaurants_guard (triggers fire in name order), so for owners
-- it sees the pinned old embedding and clears it. An update that only sets
-- the embedding (embed-restaurant) changes neither text, so it's kept.
create or replace function restaurants_clear_stale_embedding()
returns trigger
language plpgsql
set search_path = public, pg_temp
as $$
begin
  if (new.vibe_description is distinct from old.vibe_description
      or new.facilities is distinct from old.facilities)
     and new.vibe_embedding is not distinct from old.vibe_embedding then
    new.vibe_embedding := null;
  end if;

  return new;
end;
$$;

create trigger restaurants_stale_embedding
  before update on restaurants
  for each row execute function restaurants_clear_stale_embedding();

-- ---------------------------------------------------------------------
-- 5. Search: facilities filter, and facilities in the results
-- ---------------------------------------------------------------------

-- Return type and signature change, so drop and recreate. Body otherwise
-- identical to 20261027120000_search_filters.sql.
drop function match_restaurants(vector, int, text, text);

create function match_restaurants(
  query_embedding vector(384),
  match_count int default 8,
  filter_area text default null,
  filter_price text default null,
  -- Restaurants must have every one of these (null or empty = no filter).
  filter_facilities text[] default null
)
returns table (
  id uuid,
  name text,
  area text,
  cuisine_type text[],
  price_range text,
  vibe_description text,
  cover_photo_url text,
  facilities text[],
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
      and (filter_facilities is null or r.facilities @> filter_facilities)
  )
  select
    s.id,
    s.name,
    s.area,
    s.cuisine_type,
    s.price_range,
    s.vibe_description,
    s.cover_photo_url,
    s.facilities,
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

grant execute on function match_restaurants(vector, int, text, text, text[]) to anon, authenticated;
