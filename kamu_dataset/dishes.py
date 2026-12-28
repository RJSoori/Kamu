"""Dish list. id|name|category|low|high|flags|food101 class|description
low/high = LKR range seen across the market, from cheapest to most expensive venues.
flags: S price range based on a published 2026-ish price, otherwise it is an estimate
       M meat, F fish/seafood, P pork, B beef, G egg, A alcohol, V no meat/fish/egg"""
RAW = """
rc_veg|Vegetable Rice and Curry|Mains|300|1000|SV||Rice with dhal, vegetable curries, sambol and papadam.
rc_chicken|Chicken Rice and Curry|Mains|450|1500|SM||Rice with chicken curry, dhal, vegetables and sambol.
rc_fish|Fish Rice and Curry|Mains|450|1500|SF||Rice with fish curry, dhal, vegetables and sambol.
lamprais|Chicken Lamprais|Mains|800|2200|MFG||Rice, chicken curry, cutlet, egg and blachan baked in banana leaf.
kottu_veg|Vegetable Kottu|Mains|400|1200|SV||Chopped godamba roti cooked on the griddle with vegetables.
kottu_egg|Egg Kottu|Mains|450|1400|SG||Chopped roti with egg, vegetables and curry gravy.
kottu_chicken|Chicken Kottu|Mains|600|1800|SM||Chopped roti with chicken, vegetables and spicy gravy.
kottu_cheese|Chicken Cheese Kottu|Mains|900|2500|SM||Chicken kottu finished with a creamy cheese sauce.
kottu_seafood|Seafood Kottu|Mains|950|3000|SF||Chopped roti with prawns, cuttlefish and vegetables.
fr_veg|Vegetable Fried Rice|Mains|450|1500|V|fried_rice|Rice stir-fried with vegetables.
fr_chicken|Chicken Fried Rice|Mains|700|2000|SM|fried_rice|Rice stir-fried with chicken, egg and vegetables.
fr_seafood|Seafood Fried Rice|Mains|900|2600|F|fried_rice|Rice stir-fried with prawns and cuttlefish.
nasi|Nasi Goreng|Mains|900|2600|MG|fried_rice|Spiced fried rice topped with a fried egg.
hopper_plain|Plain Hopper|Breakfast|40|250|V||Crisp bowl-shaped rice flour pancake.
hopper_egg|Egg Hopper|Breakfast|100|450|G||Hopper with an egg cooked in the centre.
string_hoppers|String Hopper Set|Breakfast|250|1100|V||Steamed rice noodle nests with kiri hodi and sambol.
pittu|Pittu with Kiri Hodi|Breakfast|250|1100|V||Steamed rice flour and coconut with coconut gravy.
kiribath|Kiribath with Lunu Miris|Breakfast|200|900|V||Coconut milk rice with chilli onion sambol.
pol_roti|Pol Roti with Lunu Miris|Breakfast|120|800|V||Griddled coconut flatbread with chilli sambol.
paratha|Paratha with Gravy|Breakfast|150|700|M||Flaky layered flatbread with curry gravy.
paratha_dhal|Paratha with Dhal|Breakfast|130|650|V||Flaky layered flatbread with dhal curry.
devilled_chicken|Devilled Chicken|Mains|900|2600|M||Chicken stir-fried with capsicum, onion and chilli sauce.
devilled_cuttle|Hot Butter Cuttlefish|Starters|1300|3400|F|fried_calamari|Crispy cuttlefish tossed with butter, chilli and spring onion.
black_pork|Black Pork Curry|Mains|1200|3600|P||Pork slow cooked with dark roasted spices and goraka.
polos|Polos Curry with Rice|Mains|600|2200|V||Young jackfruit curry served with rice.
wattalappam|Wattalappam|Desserts|200|1100|G||Steamed jaggery, coconut milk and egg pudding.
curd|Buffalo Curd and Treacle|Desserts|200|900|V||Thick curd with kithul treacle.
fish_bun|Fish Bun|Short Eats|80|270|SF||Soft baked bun with spiced fish and potato.
seeni_bun|Seeni Sambol Bun|Short Eats|80|250|SV||Soft bun filled with sweet and spicy onion.
egg_roll|Egg Roll|Short Eats|90|280|G||Crumbed and fried pancake roll with egg.
fish_roll|Fish Roll|Short Eats|80|250|SF||Crumbed and fried pancake roll with fish filling.
patty|Chicken Patty|Short Eats|90|270|M||Half-moon fried pastry with chicken filling.
cutlet|Fish Cutlet|Short Eats|70|230|F||Crumbed and fried ball of fish and potato.
veg_roti|Vegetable Roti|Short Eats|80|250|V||Folded flatbread with spiced potato and leek.
samosa|Vegetable Samosa|Short Eats|70|250|SV|samosa|Crisp pastry with spiced potato and peas.
vade|Ulundu Vade|Short Eats|50|250|V||Fried urad dhal ring, crisp outside and soft inside.
isso_vade|Isso Vade|Short Eats|120|400|SF||Fried lentil cake topped with prawns.
butter_cake|Butter Cake Slice|Desserts|80|450|G||Plain sponge cake with a rich butter flavour.
tea_plain|Plain Tea|Drinks|40|400|SV||Black Ceylon tea.
tea_milk|Milk Tea|Drinks|90|500|SV||Strong Ceylon tea with milk.
lime|Fresh Lime Juice|Drinks|150|750|V||Freshly squeezed lime with sugar or soda.
king_coconut|King Coconut|Drinks|150|600|V||Chilled thambili served in the shell.
mango_juice|Mango Juice|Drinks|250|950|V||Blended ripe mango.
woodapple|Woodapple Juice|Drinks|200|800|V||Thick and tangy woodapple with jaggery.
faluda|Faluda|Drinks|300|1000|V||Rose milk with basil seeds, jelly and ice cream.
iced_milo|Iced Milo|Drinks|200|750|V||Cold chocolate malt drink.
soft_drink|Soft Drink|Drinks|120|500|V||Chilled bottled drink.
water_melon|Watermelon Juice|Drinks|250|850|V||Fresh watermelon blended with ice.
masala_dosa|Masala Thosai|Mains|250|950|SV||Crisp fermented crepe with potato masala, sambar and chutney.
ghee_dosa|Ghee Thosai|Mains|220|900|V||Crisp thosai cooked with ghee, served with sambar.
idli|Idli Set|Breakfast|180|750|V||Steamed rice cakes with sambar and chutney.
veg_thali|Vegetable Thali|Mains|250|1300|SV||Rice with dhal, vegetable curries, rasam and curd.
pongal|Ven Pongal|Breakfast|220|800|V||Soft rice and lentils with pepper and ghee.
veg_biryani|Vegetable Biryani|Mains|600|1800|SV||Spiced basmati rice with vegetables and raita.
chicken_biryani|Chicken Biryani|Mains|900|2600|SM||Spiced basmati rice with chicken, egg and raita.
mutton_biryani|Mutton Biryani|Mains|1200|3400|SM||Spiced basmati rice with slow-cooked mutton.
sawan|Chicken Sawan for Six|Sharing|7500|16000|M||Large sharing platter of rice, chicken and sides.
shawarma|Chicken Shawarma|Mains|500|1500|M||Spiced chicken and garlic sauce rolled in flatbread.
beef_curry|Beef Curry with Roti|Mains|700|2200|B||Spicy beef curry with flatbread.
butter_chicken|Butter Chicken|Mains|1300|3200|M||Tandoori chicken in a creamy tomato gravy.
paneer|Paneer Butter Masala|Mains|1200|2900|V||Paneer in a mild tomato and cream gravy.
tandoori|Tandoori Chicken|Mains|1400|3400|M||Chicken marinated in yoghurt and spice, cooked in a tandoor.
naan|Garlic Naan|Sides|250|900|V||Tandoor flatbread with garlic butter.
dal_makhani|Dal Makhani|Mains|800|2200|V||Black lentils simmered with butter and cream.
gulab|Gulab Jamun|Desserts|250|1100|V||Milk dumplings in cardamom syrup.
lassi|Mango Lassi|Drinks|300|1100|V||Sweet yoghurt and mango drink.
crab_curry|Jaffna Crab Curry|Mains|1500|3500|SF||Crab in a dark, peppery roasted spice gravy.
kool|Odiyal Kool|Mains|700|2200|F||Thick northern seafood broth with palmyrah flour.
prawn_curry|Prawn Curry|Mains|1000|3200|F||Prawns in a spiced coconut gravy.
mutton_poriyal|Mutton Poriyal|Mains|900|2800|M||Dry-fried mutton with curry leaves and roasted spice.
vanilla_ice|Vanilla Ice Cream|Desserts|150|850|V|ice_cream|Two scoops of vanilla ice cream.
sundae|Special Fruit Sundae|Desserts|400|1500|V|ice_cream|Ice cream with fruit, jelly, nuts and syrup.
choc_sundae|Chocolate Sundae|Desserts|450|1600|V|ice_cream|Chocolate ice cream with fudge sauce and nuts.
milkshake|Chocolate Milkshake|Drinks|400|1500|V||Thick chocolate shake.
gelato|Two Scoop Gelato|Desserts|700|1600|V|ice_cream|Slow-churned gelato in a cup or cone.
americano|Americano|Drinks|400|1250|SV||Espresso with hot water.
cappuccino|Cappuccino|Drinks|440|1300|SV||Espresso with steamed milk and foam.
latte|Cafe Latte|Drinks|470|1350|SV||Espresso with steamed milk.
flat_white|Flat White|Drinks|600|1300|SV||Double espresso with silky milk.
v60|Pour Over Coffee|Drinks|800|1800|V||Single origin coffee brewed by hand.
iced_latte|Iced Latte|Drinks|650|1450|SV||Espresso with cold milk over ice.
cold_brew|Cold Brew|Drinks|700|1500|V||Slow-steeped coffee served over ice.
matcha|Iced Matcha Latte|Drinks|900|1900|V||Green tea powder whisked with cold milk.
hot_choc|Hot Chocolate|Drinks|600|1560|SV||Rich chocolate with steamed milk.
iced_tea|Iced Lemon Tea|Drinks|300|1100|V||Chilled Ceylon tea with lemon.
tea_pot|Pot of Single Estate Tea|Drinks|600|1800|V||Loose leaf Ceylon tea served in a pot.
high_tea|High Tea for Two|Sharing|4500|12000|MG||Tiered stand of savouries, scones and cakes with tea.
scones|Scones with Jam and Cream|Desserts|600|1700|G||Warm scones with jam and cream.
croissant|Butter Croissant|Bakery|290|950|SV||Flaky laminated butter pastry.
pain_choc|Pain au Chocolat|Bakery|420|1150|SV||Croissant pastry with dark chocolate.
almond_croissant|Almond Croissant|Bakery|800|2050|SG||Twice-baked croissant with almond cream.
baguette_sand|Chicken Baguette Sandwich|Mains|1100|2300|SM||Baguette with chicken, lettuce and mustard mayonnaise.
crepe|Lemon Sugar Crepe|Desserts|900|1800|SG||Thin French pancake with lemon and sugar.
macarons|Macaron Box of Four|Desserts|1000|2400|G|macarons|Almond meringue shells with ganache.
quiche|Mushroom Quiche|Mains|800|1900|G||Savoury egg custard tart with mushroom.
cinnamon_roll|Cinnamon Roll|Bakery|420|1150|SV||Soft swirled bun with cinnamon sugar.
sourdough|Avocado Sourdough Toast|Breakfast|1100|2800|G||Toasted sourdough with avocado and a poached egg.
eggs_ben|Eggs Benedict|Breakfast|1400|3000|MG|eggs_benedict|Poached eggs and chicken ham on toast with hollandaise.
pancakes|Banana Pancakes|Breakfast|700|2200|G|pancakes|Pancakes with banana and treacle.
french_toast|French Toast|Breakfast|900|2300|G|french_toast|Egg-soaked bread with fruit and syrup.
waffles|Chocolate Waffles|Desserts|900|2300|G|waffles|Crisp waffles with chocolate sauce and ice cream.
smoothie_bowl|Tropical Smoothie Bowl|Breakfast|850|1900|SV||Blended banana and mango with granola and fruit.
granola|Granola with Curd|Breakfast|700|1700|V||Toasted granola with buffalo curd and fruit.
shakshuka|Shakshuka|Breakfast|1300|2700|G||Eggs baked in spiced tomato sauce.
buddha_bowl|Vegan Grain Bowl|Mains|1400|2900|V||Grains, roast vegetables, chickpeas and tahini.
falafel|Falafel Wrap|Mains|1000|2300|V|falafel|Chickpea fritters with salad in flatbread.
smoothie|Mango Smoothie|Drinks|600|1500|V||Mango blended with yoghurt.
detox|Green Juice|Drinks|600|1500|V||Cucumber, gotukola, apple and lime.
club|Club Sandwich|Mains|950|2600|MG|club_sandwich|Toasted triple-layer sandwich with chicken and egg.
grilled_cheese|Grilled Cheese Sandwich|Mains|700|1800|V|grilled_cheese_sandwich|Toasted sandwich with melted cheese.
caesar|Chicken Caesar Salad|Mains|1300|3000|M|caesar_salad|Lettuce, chicken, croutons and parmesan dressing.
choc_cake|Chocolate Cake Slice|Desserts|350|1500|G|chocolate_cake|Moist chocolate sponge with ganache.
cheesecake|Baked Cheesecake|Desserts|700|1800|G|cheesecake|Creamy cheesecake on a biscuit base.
carrot_cake|Carrot Cake|Desserts|550|1500|G|carrot_cake|Spiced carrot sponge with cream cheese icing.
red_velvet|Red Velvet Cake|Desserts|550|1600|G|red_velvet_cake|Red cocoa sponge with cream cheese icing.
brownie|Brownie with Ice Cream|Desserts|500|1700|G||Warm chocolate brownie with vanilla ice cream.
cupcake|Vanilla Cupcake|Desserts|250|900|SG|cup_cakes|Small vanilla cake with buttercream.
bubble_tea|Bubble Milk Tea|Drinks|600|1500|V||Milk tea with chewy tapioca pearls.
margherita|Margherita Pizza|Mains|1800|3250|SV|pizza|Tomato, mozzarella and basil.
pepperoni|Pepperoni Pizza|Mains|2200|3900|SP|pizza|Tomato, mozzarella and pepperoni.
chicken_pizza|Spicy Chicken Pizza|Mains|2000|3850|SM|pizza|Tomato, mozzarella, chicken and chilli.
quattro|Four Cheese Pizza|Mains|2080|4100|SV|pizza|Four cheeses on a thin crust.
carbonara|Spaghetti Carbonara|Mains|2080|4180|SPG|spaghetti_carbonara|Spaghetti with egg, cheese and cured pork.
bolognese|Spaghetti Bolognese|Mains|1900|3700|SB|spaghetti_bolognese|Spaghetti with slow-cooked beef ragu.
aglio|Spaghetti Aglio e Olio|Mains|1500|3000|V||Spaghetti with garlic, chilli and olive oil.
lasagne|Beef Lasagne|Mains|1900|3900|B|lasagna|Layered pasta with beef, tomato and bechamel.
gnocchi|Gnocchi with Pesto|Mains|2100|4200|V|gnocchi|Potato dumplings with basil pesto.
risotto|Mushroom Risotto|Mains|2200|4600|V|risotto|Creamy arborio rice with mushroom.
bruschetta|Tomato Bruschetta|Starters|900|2100|V|bruschetta|Toasted bread with tomato, garlic and basil.
garlic_bread|Garlic Bread|Sides|500|1500|V|garlic_bread|Toasted bread with garlic butter.
tiramisu|Tiramisu|Desserts|900|1900|SG|tiramisu|Coffee-soaked sponge with mascarpone.
panna_cotta|Panna Cotta|Desserts|800|1900|V|panna_cotta|Set cream with berry sauce.
onion_soup|French Onion Soup|Starters|1600|3600|B|french_onion_soup|Slow-cooked onion broth with cheese toast.
steak_frites|Steak Frites|Mains|5200|8900|SB|steak|Grilled steak with fries and pepper sauce.
duck_confit|Duck Confit|Mains|6200|9900|SM||Slow-cooked duck leg with potatoes.
coq|Coq au Vin|Mains|4800|8500|SMA||Chicken braised in red wine with mushroom.
bouillabaisse|Fish Stew Marseille Style|Mains|5200|9500|SF||Seafood in a saffron and tomato broth.
brulee|Creme Brulee|Desserts|1400|2600|SG|creme_brulee|Vanilla custard with a caramelised sugar top.
tarte|Tarte Tatin|Desserts|1500|2600|SG||Caramelised upside-down apple tart.
salmon_nigiri|Salmon Nigiri (2 pcs)|Starters|950|1900|SF|sushi|Salmon over pressed sushi rice.
maki|Salmon Avocado Maki (8 pcs)|Mains|1700|3300|SF|sushi|Rice and nori roll with salmon and avocado.
veg_maki|Avocado Maki (8 pcs)|Mains|1100|2400|V|sushi|Rice and nori roll with avocado.
sashimi|Salmon Sashimi|Starters|2900|5900|SF|sashimi|Sliced raw salmon with wasabi and soy.
ramen_miso|Miso Ramen|Mains|2300|3500|SM|ramen|Wheat noodles in miso broth with chicken and egg.
ramen_beef|Shoyu Beef Ramen|Mains|2600|3900|SB|ramen|Wheat noodles in soy broth with sliced beef.
katsu|Chicken Katsu Curry|Mains|2100|3900|SM||Crumbed chicken with Japanese curry and rice.
teriyaki|Teriyaki Chicken Donburi|Mains|2200|3600|SM||Glazed chicken over rice.
gyoza|Chicken Gyoza|Starters|1200|2500|M|gyoza|Pan-fried dumplings with soy dipping sauce.
edamame|Edamame|Starters|700|1700|V|edamame|Steamed soy beans with sea salt.
tempura|Prawn Tempura|Starters|1900|4000|F||Prawns in a light crisp batter.
miso_soup|Miso Soup|Starters|500|1400|V|miso_soup|Soy bean broth with tofu and seaweed.
mochi|Mochi Ice Cream|Desserts|800|1900|V||Ice cream wrapped in soft rice dough.
bibimbap|Bibimbap|Mains|2500|3500|SMG|bibimbap|Rice with vegetables, chicken, egg and chilli paste.
kimchi_stew|Kimchi Stew|Mains|2700|3900|SP||Spicy kimchi and pork stew with rice.
samgyeopsal|Grilled Pork Belly|Mains|3500|5600|SP||Pork belly grilled at the table with lettuce wraps.
bulgogi|Beef Bulgogi|Mains|3500|6000|B||Marinated beef grilled at the table.
kfc|Korean Fried Chicken|Starters|2200|3700|SM|chicken_wings|Double-fried chicken in a sweet chilli glaze.
tteokbokki|Tteokbokki|Starters|1700|3000|F||Chewy rice cakes in spicy sauce with fish cake.
gimbap|Vegetable Gimbap|Starters|1600|2700|V||Rice and vegetables rolled in seaweed.
dumplings|Steamed Chicken Dumplings|Starters|900|2300|M|dumplings|Soft dumplings with chilli oil.
spring_rolls|Vegetable Spring Rolls|Starters|600|1700|V|spring_rolls|Crisp rolls with vegetables and sweet chilli dip.
hot_sour|Hot and Sour Soup|Starters|600|1700|MG|hot_and_sour_soup|Peppery chicken broth with egg and mushroom.
sweet_sour|Sweet and Sour Chicken|Mains|1300|3100|M||Battered chicken with pineapple and peppers.
chilli_crab|Chilli Crab|Mains|3800|9500|F||Whole crab in sweet and spicy tomato chilli sauce.
noodles|Chicken Chow Mein|Mains|900|2400|M||Stir-fried noodles with chicken and vegetables.
kankun|Kankun with Garlic|Sides|600|1700|V||Stir-fried water spinach with garlic.
peking|Peking Duck|Sharing|5500|13000|M|peking_duck|Crisp roast duck with pancakes and plum sauce.
pad_thai|Chicken Pad Thai|Mains|1500|3200|MG|pad_thai|Rice noodles with tamarind, peanuts and egg.
tom_yum|Tom Yum Prawn Soup|Starters|1300|3000|F||Hot and sour soup with prawns and lemongrass.
green_curry|Thai Green Curry|Mains|1700|3500|M||Chicken in green chilli and coconut curry with rice.
som_tam|Green Papaya Salad|Starters|1000|2300|F||Shredded papaya with lime, chilli and fish sauce.
mango_sticky|Mango Sticky Rice|Desserts|900|2100|V||Sweet coconut rice with ripe mango.
burger_chicken|Crispy Chicken Burger|Mains|800|2700|M|hamburger|Fried chicken, slaw and spicy mayonnaise.
burger_beef|Beef Cheeseburger|Mains|1100|3400|B|hamburger|Grilled beef patty with cheese and pickles.
burger_veg|Spiced Chickpea Burger|Mains|800|2300|V|hamburger|Chickpea patty with salad and chutney.
hot_dog|Loaded Hot Dog|Mains|600|1900|M|hot_dog|Chicken sausage in a bun with onion and sauces.
wings|Spicy Chicken Wings|Starters|1000|2850|SM|chicken_wings|Fried wings in hot sauce.
fries|French Fries|Sides|450|1500|V|french_fries|Crisp salted potato fries.
loaded_fries|Cheese Loaded Fries|Sides|800|2200|V|french_fries|Fries with cheese sauce and jalapeno.
onion_rings|Onion Rings|Sides|600|1500|V|onion_rings|Battered and fried onion rings.
nachos|Loaded Nachos|Starters|1200|3000|M|nachos|Corn chips with chicken, cheese and salsa.
tacos|Fish Tacos|Mains|1300|2900|F|tacos|Soft tacos with fried fish, slaw and lime.
fish_chips|Fish and Chips|Mains|1500|3700|F|fish_and_chips|Battered fish with fries and tartare sauce.
mixed_grill|Mixed Grill Platter|Sharing|3500|9000|MB||Grilled chicken, beef and sausage with sides.
grilled_chicken|Grilled Chicken with Mash|Mains|1600|3900|M||Grilled chicken breast with mash and pepper sauce.
tuna_steak|Grilled Tuna Steak|Mains|1000|3400|SF||Seared yellowfin tuna with rice or salad.
seer|Grilled Seer Fish|Mains|1600|4300|F||Seer fish steak with garlic butter.
prawns_garlic|Garlic Butter Prawns|Mains|2000|5200|F||Prawns cooked in garlic butter.
seafood_platter|Mixed Seafood Platter|Sharing|5500|16000|F||Grilled fish, prawns, cuttlefish and crab.
calamari|Fried Calamari|Starters|1300|3300|F|fried_calamari|Crumbed squid rings with lime mayonnaise.
lobster|Grilled Lobster|Mains|7500|19000|F||Lobster grilled with herb butter.
salmon_main|Pan-Seared Salmon|Mains|4200|8900|F|grilled_salmon|Salmon fillet with vegetables and lemon butter.
tenderloin|Beef Tenderloin|Mains|4800|9800|B|filet_mignon|Beef fillet with potato and red wine jus.
tasting|Six Course Tasting Menu|Sharing|9500|24000|FMG||A set menu that changes with the season.
buffet_lunch|Lunch Buffet|Sharing|4500|9500|MFG||Sri Lankan and international buffet with desserts.
buffet_dinner|Dinner Buffet|Sharing|5500|13000|MFG||Live cooking stations, grills, seafood and desserts.
hopper_flight|Hopper Tasting Flight|Mains|1300|3400|G||Small hoppers with three sambols and an egg hopper.
jackfruit_taco|Jackfruit Roti Tacos|Starters|1100|2700|V||Pulled young jackfruit in crisp mini roti.
kochchi_prawn|Kochchi Prawns|Starters|1700|4200|F||Prawns tossed with fiery kochchi chilli.
coconut_mousse|Kithul Coconut Mousse|Desserts|900|2300|V||Coconut mousse with kithul treacle.
beer|Local Lager|Drinks|900|2400|AV||Chilled Sri Lankan lager.
arrack_sour|Arrack Sour|Drinks|1400|3600|AV||Coconut arrack shaken with lime and sugar.
mojito|Classic Mojito|Drinks|1500|3900|AV||White rum with mint, lime and soda.
wine|Glass of House Wine|Drinks|1700|4300|AV||Red or white house wine.
sake|Hot Sake|Drinks|2200|5200|AV||Warm rice wine served in a small flask.
soju|Soju Bottle|Drinks|3200|6500|AV||Chilled Korean spirit to share.
mocktail|Passion Fruit Cooler|Drinks|600|2000|V||Passion fruit, lime, mint and soda.
bites|Devilled Peanuts and Cashews|Starters|600|1900|V||Fried nuts with chilli, curry leaves and salt.
sausage_dev|Devilled Sausages|Starters|900|2400|M||Chicken sausages with onion and chilli sauce.
"""
DISHES={}
for line in RAW.strip().splitlines():
    i,n,c,lo,hi,fl,f101,d=line.split("|")
    assert i not in DISHES,i
    DISHES[i]=dict(id=i,name=n,category=c,lo=int(lo),hi=int(hi),flags=set(fl)-{"S"},sourced="S" in fl,food101=f101,desc=d)
FOOD101=set("""apple_pie baby_back_ribs baklava beef_carpaccio beef_tartare beet_salad beignets bibimbap bread_pudding breakfast_burrito bruschetta caesar_salad cannoli caprese_salad carrot_cake ceviche cheesecake cheese_plate chicken_curry chicken_quesadilla chicken_wings chocolate_cake chocolate_mousse churros clam_chowder club_sandwich crab_cakes creme_brulee croque_madame cup_cakes deviled_eggs donuts dumplings edamame eggs_benedict escargots falafel filet_mignon fish_and_chips foie_gras french_fries french_onion_soup french_toast fried_calamari fried_rice frozen_yogurt garlic_bread gnocchi greek_salad grilled_cheese_sandwich grilled_salmon guacamole gyoza hamburger hot_and_sour_soup hot_dog huevos_rancheros hummus ice_cream lasagna lobster_bisque lobster_roll_sandwich macaroni_and_cheese macarons miso_soup mussels nachos omelette onion_rings oysters pad_thai paella pancakes panna_cotta peking_duck pho pizza pork_chop poutine prime_rib pulled_pork_sandwich ramen ravioli red_velvet_cake risotto samosa sashimi scallops seaweed_salad shrimp_and_grits spaghetti_bolognese spaghetti_carbonara spring_rolls steak strawberry_shortcake sushi tacos takoyaki tiramisu tuna_tartare waffles""".split())
assert len(FOOD101)==101
for d in DISHES.values(): assert not d["food101"] or d["food101"] in FOOD101,d
