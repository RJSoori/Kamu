-- One "Mains" section per menu. Menu cards say "Main dishes" or "Main course",
-- while the owner form's suggested category and the dish recogniser say
-- "Mains", so a restaurant's menu showed two sections for the same dishes.
-- Done in the database so every app (owner portal, menu import, admin) agrees.

create or replace function normalize_menu_category()
returns trigger
language plpgsql
set search_path = public, pg_temp
as $$
begin
  if lower(regexp_replace(btrim(new.category), '\s+', ' ', 'g'))
     in ('main', 'mains', 'main dish', 'main dishes', 'main course', 'main courses') then
    new.category := 'Mains';
  end if;
  return new;
end;
$$;

create trigger menu_items_normalize_category
  before insert or update of category on menu_items
  for each row execute function normalize_menu_category();

-- Items already saved: re-setting the category lets the trigger above decide.
update menu_items
set category = category
where category ~* '^\s*main' and category <> 'Mains';
