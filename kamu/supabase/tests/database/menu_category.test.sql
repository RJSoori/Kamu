-- pgTAP tests for migrations/20261229140000_menu_category_mains.sql:
-- "Main dishes", "Main course" and similar spellings are saved as "Mains".
-- One transaction, rolled back at the end.

begin;

create extension if not exists pgtap with schema extensions;

select plan(4);

insert into restaurants (id, name, area) values
  ('00000000-0000-0000-0000-0000000000e1', 'Menu Cafe', 'Kandy');

insert into menu_items (restaurant_id, item_name, category) values
  ('00000000-0000-0000-0000-0000000000e1', 'Fried rice', ' Main  Dishes '),
  ('00000000-0000-0000-0000-0000000000e1', 'Lamprais', 'MAIN COURSE'),
  ('00000000-0000-0000-0000-0000000000e1', 'Watalappan', 'Desserts'),
  ('00000000-0000-0000-0000-0000000000e1', 'Mainland soup', 'Mainland specials');

select is(
  (select category from menu_items where item_name = 'Fried rice'), 'Mains',
  'menu-card spelling "Main Dishes" (any case and spacing) is saved as Mains');
select is(
  (select category from menu_items where item_name = 'Lamprais'), 'Mains',
  '"MAIN COURSE" is saved as Mains');
select is(
  (select category from menu_items where item_name = 'Mainland soup'), 'Mainland specials',
  'other categories that only start with "main" are left alone');

update menu_items set category = 'Main dish' where item_name = 'Watalappan';
select is(
  (select category from menu_items where item_name = 'Watalappan'), 'Mains',
  'editing an item into "Main dish" also gives Mains');

select * from finish();
rollback;
