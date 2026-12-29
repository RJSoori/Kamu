-- pgTAP tests for migrations/20261229130000_dish_recogniser.sql
-- (dish_catalog, dish_predictions and the dish_recognise usage feature).
--
-- One transaction, rolled back at the end.
--
--   A  aaaaaaaa-...  approved owner of R1 (...d1)
--   B  bbbbbbbb-...  approved owner of R2 (...d2)

begin;

create extension if not exists pgtap with schema extensions;

select plan(16);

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
  ('aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa', 'a@example.test', 'authenticated', 'authenticated'),
  ('bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb', 'b@example.test', 'authenticated', 'authenticated');
insert into restaurant_owners (id, email, status) values
  ('aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa', 'a@example.test', 'approved'),
  ('bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb', 'b@example.test', 'approved');
insert into restaurants (id, name, area, owner_id) values
  ('00000000-0000-0000-0000-0000000000d1', 'A Cafe', 'Kandy', 'aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa'),
  ('00000000-0000-0000-0000-0000000000d2', 'B Cafe', 'Galle', 'bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb');
insert into dish_predictions (owner_id, restaurant_id, source, suggested_label, confidence, model_version, latency_ms) values
  ('aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa', '00000000-0000-0000-0000-0000000000d1', 'model', 'pizza', 0.93, '1.0.0', 120),
  ('bbbbbbbb-bbbb-bbbb-bbbb-bbbbbbbbbbbb', '00000000-0000-0000-0000-0000000000d2', 'gemini', null, null, null, 2400);

-- ---------------------------------------------------------------------
-- 1. Setup
-- ---------------------------------------------------------------------

select is((select count(*)::int from dish_catalog), 102, '101 dishes plus not_food are in the catalogue');
select is((select name from dish_catalog where label = 'not_food'), null, 'not_food has no suggestion');
select ok(
  (select bool_and(relrowsecurity) from pg_class where relname in ('dish_catalog', 'dish_predictions')),
  'RLS is on for both tables'
);
select lives_ok(
  $$ insert into owner_ai_usage (owner_id, feature) values ('aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa', 'dish_recognise') $$,
  'dish_recognise is a valid usage feature'
);
select throws_ok(
  $$ insert into dish_predictions (owner_id, restaurant_id, source, latency_ms)
     values ('aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa', '00000000-0000-0000-0000-0000000000d1', 'guess', 1) $$,
  '23514', null,
  'source must be model, gemini or none'
);

-- ---------------------------------------------------------------------
-- 2. The catalogue: owners read, nobody but the service role writes
-- ---------------------------------------------------------------------

select tests.act_as_anon();
select throws_ok($$ select * from dish_catalog $$, '42501', null, 'anon cannot read the catalogue');
select throws_ok($$ select * from dish_predictions $$, '42501', null, 'anon cannot read the prediction log');

select tests.act_as('aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa');
select is((select name from dish_catalog where label = 'pizza'), 'Pizza', 'an owner can read the catalogue');
select throws_ok(
  $$ update dish_catalog set name = 'Free Pizza' where label = 'pizza' $$,
  '42501', null, 'an owner cannot change the catalogue'
);

-- ---------------------------------------------------------------------
-- 3. The log: own rows only, final_name only
-- ---------------------------------------------------------------------

select is((select count(*)::int from dish_predictions), 1, 'an owner sees only their own predictions');
select is((select suggested_label from dish_predictions), 'pizza', 'and it is the right one');

update dish_predictions set final_name = 'Margherita Pizza';
select is(
  (select final_name from dish_predictions where restaurant_id = '00000000-0000-0000-0000-0000000000d1'),
  'Margherita Pizza', 'an owner can record the name they saved'
);

select throws_ok(
  $$ update dish_predictions set confidence = 1.0 $$,
  '42501', null, 'an owner cannot change any other column'
);
select throws_ok(
  $$ insert into dish_predictions (owner_id, restaurant_id, source, latency_ms)
     values ('aaaaaaaa-aaaa-aaaa-aaaa-aaaaaaaaaaaa', '00000000-0000-0000-0000-0000000000d1', 'model', 1) $$,
  '42501', null, 'an owner cannot add log rows'
);

update dish_predictions set final_name = 'Hijacked'
  where restaurant_id = '00000000-0000-0000-0000-0000000000d2';
reset role;
select is(
  (select final_name from dish_predictions where restaurant_id = '00000000-0000-0000-0000-0000000000d2'),
  null, 'an owner cannot touch another owner''s log row'
);

select throws_ok(
  $$ update dish_predictions set final_name = repeat('x', 121) $$,
  '23514', null, 'final_name is at most 120 characters'
);

select * from finish();
rollback;
