"""Restaurant types, areas and facilities. Edit this file to change the dataset."""
# name: (lat, lng, jitter_deg, x direction, y direction, group, features). Approximate centres.
AREAS={
"Colombo 01":(6.9340,79.8450,.0012,1,1,"COL",""),"Colombo 02":(6.9180,79.8630,.0015,1,1,"COL","lake"),
"Colombo 03":(6.9080,79.8530,.004,1,0,"COL","sea"),"Colombo 04":(6.8930,79.8570,.003,1,0,"COL","sea"),
"Colombo 05":(6.8870,79.8680,.005,0,0,"COL",""),"Colombo 06":(6.8750,79.8620,.004,1,0,"COL","sea"),
"Colombo 07":(6.9060,79.8660,.005,0,0,"COL",""),"Colombo 08":(6.9140,79.8780,.004,0,0,"COL",""),
"Nugegoda":(6.8720,79.8890,.005,0,0,"SUB",""),"Nawala":(6.8960,79.8890,.003,0,0,"SUB",""),
"Rajagiriya":(6.9090,79.8960,.003,0,0,"SUB",""),"Battaramulla":(6.9000,79.9200,.004,1,0,"SUB","lake"),
"Thalawathugoda":(6.8720,79.9380,.004,0,0,"SUB",""),"Dehiwala":(6.8510,79.8670,.003,1,0,"SUB",""),
"Mount Lavinia":(6.8330,79.8675,.002,1,0,"SUB","sea"),"Moratuwa":(6.7960,79.8980,.003,0,0,"SUB",""),
"Maharagama":(6.8480,79.9265,.004,0,0,"SUB",""),"Kiribathgoda":(6.9790,79.9280,.004,0,0,"SUB",""),
"Negombo":(7.2380,79.8430,.002,1,0,"COAST","sea"),"Hikkaduwa":(6.1400,80.1020,.002,1,0,"COAST","sea"),
"Galle Fort":(6.0270,80.2170,.0011,0,0,"COAST","sea"),"Unawatuna":(6.0135,80.2480,.0015,0,1,"COAST","sea"),
"Weligama":(5.9745,80.4290,.0015,0,1,"COAST","sea"),"Mirissa":(5.9490,80.4580,.0015,0,1,"COAST","sea"),
"Arugam Bay":(6.8430,81.8330,.0010,-1,0,"COAST","sea"),"Trincomalee":(8.6050,81.2170,.0015,-1,0,"COAST","sea"),
"Kandy":(7.2955,80.6340,.003,-1,1,"HILL","lake mountain"),"Ella":(6.8750,81.0460,.002,0,0,"HILL","mountain"),
"Nuwara Eliya":(6.9690,80.7690,.003,0,1,"HILL","mountain lake"),
"Jaffna":(9.6690,80.0140,.004,0,1,"NORTH",""),"Kurunegala":(7.4860,80.3640,.003,0,0,"TOWN",""),
"Anuradhapura":(8.3350,80.4110,.004,0,0,"TOWN",""),"Matara":(5.9510,80.5420,.002,0,1,"TOWN","")}
NEEDS={"sea_view":"sea","lake_view":"lake","mountain_view":"mountain"}
FAC={
"wifi":["free Wi-Fi","Wi-Fi that is good enough for a video call"],
"power_outlets":["plug points at most tables","plenty of sockets for laptops"],
"reading_corner":["a reading corner with a shelf of books to borrow","a quiet reading corner by the window"],
"board_games":["a shelf of board games to borrow","board games and a few packs of cards"],
"pool_table":["a pool table at the back","a pool table that fills up on weekends"],
"darts":["a dartboard","a darts corner"],
"live_music":["live music on weekend nights","an acoustic band on some evenings"],
"karaoke":["a karaoke night every week","a karaoke setup"],
"sports_screens":["big screens for cricket and rugby","TVs showing the match"],
"gaming_pcs":["a row of gaming PCs","high-spec gaming PCs rented by the hour"],
"consoles":["consoles hooked up to large TVs","PlayStation seats for two or four"],
"outdoor_seating":["outdoor tables","a few tables outside"],
"garden":["garden seating under the trees","tables in a leafy garden"],
"rooftop":["a rooftop deck","open-air seating on the roof"],
"sea_view":["a view of the sea","tables facing the ocean"],
"lake_view":["a view over the lake","window seats facing the lake"],
"mountain_view":["a view of the hills","a balcony facing the hills"],
"kids_play_area":["a small play area for kids","a children's play corner"],
"private_room":["a private room for groups","a separate room for family functions"],
"resident_cats":["resident cats that wander between the tables"],
"workshops":["weekend workshops","craft and sketching sessions"],
"tabletop_grill":["grills built into the tables"],
"open_kitchen":["an open kitchen","a kitchen you can watch from your seat"],
"counter_seating":["counter seats","a long counter for solo diners"],
"hammocks":["hammocks and floor cushions"],
"art_display":["work by local artists on the walls","a small gallery space"],
"parking":["its own parking","parking for a few cars"],
"air_conditioning":["air conditioning"],"takeaway":["quick takeaway"],"delivery":["delivery"],
"pet_friendly":["space for pets outside"],"wheelchair_access":["step-free entry"],
"late_night":["late opening hours"],"serves_alcohol":["a full bar"],"buffet":["a buffet spread"]}
NOTABLE=[k for k in FAC if k not in("air_conditioning","takeaway","delivery","late_night","serves_alcohol","buffet","wheelchair_access")]
SRC={
"gloss":"https://yamu.lk/blog/the-colombo-eatery-glossary-kades-hotels-and-sweet-shops",
"street":"https://www.lakpura.com/pages/street-food","short":"https://ceytravel.com/guides/short-eats-in-sri-lanka-what-to-order-where-and-what-it-costs",
"cost":"https://menueka.com/find-out-how-much-food-costs-in-sri-lanka-in-2026-compare-local-meals-restaurant-prices-street-food-cafes-seafood-hotel-dining-and-daily-food-budgets/",
"jaffna":"https://www.thesrilankaguides.com/food-guide/jaffna-food-guide/","jveg":"https://wanderlog.com/list/geoCategory/550274/best-family-restaurants-in-jaffna",
"cream":"https://traveltriangle.com/blog/restaurants-in-jaffna/","biry":"https://www.ubereats.com/lk/store/new-banana-leaf-family-restaurant-and-juice-bar/cb64EGTMRAKIZk75sfHWGg",
"work":"https://www.life.lk/article/food/Caf%C3%A9s-to-Work-Remotely-in-Colombo---With-Great-Coffee-/30/21611","cafes":"https://wanderlog.com/list/geoCategory/16879/the-32-best-coffee-shops-and-best-cafes-in-colombo",
"book":"https://www.facebook.com/p/The-Book-Cafe-61569158814039/","board":"https://www.tiktok.com/discover/cafe-meeples-colombo","cat":"https://neko-and-kopi.vercel.app/",
"garden":"https://www.rofi.lk/blog/a-digital-nomads-guide-to-the-coolest-cafe-workspaces-in-colombo/","game":"https://lk.near-place.com/hill-city-gamers-heaven-gaming-cafe-pc-ps4-191-3rd-floor-high-level-rd-nugegoda",
"frb":"https://cruste.lk/menu/","frr":"https://lamaisondecolombo.com/restaurant","ital":"https://www.ubereats.com/lk/store/roccos-colombo-07/ElHcjZ5lQtSddPv1tFwzSQ",
"jap":"https://wanderlog.com/list/geoCategory/54364/best-japanese-food-and-restaurants-in-colombo","ram":"https://www.ubereats.com/lk/store/shinjuku-havelock-city-mall-colombo-05/cLVaG01TXhS6kcWfU0sYsw",
"kor":"https://ceylonxo.lk/dining/colombo/restaurants/kangs-bbq","pub":"https://www.hidmc.com/blog-posts/nightlife-in-colombo-bars-clubs-and-entertainment",
"roof":"https://www.citymyway.com/lk/colombo/read/colombo-nightlife","night":"https://ceylonsilkroute.com/colombo-night-life-in-sri-lanka/","fam":"https://wanderlog.com/list/geoCategory/32945/best-family-restaurants-in-colombo",
"surf":"https://www.thesrilankaguides.com/city/arugam-bay/food-guide/","beach":"https://www.30sundays.club/blog/best-south-srilanka-beaches-for-a-tropical-holiday","hill":"https://byc.lk/fine-dining-sri-lanka-guide",
"galle":"https://www.staysrilanka.lk/blog/best-coffee-in-galle","buf":"https://www.cinnamonhotels.com/cinnamon-grand-colombo/dine-with-us/plates"}
T=[]
def t(id,label,w,areas,p,cuis,names,openers,atmos,suits,noise,fac,hours,req,opt,n,moods,src=None,**k):
    T.append(dict(id=id,label=label,weight=w,areas=areas,p=p,cuisine=cuis,names=names,openers=openers,atmos=atmos,suits=suits,noise=noise,
      fac=fac,hours=hours,req=req.split(),opt=opt.split(),n=n,moods=moods.split(),source=SRC.get(src,""),**k))
LOCAL="COL2 SUB4 TOWN3 HILL1 COAST1 NORTH1"; CITY="COL7 SUB2"; CAFE="COL6 SUB4 HILL1 COAST1 TOWN.4"
t("buth_kade","Rice and curry shop (buth kade)",16,LOCAL,(0,.22),["Sri Lankan"],"Nimal Podi Amma Sisira Kusum Ranjani Senaka Wasana Suneetha Gamini Mallika Bandara Dayawathi/Buth Kade|Bath Kade|Rice and Curry|Kema Kade",
 ["A small rice and curry shop with clay pots lined up on the counter","A plain lunch spot where you point at the curries you want","A family-run kade with a few shared tables and a ceiling fan"],
 ["Lunch is rushed and nobody lingers","It feels like eating at a relative's house","The owner knows most of the customers"],
 ["Good for a cheap, filling lunch on a workday","Best for a fast home-style meal","Suits anyone who wants real food without fuss"],["moderate","lively"],
 "takeaway:1 outdoor_seating:.15 parking:.15 delivery:.4","lunch","rc_veg rc_chicken rc_fish tea_plain","polos wattalappam curd lime soft_drink fish_bun cutlet lamprais tea_milk king_coconut vade",(8,11),"budget quick homely comfort","gloss")
t("local_hotel","Local 'hotel' (all-day eatery)",18,LOCAL,(.05,.35),["Sri Lankan"],"New Ruwan|New Sampath|Royal Lanka|Sri Mahesh|New Dilshan|Araliya Junction|Super Tharanga|Golden Sirisara|New Upul|City Nalaka/Hotel|Hotel and Bakery|Family Hotel|Restaurant",
 ["A busy all-day eatery with short eats in glass cases and a kottu griddle at the front","A no-frills local hotel with tiled walls and steel jugs of water on every table","A two-storey local place, noisy downstairs with a quieter family section above"],
 ["You can hear the kottu blades from the road","Orders are shouted to the kitchen and food arrives fast","It gets packed after work and calms down late"],
 ["Good for a quick dinner with friends","Handy for families who all want something different","Works at almost any hour of the day"],["lively","loud"],
 "takeaway:1 delivery:.7 air_conditioning:.3 parking:.3 late_night:.4 private_room:.1","early_late","rc_chicken kottu_chicken fr_chicken hopper_egg tea_milk","kottu_veg kottu_egg kottu_cheese paratha string_hoppers fish_roll patty egg_roll devilled_chicken fr_veg fr_seafood iced_milo faluda wattalappam lime noodles sausage_dev",(11,15),"casual quick family budget late-night","gloss")
t("night_kottu","Night kottu and street food stall",12,"COL4 SUB3 TOWN2 COAST2 HILL1 NORTH1",(.05,.4),["Sri Lankan","Street Food"],"Raa|Midnight|Tak Tak|Galle Road|Junction|Handiya|Night Shift|Blade and Roti|Hot Griddle/Kottu|Kottu Corner|Kottu House|Kottu Spot",
 ["A roadside kottu stall with plastic chairs and a griddle that never stops","An open-front night spot lit by tube lights, with the cook working in full view","A late kottu place where people eat in their cars or standing up"],
 ["It is loud, smoky and quick","The crowd changes from families to night owls after ten","There is always a queue and always a smell of curry leaves"],
 ["Good for late cravings after a movie or a match","Best with friends and an empty stomach","Suits a cheap late dinner"],["loud"],
 "outdoor_seating:1 open_kitchen:1 takeaway:1 late_night:1 parking:.3 delivery:.4","night","kottu_chicken kottu_egg kottu_cheese isso_vade","kottu_veg kottu_seafood fr_chicken paratha beef_curry vade iced_milo faluda soft_drink lime hopper_egg tea_plain",(8,11),"late-night lively street-food friends spicy","street")
t("bakery","Bakery and short eats shop",14,"COL3 SUB4 TOWN3 HILL1 COAST1 NORTH.5",(0,.5),["Bakery","Sri Lankan"],"Sunrise|Golden Crust|Paan Gedara|Daily Loaf|Warm Oven|Shanthi|Mihiri|Early Bun|Seven Loaves/Bakery|Bake House|Bakers|Bakery and Tea Room",
 ["A neighbourhood bakery with trays of fresh buns from early morning","A corner bakery with a glass counter full of short eats","A simple bakery and tea room with a few stools by the window"],
 ["It smells of warm bread and strong tea","People grab a bun and go, though a few stay to chat","Office workers and school kids keep it moving"],
 ["Good for breakfast on the go","Best for a cheap tea-time snack","Suits a five-minute stop"],["moderate"],
 "takeaway:1 delivery:.4 parking:.2 air_conditioning:.25","early","fish_bun seeni_bun egg_roll fish_roll tea_milk","patty cutlet samosa butter_cake cupcake tea_plain iced_milo choc_cake veg_roti soft_drink brownie",(9,12),"quick budget breakfast snack","short")
t("saivar_kade","Vegetarian Tamil restaurant (saivar kade)",11,"COL6x NORTH5 HILL1 COAST.5",(.0,.5),["South Indian","Vegetarian"],"Sri Murugan|Ganesha|Saraswathi Illam|Annapoorani|Shakthi|Vani|Kumaran|Lakshmi/Vilas|Bhavan|Vegetarian Restaurant|Saiva Unavagam",
 ["A pure vegetarian spot serving thosai and rice meals on banana leaf","A bright, busy saivar kade with steel plates and quick waiters","A simple South Indian vegetarian dining room near the kovil"],
 ["Chutney refills come round before you ask","Mornings are busiest, with families in after prayers","It is clean, fast and unfussy"],
 ["Good for a vegetarian breakfast or an easy family lunch","Best for anyone avoiding meat","Suits a light, cheap dinner"],["moderate","lively"],
 "takeaway:1 air_conditioning:.5 delivery:.5 parking:.2","early","masala_dosa ghee_dosa idli veg_thali vade","pongal paratha_dhal veg_biryani string_hoppers pittu tea_milk lassi samosa gulab lime mango_juice hopper_plain",(9,12),"vegetarian budget breakfast family light","jveg",veg=True)
t("biryani_house","Biryani and Muslim-style restaurant",12,"COL4 SUB4 TOWN1 HILL1 COAST.5",(.15,.6),["Biryani","Middle Eastern"],"Al Noor|Zam Zam Lane|Rahmath|Shifa|Al Barakah|Sahara Spice|Noori|Royal Handi/Biryani House|Biryani|Family Restaurant|Kitchen",
 ["A biryani house where the pots are opened at noon and often empty by three","A family restaurant with big tables made for sharing sawans","A brightly lit spot with a shawarma grill turning at the door"],
 ["Weekends bring large family groups","Portions are big and service is brisk","The air is full of cardamom and fried onion"],
 ["Good for feeding a crowd","Best for a filling lunch","Suits a family dinner on a weekend"],["lively"],
 "takeaway:1 delivery:.8 private_room:.4 air_conditioning:.7 parking:.4 late_night:.3","all_day","chicken_biryani mutton_biryani shawarma faluda","veg_biryani sawan beef_curry paratha kottu_chicken butter_chicken naan tandoori wattalappam lime soft_drink mango_juice",(9,12),"family filling sharing spicy","biry",no_pork=True)
t("cream_house","Ice cream parlour and cream house",9,"NORTH4 SUB3 COL2 TOWN2 HILL1",(.1,.5),["Desserts","Ice Cream"],"Snow Bowl|Polar Lane|Mango Moon|Silver Scoop|Cool Corner|Pink Cone|Kulfi Lane/Cream House|Ice Cream Parlour|Ice Cream|Cool Spot",
 ["A colourful ice cream parlour with tall sundaes and shiny booths","An old-style cream house with faluda, ice cream and a few short eats","A family dessert stop with a long menu of sundaes"],
 ["Kids point at pictures on the wall and adults end up ordering too","It is cheerful, bright and a little noisy","Evenings are full of families out for a treat"],
 ["Good for kids after dinner","Best on a hot afternoon","Suits a cheap sweet treat with friends"],["lively"],
 "takeaway:.9 air_conditioning:.7 parking:.3 kids_play_area:.15","afternoon","vanilla_ice sundae choc_sundae faluda milkshake","patty fish_roll cutlet mango_juice brownie iced_milo lassi waffles soft_drink",(8,11),"sweet family fun cooling","cream")
t("tea_lounge","Ceylon tea lounge",8,"COL5 HILL4 COAST1",(.55,.9),["Tea","Cafe"],"Silver Tip|Leaf and Kettle|Highgrown|Second Flush|Orange Pekoe Room|Tea Verandah/Tea Lounge|Tea Room|Tea House",
 ["A calm tea lounge with a long list of single estate teas","A polished tea room with dark wood, soft lamps and china cups","An airy tea house where the staff explain each leaf before you choose"],
 ["Conversations stay low and nobody hurries you","It feels slow in a good way","Afternoons drift by here"],
 ["Good for a quiet catch-up with parents","Best for a slow afternoon","Suits a small meeting or time alone"],["quiet"],
 "air_conditioning:.8 wifi:.8 mountain_view:.6 parking:.5 reading_corner:.2 garden:.25 private_room:.2","cafe","tea_pot high_tea scones iced_tea","choc_cake butter_cake cheesecake club quiche croissant carrot_cake cinnamon_roll grilled_cheese",(8,11),"calm quiet elegant conversation relaxing","cafes")
t("specialty_coffee","Specialty coffee shop",16,CAFE,(.45,.85),["Cafe","Coffee"],"Third Pour|Slow Drip|Grounded|Bean Ledger|Crema Lane|Paper Filter|Copper Kettle|Origin Post|Little Portafilter|Roast Diary/Coffee|Coffee Bar|Roasters|Coffee Room",
 ["A small coffee bar that takes its beans seriously","A minimal, pale-wood coffee shop with a brew bar in the middle","A narrow coffee room where the roaster sits behind glass"],
 ["The music is low and the baristas like to talk coffee","It is quiet early and hums by ten","Most people come alone or in pairs"],
 ["Good for a proper flat white before work","Best for solo coffee and a short read","Suits a quick, focused hour"],["quiet","moderate"],
 "wifi:.85 counter_seating:.7 power_outlets:.5 air_conditioning:.8 outdoor_seating:.4 takeaway:.9","coffee","flat_white cappuccino latte v60 cold_brew","americano iced_latte croissant cinnamon_roll carrot_cake grilled_cheese matcha brownie sourdough almond_croissant",(9,12),"coffee calm focused minimal solo","galle")
t("work_cafe","Work and study cafe",15,"COL6 SUB5 HILL.7",(.35,.75),["Cafe"],"Desk and Cup|Quiet Hours|The Study Mug|Deadline|Page and Plug|Corner Desk|Night Notes|Draft One/Cafe|Coffee House|Study Cafe",
 ["A roomy cafe set up for laptops, with wide tables and good light","An upstairs cafe where most tables have an open laptop","A calm cafe that students treat as a second library"],
 ["Phone calls happen outside, so the room stays quiet","Staff do not mind if one coffee lasts three hours","It is comfortable without being sleepy"],
 ["Good for a full day of work or exam revision","Best for solo study and small group projects","Suits remote workers between meetings"],["quiet"],
 "wifi:1 power_outlets:1 air_conditioning:.95 reading_corner:.35 parking:.4 private_room:.3 late_night:.3 takeaway:.6","long_cafe","cappuccino latte americano club","iced_latte grilled_cheese caesar choc_cake brownie pancakes iced_tea fries hot_choc aglio burger_chicken milkshake",(10,13),"quiet study work focused solo","work")
t("book_cafe","Book cafe",8,"COL6 SUB4 HILL2 COAST1",(.35,.7),["Cafe"],"Dog-Eared|Second Chapter|Margin Notes|The Bookmark|Folded Page|Rainy Shelf|Spine and Saucer|Last Page/Book Cafe|Books and Coffee|Reading Room",
 ["A cosy book cafe with shelves up to the ceiling and mismatched armchairs","A house turned book cafe, with a different reading nook in every room","A soft-lit cafe where second-hand books cover one whole wall"],
 ["You mostly hear pages turning and the coffee machine","It feels like borrowing someone's living room","Rainy afternoons are the best time to come"],
 ["Good for reading alone for hours","Best for a quiet date or a slow solo afternoon","Suits introverts and book clubs"],["quiet"],
 "reading_corner:1 wifi:.8 air_conditioning:.6 workshops:.4 garden:.25 board_games:.2 power_outlets:.4","cafe","cappuccino hot_choc choc_cake scones","latte tea_pot carrot_cake grilled_cheese quiche cinnamon_roll iced_tea brownie matcha cheesecake americano",(9,12),"cosy quiet reading solo rainy-day","book")
t("board_game_cafe","Board game cafe",7,"COL5 SUB5 HILL.5",(.35,.7),["Cafe"],"Roll Again|Meeple Street|Double Six|Your Turn|House Rules|Lucky Dice|Checkmate Corner/Board Game Cafe|Games Cafe|Cafe",
 ["A board game cafe with a wall of games and staff who teach the rules","A bright cafe where every table has room for a big board","A playful spot with card games, strategy games and long tables"],
 ["Expect laughter, dice and the odd argument over rules","Strangers often end up in the same game","It gets rowdy on Friday nights but stays friendly"],
 ["Good for a group of friends with a free evening","Best for a relaxed first date","Suits birthdays and rainy weekends"],["lively"],
 "board_games:1 wifi:.8 air_conditioning:.9 parking:.3 late_night:.4 private_room:.3 workshops:.2","long_cafe","loaded_fries burger_chicken milkshake iced_latte","wings nachos hot_dog cappuccino brownie grilled_cheese mocktail onion_rings margherita waffles bubble_tea",(10,13),"playful friends group fun casual","board")
t("cat_cafe","Cat cafe",4,"COL5 SUB6",(.4,.7),["Cafe","Japanese"],"Whisker Lane|Paws and Pour|Nine Naps|Tabby Corner|Purr and Press/Cat Cafe|Catfe",
 ["A colourful cat cafe tucked down a residential lane","A home-like cafe shared with a group of rescued cats"],
 ["Cats nap on chairs and people whisper so they do not wake them","It is gentle, silly and calming all at once"],
 ["Good for de-stressing after a hard week","Best for animal lovers and quiet dates"],["quiet","moderate"],
 "resident_cats:1 wifi:.9 board_games:.7 reading_corner:.6 workshops:.6 air_conditioning:.7","cafe","matcha ramen_miso gyoza cappuccino","katsu mochi hot_choc cheesecake bubble_tea teriyaki iced_latte tea_milk brownie",(8,11),"cute calming cosy cats playful","cat",no_alc=True)
t("garden_cafe","Garden cafe",13,"COL5 SUB3 COAST2 HILL2",(.45,.85),["Cafe","International"],"Fern and Fig|Araliya Garden|The Green Verandah|Moss House|Under the Mango|Lotus Lane|Old Well|Frangipani/Garden Cafe|Cafe|Garden Kitchen",
 [("A shaded garden cafe hidden behind an old house","garden outdoor_seating"),("A leafy courtyard cafe with wooden tables under big trees","garden outdoor_seating"),("An open verandah cafe surrounded by ferns and flowering pots","garden outdoor_seating")],
 ["You forget the main road is a minute away","Birds are louder than the traffic","It is breezy, green and unhurried"],
 ["Good for a long brunch with friends","Best in the morning before it gets hot","Suits a relaxed date or a family tea"],["quiet","moderate"],
 "wifi:.7 pet_friendly:.4 parking:.5 art_display:.3 live_music:.15 kids_play_area:.15 reading_corner:.15","cafe","cappuccino club smoothie sourdough","caesar iced_tea lime carrot_cake quiche rc_veg buddha_bowl aglio pancakes king_coconut cheesecake fish_chips granola",(10,14),"relaxed green peaceful brunch nature","garden")
t("art_cafe","Gallery or heritage courtyard cafe",8,"COL6 COAST5x",(.6,.95),["Cafe","International"],"Courtyard 22|The Print Room|Lime Wash|Archway|Gallery Steps|The Old Shutter/Cafe|Gallery Cafe|Courtyard",
 ["A gallery cafe in a restored old building with high ceilings and arched doors","A courtyard cafe with whitewashed walls and changing exhibitions","A colonial-era house turned cafe, with prints on every wall"],
 ["The light is lovely late in the afternoon","It is stylish without being stiff","People speak softly and take a lot of photos"],
 ["Good for a romantic lunch","Best for visitors and anyone who likes design","Suits a special coffee date"],["quiet","moderate"],
 "art_display:1 outdoor_seating:.8 wifi:.6 workshops:.3 garden:.4 serves_alcohol:.3 live_music:.2","cafe_dinner","cappuccino iced_tea cheesecake aglio","caesar prawn_curry quiche lime black_pork tiramisu panna_cotta mocktail tuna_steak club gelato",(10,13),"romantic artistic stylish heritage photogenic","galle")
t("dessert_cafe","Cake and dessert cafe",12,CAFE,(.35,.8),["Desserts","Cafe"],"Sugar Drawer|Velvet Crumb|Second Slice|Butter and Bloom|Sweet Tuesday|Whisk and Honey|The Cake Tin/Cakery|Dessert Cafe|Cakes and Coffee",
 ["A pastel dessert cafe with a long glass cake counter","A small cake shop with a few pretty tables and fresh flowers","A dessert cafe where most people come for cake and stay for coffee"],
 ["It is sweet, neat and made for photos","Afternoons are full of birthday plans and gossip","The display makes choosing hard"],
 ["Good for birthdays and catch-ups","Best for a sugar craving","Suits a casual date"],["moderate"],
 "wifi:.6 air_conditioning:.95 takeaway:.9 delivery:.6 parking:.3","cafe","choc_cake cheesecake red_velvet cappuccino brownie","carrot_cake cupcake waffles milkshake macarons tiramisu hot_choc iced_latte crepe pancakes grilled_cheese latte",(10,13),"sweet celebration photogenic friends","cafes")
t("brunch_cafe","Healthy brunch cafe",10,"COL6 SUB2 COAST3 HILL1",(.5,.9),["Healthy","Cafe"],"Good Greens|Bowl Theory|Morning Person|Seed and Stem|Sunny Side Lane|Oat and Olive/Kitchen|Brunch Cafe|Cafe",
 ["A light, airy brunch cafe with plenty of plants","A health-minded cafe with bowls, juices and good toast","A sunny all-day breakfast spot"],
 ["It feels fresh and awake","Post-gym crowds arrive early, late risers fill it by eleven","Service is friendly and the music stays gentle"],
 ["Good for a weekend brunch","Best for vegetarians and vegans","Suits a healthy start or a light lunch"],["moderate"],
 "wifi:.8 outdoor_seating:.6 air_conditioning:.6 pet_friendly:.3 power_outlets:.3 parking:.3","coffee","sourdough smoothie_bowl shakshuka flat_white detox","buddha_bowl granola eggs_ben pancakes falafel smoothie matcha iced_latte french_toast cold_brew carrot_cake",(10,13),"healthy fresh brunch vegetarian bright","fam")
t("french_bakery","French bakery cafe",7,"COL8 SUB2 COAST1",(.4,.95),["French","Bakery"],"Petit Matin|Maison Levain|Rue Verte|La Mie Lane|Beurre and Co|Le Fournil Bleu/Boulangerie|Bakery Cafe|Patisserie",
 ["A French-style bakery with croissants stacked by the window","A small patisserie with marble tables and a long bread shelf"],
 ["Everything smells of butter until noon","It is polished but relaxed"],
 ["Good for breakfast with a good coffee","Best early, before the croissants sell out"],["moderate"],
 "takeaway:1 wifi:.5 air_conditioning:.9 outdoor_seating:.4 delivery:.4","coffee","croissant pain_choc almond_croissant baguette_sand cappuccino","crepe macarons quiche cinnamon_roll latte americano hot_choc cheesecake grilled_cheese",(9,12),"breakfast elegant coffee treat","frb")
t("french_restaurant","French restaurant",4,"COL1",(.5,1),["French"],"Chez Mireille|Le Petit Canal|Maison Lune|La Table Bleue|Bistro Marceau/|Restaurant",
 ["An intimate French dining room with white tablecloths and low light","A classic French bistro with regional dishes and a short wine list"],
 ["Dinner runs slowly, one course at a time","It is quiet enough to talk across the table"],
 ["Good for anniversaries","Best for a romantic dinner or a serious food lover"],["quiet"],
 "air_conditioning:1 serves_alcohol:1 private_room:.4 parking:.4","dinner_lunch","onion_soup steak_frites duck_confit brulee wine","coq bouillabaisse tarte crepe salmon_main quiche",(9,11),"romantic elegant special-occasion fine-dining","frr")
t("italian","Italian restaurant and pizzeria",13,"COL6 SUB2 COAST3 HILL1",(.1,.9),["Italian"],"Nonna Bianca|Forno Lane|Basilico Verde|Piccola Strada|Tavola Rossa|Pane e Luna|Via Mango/Trattoria|Pizzeria|Ristorante|Pizza and Pasta",
 ["A warm trattoria with checked cloths and a pizza oven in view","A relaxed Italian place in an old bungalow","A small pizzeria with brick walls and candles in bottles"],
 ["It smells of garlic and baking dough","Tables fill with couples early and groups later","The mood is easy and a little loud on weekends"],
 ["Good for a casual date","Best for sharing pizzas with friends","Suits a family dinner"],["moderate","lively"],
 "air_conditioning:.8 outdoor_seating:.5 open_kitchen:.6 serves_alcohol:.5 takeaway:.7 delivery:.6 parking:.4 kids_play_area:.1","dinner_lunch","margherita chicken_pizza bolognese tiramisu garlic_bread","pepperoni quattro carbonara aglio lasagne gnocchi risotto bruschetta panna_cotta caesar mocktail wine",(10,14),"date casual sharing warm","ital")
t("japanese","Japanese restaurant",10,"COL9 SUB2",(.15,1),["Japanese"],"Hoshi No Niwa|Aoi Lane|Kaze|Tsuki Table|Sakana Row|Umi and Stone|Midori Room/Japanese Restaurant|Sushi|Sushi and Grill",
 ["A calm Japanese dining room with dark wood and low lighting","A sushi counter where you can watch the chef work","A neat Japanese restaurant with private booths"],
 ["Service is precise and quiet","It feels far from the traffic outside","Couples take the counter and groups book the rooms"],
 ["Good for a smart date night","Best for sushi lovers","Suits a business dinner"],["quiet"],
 "counter_seating:.8 private_room:.6 air_conditioning:1 serves_alcohol:.6 parking:.5 rooftop:.1","dinner_lunch","salmon_nigiri maki sashimi miso_soup teriyaki","veg_maki tempura gyoza edamame katsu ramen_miso mochi sake matcha",(10,13),"calm date refined fresh","jap")
t("ramen_bar","Casual ramen and donburi bar",6,"COL7 SUB4",(.1,.6),["Japanese","Noodles"],"Noodle Alley|Red Lantern|Slurp Street|Big Ladle|Broth Theory/Ramen Bar|Ramen|Ramen and Rice",
 ["A tight ramen bar with red lanterns and steamed-up windows","A casual noodle shop with counter seats and a short menu"],
 ["You eat quickly and leave happy","The broth pots bubble all day behind the counter"],
 ["Good for a solo dinner","Best on a rainy evening"],["moderate"],
 "counter_seating:.95 open_kitchen:.8 air_conditioning:.8 takeaway:.6 delivery:.6","all_day","ramen_miso ramen_beef gyoza teriyaki","katsu edamame tempura miso_soup mochi matcha veg_maki iced_tea",(8,10),"comfort solo rainy-day casual","ram")
t("korean_bbq","Korean restaurant and BBQ",7,"COL9 SUB2",(.2,.9),["Korean"],"Seoul Ember|Han River|Gochu House|Namsan Lane|Kimchi Post|Hanok Table/Korean BBQ|Korean Kitchen|Korean Restaurant",
 ["A lively Korean barbecue place where you grill at the table","A homely Korean restaurant with free side dishes and stone bowls"],
 ["Smoke, chatter and K-pop fill the room","Everyone reaches across everyone else"],
 ["Good for a hungry group","Best for a fun dinner with friends"],["lively"],
 "tabletop_grill:.8 private_room:.4 air_conditioning:.95 serves_alcohol:.5 parking:.4","dinner_lunch","bibimbap kimchi_stew kfc samgyeopsal","bulgogi tteokbokki gimbap dumplings soju iced_tea mochi",(8,10),"interactive group lively sharing","kor")
t("chinese","Chinese family restaurant",13,"COL4 SUB4 HILL1 TOWN2 COAST1",(.2,.75),["Chinese"],"Jade Garden Lane|Golden Carp|Lucky Bamboo|Red Lotus|Ming River|Silver Dragon Steps|Eastern Pearl/Chinese Restaurant|Restaurant|Chinese Kitchen",
 ["A big Chinese restaurant with round tables and lazy Susans","A dependable Chinese place with a long menu and quick service"],
 ["Weekend dinners are full of three-generation families","It is bright, busy and a little old-fashioned"],
 ["Good for large family meals","Best for sharing six dishes between eight people"],["lively"],
 "private_room:.7 air_conditioning:.95 parking:.6 takeaway:.9 delivery:.6 serves_alcohol:.4 kids_play_area:.1","dinner_lunch","fr_chicken noodles devilled_cuttle hot_sour sweet_sour kankun","spring_rolls dumplings chilli_crab fr_seafood fr_veg peking devilled_chicken nasi vanilla_ice soft_drink",(11,14),"family sharing filling dependable","cost")
t("thai","Thai restaurant",6,"COL8 SUB2 COAST1",(.2,.9),["Thai"],"Lemongrass Lane|Siam Lotus|Chilli Orchid|Tuk Tuk Thai|Basil Boat/Thai Kitchen|Thai Restaurant|Thai",
 ["A fragrant Thai restaurant with carved wood and orchids","A small Thai kitchen with bright stools and big flavours"],
 ["Dishes arrive hot, sour and all at once","The mood is relaxed and friendly"],
 ["Good for a spicy dinner for two","Best for people who like sharing plates"],["moderate"],
 "air_conditioning:.9 outdoor_seating:.3 takeaway:.7 delivery:.6 serves_alcohol:.4","dinner_lunch","pad_thai green_curry tom_yum som_tam","mango_sticky spring_rolls fr_seafood kankun mocktail iced_tea devilled_cuttle",(8,11),"spicy sharing date fragrant","cost")
t("north_indian","North Indian restaurant",9,"COL6 SUB3 COAST1 HILL1",(.2,.9),["Indian"],"Saffron Courtyard|Tandoor Lane|Amritsar Post|Copper Handi|Mirch and Methi/Indian Restaurant|Indian Kitchen|Tandoor",
 ["A North Indian restaurant with copper bowls and a glowing tandoor","A comfortable Indian dining room with rich curries and fresh naan"],
 ["Everything is meant to be shared and mopped up with bread","It is warm, generous and unhurried"],
 ["Good for a family celebration","Best for comfort food on a cool evening"],["moderate"],
 "air_conditioning:.95 private_room:.5 parking:.5 takeaway:.7 delivery:.6 serves_alcohol:.25","dinner_lunch","butter_chicken paneer tandoori naan","dal_makhani chicken_biryani veg_biryani samosa gulab lassi mutton_biryani",(9,11),"comfort family rich sharing","biry",no_pork=True)
t("jaffna_kitchen","Jaffna Tamil restaurant",8,"NORTH6 COL4",(.15,.75),["Jaffna Tamil","Sri Lankan"],"Palmyrah Yard|Nallur Lane|Yarl Kitchen|Point Pedro Road|Odiyal|Northern Pot/Restaurant|Kitchen|Mess",
 ["A Jaffna kitchen known for dark, peppery crab curry","A plain dining room serving northern dishes the slow way"],
 ["Fingers get messy and nobody minds","The heat builds slowly and stays with you"],
 ["Good for people who like real spice","Best for a crab dinner planned a day ahead"],["moderate"],
 "air_conditioning:.5 takeaway:.8 parking:.4 private_room:.2","dinner_lunch","crab_curry mutton_poriyal pittu prawn_curry","kool string_hoppers rc_fish kottu_seafood masala_dosa vade wattalappam lime tea_milk paratha",(9,12),"spicy authentic regional family","jaffna")
t("seafood","Seafood restaurant",9,"COL4 COAST6 SUB1",(.4,1),["Seafood"],"Net and Anchor|The Crab Pot|Fisher's Tide|Blue Trevally|Salt Jetty|Lagoon Catch/Seafood|Seafood Restaurant|Seafood Grill",
 ["A seafood restaurant where you choose your fish from the ice","A smart seafood place built around crab and prawns"],
 ["Bibs, shells and big laughs at every table","It feels like a treat without a dress code"],
 ["Good for celebrating with family","Best for crab lovers"],["moderate","lively"],
 "sea_view:.5 air_conditioning:.6 outdoor_seating:.5 parking:.5 serves_alcohol:.6 private_room:.3","dinner_lunch","chilli_crab prawns_garlic seer calamari","seafood_platter lobster devilled_cuttle fr_seafood prawn_curry kankun lime crab_curry wine beer",(9,12),"celebration seafood sharing treat","cost")
t("burger_joint","Burger and fast casual",12,"COL5 SUB6 TOWN1 COAST1 HILL.5",(.1,.7),["Burgers","Fast Food"],"Smash Lane|Bun Theory|Patty Post|Double Stack|Big Bite Yard|Grill Garage/Burgers|Burger Co|Burger Bar",
 ["A bright burger bar with street art and loud music","A small burger shop with stools, paper trays and a hot grill"],
 ["It is messy, quick and fun","Students take over after classes"],
 ["Good for a cheap night out with friends","Best when you are very hungry"],["lively","loud"],
 "takeaway:1 delivery:.9 air_conditioning:.6 open_kitchen:.5 outdoor_seating:.3 consoles:.05 late_night:.4","all_day","burger_chicken burger_beef fries loaded_fries wings","burger_veg hot_dog onion_rings milkshake soft_drink shawarma brownie nachos iced_milo",(9,12),"casual fun quick friends","fam")
t("family_restaurant","Family restaurant with mixed menu",14,"SUB6 COL3 TOWN3 HILL1 COAST1",(.25,.7),["Sri Lankan","Western","Chinese"],"Mango Tree Yard|Happy Table|Lake Road|Sunday Lunch|The Big Verandah|Palm Court Lane|Weekend/Family Restaurant|Restaurant|Kitchen and Grill",
 [("A spacious family restaurant with a children's play corner","kids_play_area"),"A large mixed-menu restaurant where everyone finds something","A relaxed suburban restaurant with big tables and high chairs"],
 ["Kids run about and no one glares","It is busy on Sundays and easy on weekdays","Service is patient with indecisive families"],
 ["Good for parents with young children","Best for birthdays and Sunday lunch","Suits mixed groups who cannot agree on food"],["lively"],
 "kids_play_area:.7 parking:.9 air_conditioning:.85 private_room:.6 takeaway:.8 garden:.25 delivery:.5","all_day","fr_chicken kottu_chicken grilled_chicken burger_chicken fries","devilled_chicken noodles chicken_pizza club nasi mixed_grill vanilla_ice rc_chicken fish_chips lime choc_sundae hot_dog milkshake",(12,15),"family kids roomy easy","fam")
t("sports_pub","Pub and sports bar",9,"COL8 SUB2 COAST2 HILL.7",(.25,.75),["Pub","International"],"The Third Umpire|Silly Point|The Rusty Oar|Scrum and Barrel|Full Toss|The Corner Pocket/Pub|Sports Bar|Bar and Grill|Tavern",
 [("A friendly pub with a pool table, dark booths and match nights","pool_table sports_screens"),("A sports bar with screens on every wall and cold beer","sports_screens"),("An old-school pub with a long bar, darts and pool","pool_table darts")],
 ["The room roars when a wicket falls","Regulars hold the bar and groups fill the booths","It is noisy, warm and easy to join in"],
 ["Good for watching the cricket or rugby with friends","Best for after-work drinks","Suits a game of pool and a few snacks"],["loud","lively"],
 "serves_alcohol:1 pool_table:.75 sports_screens:.9 darts:.6 live_music:.5 air_conditioning:.8 karaoke:.2 late_night:.9","bar","beer wings bites fish_chips","arrack_sour devilled_cuttle sausage_dev burger_beef nachos fries mojito mixed_grill onion_rings mocktail devilled_chicken",(10,13),"lively sports friends drinks games","pub",adult=True)
t("rooftop_bar","Rooftop bar and restaurant",7,"COL8 COAST1 HILL1",(.55,1),["Bar","International"],"Skyline 19|Above Board|Nightjar|High Tide|Lantern Deck|Twelfth Floor/Rooftop|Rooftop Bar|Sky Bar",
 [("A rooftop bar with city lights on all sides","rooftop outdoor_seating"),("An open-air rooftop with sofas, low tables and a DJ booth","rooftop outdoor_seating")],
 ["Sunset is calm, then the volume climbs","People dress up a little here"],
 ["Good for sunset drinks","Best for couples and birthday groups"],["moderate","lively"],
 "serves_alcohol:1 live_music:.6 sea_view:.4 lake_view:.4 late_night:.9 parking:.5","bar","mojito arrack_sour wine calamari","beer nachos wings tenderloin tuna_steak loaded_fries bruschetta mocktail margherita prawns_garlic tiramisu",(9,12),"sunset stylish drinks date view","roof",adult=True)
t("music_lounge","Live music and karaoke lounge",6,"COL9 SUB2 COAST1",(.35,.85),["Bar","International"],"Blue Note Lane|Encore|Open Mic|The Velvet Amp|Second Verse|Baila Room/Lounge|Live|Music Bar",
 [("A dim lounge with a small stage and velvet seats","live_music"),("A live music bar where bands play old hits and requests","live_music"),("A karaoke lounge with a brave crowd and a good sound system","karaoke")],
 ["You come for one song and stay for ten","Conversation is hard once the band starts"],
 ["Good for a big night out","Best for music lovers"],["loud"],
 "serves_alcohol:1 live_music:.85 karaoke:.5 pool_table:.15 air_conditioning:.95 late_night:1 private_room:.3","bar","beer arrack_sour bites wings","mojito devilled_cuttle sausage_dev loaded_fries nachos mocktail fr_chicken wine burger_chicken",(9,11),"music lively night-out party","night",adult=True)
t("gaming_cafe","Gaming cafe",6,"SUB7 COL4 TOWN1 HILL1",(.1,.5),["Cafe","Snacks"],"Respawn|Lag Free|Player Two|Save Point|Final Boss|Ping Zero/Gaming Cafe|Game Lounge|Esports Cafe",
 ["A dark, neon-lit gaming cafe with comfortable chairs","A gaming lounge above the shops with PCs, consoles and snacks"],
 ["Headsets are on and the shouting is all in-game","Teams book rows for weekend tournaments"],
 ["Good for a long session with friends","Best for esports fans and students"],["loud","lively"],
 "gaming_pcs:.9 consoles:.8 wifi:1 air_conditioning:1 late_night:.7 pool_table:.12 power_outlets:.8","long_cafe","fries hot_dog iced_milo soft_drink burger_chicken","loaded_fries wings grilled_cheese milkshake noodles iced_latte patty onion_rings",(8,10),"gaming friends late-night energetic","game",no_alc=True)
t("surf_cafe","Surf and beach cafe",11,"COAST1",(.2,.75),["Cafe","International"],"Salt Hair|Left Break|Goofy Foot|Sandy Swell|Driftwood Lane|Coco Point|Lazy Reef/Surf Cafe|Beach Cafe|Cafe",
 ["A laid-back surf cafe with boards against the wall","A barefoot beach cafe with sand floors and bright cushions","A breezy cafe with bamboo lamps, steps from the water"],
 ["Wet hair and bare feet are normal","Time moves slowly between tides","Travellers swap swell reports over breakfast"],
 ["Good for breakfast after a surf","Best for a lazy day near the beach","Suits solo travellers and groups"],["moderate"],
 "outdoor_seating:1 wifi:.85 hammocks:.5 sea_view:.6 pet_friendly:.4 live_music:.25 serves_alcohol:.25","coffee_late","smoothie_bowl pancakes flat_white king_coconut tacos","sourdough shakshuka buddha_bowl burger_veg falafel iced_latte tuna_steak burger_beef smoothie granola margherita lime cold_brew",(10,14),"laid-back beach healthy travellers","surf")
t("beach_grill","Beachfront seafood grill",9,"COAST1",(.2,.85),["Seafood","Sri Lankan"],"Moonrise|Last Wave|Palm Shadow|Fishing Boat|Turtle Bay Lane|Sandbar/Beach Restaurant|Beach Grill|Seafood and Bar",
 [("Tables on the sand with the day's catch laid out on ice","sea_view outdoor_seating"),("A beachfront grill lit by lanterns after sunset","sea_view outdoor_seating")],
 ["You hear waves over the music","Dinner is slow because everything is grilled fresh"],
 ["Good for a romantic dinner by the water","Best at sunset with a group"],["moderate","lively"],
 "serves_alcohol:.75 live_music:.4 parking:.3 wifi:.4 late_night:.4","dinner_lunch","tuna_steak prawns_garlic calamari lime","seer seafood_platter lobster devilled_cuttle fr_seafood beer arrack_sour rc_fish prawn_curry king_coconut kottu_seafood pancakes",(10,13),"sunset romantic beach seafood","beach")
t("hill_cafe","Hill country view cafe",9,"HILL1",(.25,.75),["Cafe","International"],"Cloud Gap|Misty Bend|Ninth Tunnel|Tea Slope|Echo Ridge|Cold Morning/View Cafe|Cafe|Hill Cafe",
 [("A wooden cafe with a long balcony looking at the hills","mountain_view outdoor_seating"),("A cosy hillside cafe with blankets, hot chocolate and big windows","mountain_view")],
 ["Mist rolls past the windows in the morning","Hikers arrive tired and stay longer than planned"],
 ["Good for resting after a hike","Best with a hot drink on a cold day"],["quiet","moderate"],
 "wifi:.8 reading_corner:.3 board_games:.3 garden:.3 live_music:.15 parking:.3","coffee_late","hot_choc tea_pot pancakes rc_veg","cappuccino club burger_chicken margherita kottu_veg granola choc_cake grilled_cheese lime french_toast polos",(10,13),"scenic cosy cool-weather travellers","hill")
t("modern_sl","Modern Sri Lankan restaurant",7,"COL7 COAST3 HILL1",(.55,1),["Sri Lankan","Contemporary"],"Kurundu|Goraka and Smoke|Heen Bovitiya|Miris|Lunu and Lime|Amma's Atlas/Table|Kitchen|Dining Room",
 ["A modern Sri Lankan kitchen that plays with village recipes","A stylish dining room with clay tones, local craft and small plates"],
 ["Old flavours turn up in new shapes","Staff tell you the story behind each dish"],
 ["Good for showing visitors Sri Lankan food","Best for a special but relaxed dinner"],["moderate"],
 "air_conditioning:.7 open_kitchen:.6 serves_alcohol:.7 private_room:.3 outdoor_seating:.4 art_display:.3","dinner_lunch","hopper_flight jackfruit_taco black_pork coconut_mousse","kochchi_prawn crab_curry polos lamprais arrack_sour mocktail curd prawn_curry wine",(9,11),"local contemporary special-occasion storytelling","hill")
t("fine_dining","Heritage fine dining",5,"COL7 COAST2 HILL2",(.65,1),["Fine Dining","International"],"The Brass Lamp|Whitewash House|The Cinnamon Room|Number Eleven|Lantern House/|Restaurant",
 ["A fine dining room in a heritage house with candlelit tables","A formal restaurant with a changing menu and quiet, careful service"],
 ["Each course is explained and nothing is rushed","It is hushed, polished and a little grand"],
 ["Good for proposals and anniversaries","Best when you want to dress up"],["quiet"],
 "air_conditioning:.95 serves_alcohol:1 private_room:.7 parking:.8 garden:.3","dinner","tasting tenderloin salmon_main wine","lobster duck_confit risotto brulee onion_soup coconut_mousse panna_cotta",(8,10),"romantic formal special-occasion quiet","hill")
t("hotel_buffet","Hotel buffet restaurant",6,"COL7 HILL2 COAST3 SUB1",(.45,1),["Buffet","International"],"The Long Table|Spice Terrace|Harbour Room|Seven Stations|Palm Hall/Buffet|Buffet Restaurant|All Day Dining",
 ["A hotel buffet with live hopper and grill stations","A large all-day dining room with a long dessert counter"],
 ["People go back for thirds and nobody counts","It is polished, busy and good for people watching"],
 ["Good for office parties and big family meals","Best when everyone wants something different"],["lively"],
 "buffet:1 air_conditioning:1 parking:1 private_room:.7 live_music:.4 wheelchair_access:.8 serves_alcohol:.7 lake_view:.3 sea_view:.3","all_day","buffet_lunch buffet_dinner mocktail","high_tea club fr_seafood caesar hopper_flight wine lime cheesecake margherita",(7,9),"variety celebration family generous","buf")
