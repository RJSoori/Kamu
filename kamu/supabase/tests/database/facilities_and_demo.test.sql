-- pgTAP tests for migrations/20261229120000_facilities_and_demo.sql
-- (facility list, is_demo guard, embedding text, stale embeddings and the
-- match_restaurants facilities filter).
--
-- Run against a local stack:
--   npx supabase start
--   npx supabase test db
--
-- One transaction, rolled back at the end.
--
--   A  aaaaaaaa-...  approved restaurant owner, owns R1 (...c1)
--   R2 ...c2         admin-added restaurant, no owner

begin;

create extension if not exists pgtap with schema extensions;

select plan(17);

create schema tests;
grant usage on schema tests to anon, authenticated;

create function tests.act_as(uid uuid) returns void language plpgsql as $$
begin
  perform set_config(
    'request.jwt.claims',
    json_build_object('sub', uid, 'role', 'authenticated', 'email', uid::text || '@example.test')::text,
    true
  );
  perform set_config('role', 'authenticated', true);
end;
$$;

create function tests.act_as_anon() returns void language plpgsql as $$
begin
  perform set_config('request.jwt.claims', '{"role":"anon"}', true);
  perform set_config('role', 'anon', true);
end;
$$;

-- Fixtures (as postgres)
insert into auth.users (id, email, aud, role) values
  ('aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa', 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa@example.test', 'authenticated', 'authenticated');
insert into restaurant_owners (id, email, status) values
  ('aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa', 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa@example.test', 'approved');
insert into restaurants (id, name, area, is_published, owner_id, vibe_description, facilities) values
  ('00000000-0000-0000-0000-0000000000c1', 'Owner Cafe', 'Kandy', true,
   'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa', 'A quiet cafe.', array['wifi']);
insert into restaurants (id, name, area, is_published, vibe_description, facilities, is_demo) values
  ('00000000-0000-0000-0000-0000000000c2', 'Pool Hall', 'Kandy', true,
   'Loud bar.', array['pool_table', 'serves_alcohol'], true);

-- ---------------------------------------------------------------------
-- 1. The facility list
-- ---------------------------------------------------------------------

select is((select count(*)::int from facility_types), 35, 'all 35 dataset facilities are listed');

select throws_ok(
  $$ update restaurants set facilities = array['wifi', 'helipad']
     where id = '00000000-0000-0000-0000-0000000000c2' $$,
  '23514', 'Unknown facility: helipad',
  'a facility outside the list is refused'
);

select throws_ok(
  $$ update restaurants set noise_level = 'deafening'
     where id = '00000000-0000-0000-0000-0000000000c2' $$,
  '23514', null,
  'noise level must be quiet, moderate, lively or loud'
);

select tests.act_as_anon();

select is(
  (select label from facility_types where key = 'pool_table'),
  'Pool table',
  'anyone can read the facility labels'
);

select throws_ok(
  $$ insert into facility_types (key, label, phrase, sort) values ('helipad', 'Helipad', 'a helipad', 99) $$,
  '42501', null,
  'nobody but the service role can change the list'
);

reset role;

-- ---------------------------------------------------------------------
-- 2. Owners edit facilities and noise level, never is_demo
-- ---------------------------------------------------------------------

select tests.act_as('aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa');

select lives_ok(
  $$ update restaurants
     set facilities = array['wifi', 'board_games'], noise_level = 'quiet', is_demo = true
     where id = '00000000-0000-0000-0000-0000000000c1' $$,
  'an owner can update their listing'
);

reset role;

select is(
  (select facilities from restaurants where id = '00000000-0000-0000-0000-0000000000c1'),
  array['wifi', 'board_games'],
  'the owner''s facilities are saved'
);

select is(
  (select noise_level from restaurants where id = '00000000-0000-0000-0000-0000000000c1'),
  'quiet',
  'the owner''s noise level is saved'
);

select is(
  (select is_demo from restaurants where id = '00000000-0000-0000-0000-0000000000c1'),
  false,
  'an owner can''t mark their listing as demo'
);

select tests.act_as('aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa');

insert into restaurants (id, name, area, owner_id, is_demo) values
  ('00000000-0000-0000-0000-0000000000c3', 'New Place', 'Kandy', 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa', true);

reset role;

select is(
  (select is_demo from restaurants where id = '00000000-0000-0000-0000-0000000000c3'),
  false,
  'a new owner listing never starts as demo'
);

-- ---------------------------------------------------------------------
-- 3. Embedding text and stale embeddings
-- ---------------------------------------------------------------------

select is(
  (select restaurant_embedding_text(r) from restaurants r where id = '00000000-0000-0000-0000-0000000000c2'),
  'Loud bar. Facilities: a pool table at the back, a full bar.',
  'embedding text = vibe + facilities in key order'
);

select is(
  (select restaurant_embedding_text(r) from restaurants r where id = '00000000-0000-0000-0000-0000000000c3'),
  null,
  'no vibe and no facilities = nothing to embed'
);

-- Pretend embed-restaurant ran (it only sets the embedding).
update restaurants set vibe_embedding = array_fill(0.1, array[384])::vector
where id in ('00000000-0000-0000-0000-0000000000c1', '00000000-0000-0000-0000-0000000000c2');

select isnt(
  (select vibe_embedding from restaurants where id = '00000000-0000-0000-0000-0000000000c2'),
  null,
  'writing only the embedding keeps it'
);

select tests.act_as('aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa');
update restaurants set facilities = array['wifi'] where id = '00000000-0000-0000-0000-0000000000c1';
reset role;

select is(
  (select vibe_embedding from restaurants where id = '00000000-0000-0000-0000-0000000000c1'),
  null,
  'changing facilities clears the embedding so the app re-embeds'
);

update restaurants set name = 'Pool Hall 2' where id = '00000000-0000-0000-0000-0000000000c2';

select isnt(
  (select vibe_embedding from restaurants where id = '00000000-0000-0000-0000-0000000000c2'),
  null,
  'other edits keep the embedding'
);

-- ---------------------------------------------------------------------
-- 4. Search filter
-- ---------------------------------------------------------------------

update restaurants set vibe_embedding = array_fill(0.1, array[384])::vector
where id = '00000000-0000-0000-0000-0000000000c1';

select is(
  (select array_agg(name order by name) from match_restaurants(
    array_fill(0.1, array[384])::vector, 10, null, null, array['pool_table'])
   -- only this file's fixtures: a loaded demo dataset has pool tables too
   where name in ('Owner Cafe', 'Pool Hall 2')),
  array['Pool Hall 2'],
  'the facilities filter keeps only places that have them'
);

select is(
  (select count(*)::int from match_restaurants(
    array_fill(0.1, array[384])::vector, 10, 'Kandy', null, null)
   where name in ('Owner Cafe', 'Pool Hall 2')),
  2,
  'no facilities filter = no restriction'
);

select * from finish();
rollback;
