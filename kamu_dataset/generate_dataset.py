#!/usr/bin/env python3
"""Kamu demo dataset generator. Standard library only.
  python generate_dataset.py --restaurants 500 --seed 42 --out output
Same seed = same data. Every restaurant, review and reviewer is FICTIONAL."""
import argparse,csv,json,math,random,re,statistics,uuid
from collections import Counter
from pathlib import Path
from dishes import DISHES
from types_data import AREAS,FAC,NEEDS,NOTABLE,T
NS=uuid.UUID("6b9d1f0e-5a7c-4c1e-9a55-0c4b7a4d2e10")
DAYS=["mon","tue","wed","thu","fri","sat","sun"]
PREFER={"saivar_kade":{"Colombo 06":6},"art_cafe":{"Galle Fort":7,"Colombo 07":3},"sports_pub":{"Colombo 02":2,"Colombo 03":2},"rooftop_bar":{"Colombo 01":2,"Colombo 02":2,"Colombo 03":2},"hill_cafe":{"Ella":3}}
AVOID={"surf_cafe":{"Galle Fort","Negombo","Trincomalee"},"beach_grill":{"Galle Fort"},"hill_cafe":set()}
FORCE=[("grill at the table","tabletop_grill"),("sushi counter","counter_seating"),("counter seats","counter_seating"),("oven in view","open_kitchen"),
 ("PCs, consoles","gaming_pcs consoles"),("neon-lit","gaming_pcs"),("brew bar","counter_seating"),("work by local","art_display"),("private booths","private_room")]
HOURS={"lunch":[("10:30","15:30"),("11:00","16:00"),("06:30","15:00")],"early_late":[("06:00","22:00"),("06:30","23:00"),("07:00","22:30")],
"night":[("17:00","01:00"),("18:00","02:00"),("17:30","00:00")],"early":[("06:00","20:00"),("06:30","21:00"),("06:00","21:30")],
"all_day":[("11:00","22:00"),("11:30","22:30"),("10:30","23:00")],"afternoon":[("10:00","22:00"),("11:00","22:30")],
"cafe":[("08:00","20:00"),("09:00","21:00"),("08:30","19:00")],"coffee":[("07:00","18:00"),("07:30","19:00"),("07:00","20:00")],
"coffee_late":[("07:00","21:00"),("07:30","22:00")],"long_cafe":[("08:00","23:00"),("09:00","22:00"),("10:00","00:00")],
"cafe_dinner":[("09:00","22:00"),("10:00","22:30")],"dinner_lunch":[("11:30","22:30"),("12:00","22:00"),("12:00","23:00")],
"dinner":[("18:00","22:30"),("18:30","23:00")],"bar":[("16:00","00:00"),("17:00","01:00"),("16:00","02:00")]}
ORDER=[["kottu_veg","kottu_egg","kottu_chicken","kottu_cheese"],["rc_veg","rc_chicken"],["fr_veg","fr_chicken","fr_seafood"],["tea_plain","tea_milk"],["americano","cappuccino","latte"],
 ["margherita","pepperoni"],["veg_biryani","chicken_biryani","mutton_biryani"],["hopper_plain","hopper_egg"],["buffet_lunch","buffet_dinner"],["burger_veg","burger_beef"],["fries","loaded_fries"],["vanilla_ice","sundae"],["croissant","pain_choc","almond_croissant"]]
clean=lambda n:re.sub(r"\s*\(.*?\)","",n)
# ---- review text -----------------------------------------------------------
GOOD=["{dish} was really good and came out hot.","Loved the {dish}. Will order it again.","The {dish} is worth the trip.","Came for the {dish} and it did not disappoint.","{dish} was fresh and the portion was decent.","If you go, get the {dish}.","Best {dish} I have had around {area}.","Ordered {dish} on a friend's advice. Good call.","{dish}, simple and done right.","My second visit and the {dish} was just as good.","The {dish} went fast at our table.","Did not expect much, but the {dish} surprised me."]
GOODP=["Staff were kind and quick.","Prices are fair for {area}.","Clean place and friendly people.","We stayed longer than planned.","Easy to find and not too crowded.","Ordered too much and took the rest home.","The bill was less than I expected.","My parents liked it too.","Went on a weekday and got a table straight away.","No complaints about the service."]
MID=["{dish} was okay, nothing special.","The {dish} was good but the wait was long.","Decent {dish}, but the price is a bit high.","Nice place, average {dish}.","{dish} tasted fine but came lukewarm.","Good idea, but the {dish} needs work.","Had the {dish}. Fine, not memorable.","{dish} was better last time.","Small portion of {dish} for the money."]
MIDP=["Service was slow when it got busy.","Finding parking took a while.","I would come back on a quieter day.","It gets hot inside in the afternoon.","Weekends are too crowded for me.","Menu is long but half of it was not available.","Music was a bit loud."]
BAD=["The {dish} was cold and we waited 40 minutes.","{dish} was too salty for me.","Expected more from the {dish} at this price.","They had run out of {dish} by the time we came.","Sent the {dish} back once and it was still wrong.","{dish} looked nothing like the photo.","Skip the {dish}."]
BADP=["Staff looked stressed and forgot our drinks.","The table was not clean.","Not sure I will come back.","The bill was wrong and took time to fix.","We asked for water three times.","Too noisy to talk."]
SG=["{dish} eka hari rasai, aye enawa.","{dish} eka supiri. Price ekath honda ganata.","Machan {dish} eka try karala balanna.","Set eka ekka giya, hodata enjoy kara. {dish} eka maru.","{dish} eka patta, portion ekath hondai.","Family ekath ekka giya, hamotama {dish} eka hari giya."]
SM=["{dish} eka nam ok, eth poddak late una.","Place eka lassanai, eth price eka tikak wadi.","{dish} eka hondai, eth service eka slow."]
SB=["{dish} eka sitila thibbe. Tikak disappointed.","Godak wela inna una, {dish} eka ganna."]
FACR={"wifi":"Wi-Fi was fast enough to work on.","reading_corner":"I read half a book in the reading corner.","board_games":"We borrowed a board game and lost track of time.","pool_table":"Had a few games of pool while waiting for food.",
"live_music":"The band was good and not too loud.","karaoke":"Karaoke night was hilarious.","sports_screens":"Watched the match here, great crowd.","garden":"Sitting in the garden was the best part.","rooftop":"The rooftop at sunset is lovely.",
"sea_view":"You can see the sea from the table.","lake_view":"Ask for a table with the lake view.","mountain_view":"The view of the hills is amazing in the morning.","kids_play_area":"The play area kept our kids busy.","private_room":"We booked the private room for a birthday.",
"resident_cats":"A cat slept next to me the whole time.","gaming_pcs":"The PCs run smoothly and the chairs are comfy.","consoles":"Good place for a few rounds of football on the console.","tabletop_grill":"Grilling at the table was fun.","power_outlets":"Plenty of plug points for my laptop.",
"art_display":"Nice paintings on the walls.","hammocks":"Fell asleep in a hammock.","counter_seating":"Sat at the counter and watched them work.","outdoor_seating":"The outside tables are nice in the evening."}
# ---- search tests: (query, rule text, function) -----------------------------
def tests():
    f=lambda *x:(lambda r:all(i in r["facilities"] for i in x)); ty=lambda *x:(lambda r:r["type_id"] in x)
    q=lambda *n:(lambda r:r["noise_level"] in n); d=lambda *x:(lambda r:any(i in r["_menu"] for i in x)); a=lambda *x:(lambda r:r["area"] in x)
    c=lambda *x:(lambda r:any(i in r["cuisines"] for i in x)); p=lambda *x:(lambda r:r["price_level"] in x)
    al=lambda *g:(lambda r:all(i(r) for i in g)); no=lambda g:(lambda r:not g(r)); o=lambda *g:(lambda r:any(i(r) for i in g))
    cafe=lambda r:"Cafe" in r["cuisines"]
    return [("somewhere quiet to read with coffee","reading corner, quiet, serves coffee",al(f("reading_corner"),q("quiet"),d("cappuccino","latte","flat_white","americano"))),
("cafe with fast wifi and plug points for my laptop","wifi and power outlets, not loud",al(f("wifi","power_outlets"),q("quiet","moderate"))),
("place to study for exams until late","work cafe open past 22:00",al(ty("work_cafe"),f("late_night"))),
("I want to play pool with friends","pool table",f("pool_table")),("bar showing the cricket match","sports screens and alcohol",f("sports_screens","serves_alcohol")),
("play board games on a rainy evening","board games",f("board_games")),("cafe with cats","resident cats",f("resident_cats")),
("gaming PCs to play with my team","gaming PCs",f("gaming_pcs")),("karaoke night","karaoke",f("karaoke")),("live band and drinks","live music and alcohol",f("live_music","serves_alcohol")),
("rooftop drinks at sunset","rooftop and alcohol",f("rooftop","serves_alcohol")),("dinner on the beach","beach grill with sea view",al(ty("beach_grill"),f("sea_view"))),
("breakfast after surfing","surf cafe",ty("surf_cafe")),("smoothie bowl near the beach","smoothie bowl in a coastal area",al(d("smoothie_bowl"),lambda r:r["area_group"]=="COAST")),
("coffee with a mountain view","mountain view and coffee or tea",al(f("mountain_view"),d("cappuccino","tea_pot","hot_choc","latte"))),
("romantic dinner for our anniversary","French, fine dining",ty("french_restaurant","fine_dining")),("quiet date night with sushi","Japanese restaurant with sushi",al(ty("japanese"),d("maki","salmon_nigiri"))),
("restaurant with a play area for my kids","kids play area",f("kids_play_area")),("place for a big family lunch with a private room","private room and family type",al(f("private_room"),ty("family_restaurant","chinese","biryani_house","hotel_buffet","north_indian"))),
("cheap rice and curry for lunch","rice and curry, price level 1",al(d("rc_veg","rc_chicken","rc_fish"),p(1))),("late night kottu","kottu and open late",al(d("kottu_chicken","kottu_cheese","kottu_egg"),f("late_night"))),
("cheese kottu in Nugegoda","cheese kottu, Nugegoda",al(d("kottu_cheese"),a("Nugegoda"))),("hot fish buns in the morning","fish buns, bakery",al(d("fish_bun"),ty("bakery"))),
("thosai for breakfast","thosai",d("masala_dosa","ghee_dosa")),("pure vegetarian restaurant","vegetarian type",ty("saivar_kade")),("Jaffna crab curry","crab curry",d("crab_curry")),
("chicken biryani for a group","chicken biryani",d("chicken_biryani")),("faluda and ice cream","faluda and an ice cream dish",al(d("faluda"),d("vanilla_ice","sundae","choc_sundae"))),
("butter croissant and good coffee","croissant and coffee",al(d("croissant"),d("cappuccino","latte","flat_white"))),("French restaurant","French cuisine",ty("french_restaurant")),("wood oven pizza place","Italian with pizza",al(ty("italian"),d("margherita"))),
("hot bowl of ramen","ramen",d("ramen_miso","ramen_beef")),("Korean BBQ where I grill the meat myself","tabletop grill",f("tabletop_grill")),("spicy tom yum","tom yum",d("tom_yum")),
("butter chicken and naan","butter chicken and naan",al(d("butter_chicken"),d("naan"))),("Chinese food for eight people","Chinese",ty("chinese")),("juicy beef burger","beef burger",d("burger_beef")),
("vegan lunch","vegan bowl or falafel",d("buddha_bowl","falafel")),("healthy brunch in Colombo city","healthy brunch cafe, Colombo 01-08",al(ty("brunch_cafe"),lambda r:r["area_group"]=="COL")),("cake shop for a birthday","dessert cafe",ty("dessert_cafe")),
("high tea with my mother","high tea",d("high_tea")),("cafe with a garden where I can bring my dog","garden and pet friendly",f("garden","pet_friendly")),("buffet for an office party","buffet",f("buffet")),
("seafood with a sea view","sea view and seafood dishes",al(f("sea_view"),d("prawns_garlic","seer","calamari","tuna_steak","chilli_crab"))),("art gallery cafe in Galle Fort","gallery cafe, Galle Fort",al(ty("art_cafe"),a("Galle Fort"))),
("modern Sri Lankan food for foreign guests","modern Sri Lankan",ty("modern_sl")),("specialty pour over coffee","pour over",d("v60")),
("rasa kottu ekak kanna","any kottu (Singlish)",d("kottu_chicken","kottu_cheese","kottu_egg","kottu_veg","kottu_seafood")),("sadda nathi cafe ekak study karanna","quiet cafe with wifi (Singlish)",al(cafe,q("quiet"),f("wifi"))),
("yaluwo ekka pool gahanna thanak","pool table (Singlish)",f("pool_table"))]
def pick(rng,seq): return seq[rng.randrange(len(seq))]
def rnd_price(x): return int(round(x/10)*10) if x<1000 else int(round(x/50)*50)
def allocate(n):
    tot=sum(t["weight"] for t in T); raw=[n*t["weight"]/tot for t in T]; c=[max(1,math.floor(x)) for x in raw]
    for i in sorted(range(len(T)),key=lambda i:raw[i]-math.floor(raw[i]),reverse=True):
        if sum(c)>=n: break
        c[i]+=1
    while sum(c)>n: c[c.index(max(c))]-=1
    while sum(c)<n: c[c.index(max(c))]+=1
    return c
def choose_area(rng,t):
    g={re.match(r"[A-Z]+",k)[0]:float(re.search(r"[\d.]+",k)[0]) for k in t["areas"].split()}
    pool,w=[],[]
    for grp,gw in g.items():
        ar=[a for a,v in AREAS.items() if v[5]==grp and a not in AVOID.get(t["id"],())]
        pw=[PREFER.get(t["id"],{}).get(a,1) for a in ar]
        for a,x in zip(ar,pw): pool.append(a); w.append(gw*x/sum(pw))
    return rng.choices(pool,w)[0]
def make_vibe(rng,t,op,fac,menu,area):
    shown=[f for f in NOTABLE if f in fac]; rng.shuffle(shown)
    said=op.lower(); skip={"garden":"garden","rooftop":"rooftop","pool_table":"pool","kids_play_area":"play corner","counter_seating":"counter","reading_corner":"book","resident_cats":"cats","mountain_view":"hill","sea_view":"sand","sports_screens":"screens","outdoor_seating":"garden","tabletop_grill":"grill","board_games":"game","gaming_pcs":"pcs","art_display":"exhibition","open_kitchen":"in view"}
    main=[f for f in shown if not(f in skip and skip[f] in said)]
    main.sort(key=lambda f:f in("parking","outdoor_seating","wifi","counter_seating")); main=main[:rng.choice([1,2,2,3])]
    s=[(f"In {area}, {op[0].lower()+op[1:]}" if rng.random()<.35 else op)+"."]
    s.append(pick(rng,t["atmos"])+".")
    if main:
        ph=[pick(rng,FAC[f]) for f in main]; j=ph[0] if len(ph)==1 else ", ".join(ph[:-1])+" and "+ph[-1]
        s.append(pick(rng,["It has {}.","You will find {}.","Extras include {}."]).format(j))
    food=[m for m in menu if DISHES[m]["category"]!="Drinks" and m in t["req"]] or menu
    ds=rng.sample(food,min(2,len(food))); nm=[clean(DISHES[x]["name"]) for x in ds]
    if rng.random()<.75: s.append(pick(rng,["Known for its {}.","Regulars order the {}.","Try the {}."]).format(" and ".join(nm)))
    s.append(pick(rng,t["suits"])+".")
    if rng.random()<.3: s[1],s[-1]=s[-1],s[1]
    return " ".join(s)
def generate(n,seed,rmin,rmax):
    rng=random.Random(seed); R,M,V=[],[],[]; used=set(); vibes=set()
    people=[f"demo_user_{i:03d}" for i in range(1,201)]
    for t,cnt in zip(T,allocate(n)):
        px,sx=t["names"].split("/"); px=px.split("|") if "|" in px else px.split(); combos=[f"{a} {b}".strip() for a in px for b in sx.split("|")]; rng.shuffle(combos)
        # use every first name once before repeating one
        seen=Counter(); ordered=[]
        for c in combos:
            k=next(p for p in px if c.startswith(p)); ordered.append((seen[k],len(ordered),c)); seen[k]+=1
        names=[c for *_,c in sorted(ordered)]
        for i in range(cnt):
            area=choose_area(rng,t); lat,lng,jit,dx,dy,grp,feat=AREAS[area]; feats=feat.split()
            op=pick(rng,t["openers"]); forced=[]
            if isinstance(op,tuple): op,ff=op; forced+=ff.split()
            for key,ff in FORCE:
                if key in op: forced+=ff.split()
            fac=set(forced)
            for item in t["fac"].split():
                k,p=item.split(":")
                if rng.random()<float(p) and (k not in NEEDS or NEEDS[k] in feats): fac.add(k)
            hrs=pick(rng,HOURS[t["hours"]])
            late=hrs[1]<"06:00" or hrs[1]>="23:00"   # late_night must agree with the closing time
            if "late_night" in fac and not late: hrs=(hrs[0],"23:30"); late=True
            (fac.add if late else fac.discard)("late_night")
            week={d:{"open":hrs[0],"close":hrs[1]} for d in DAYS}
            if t["id"] in("buth_kade",) and rng.random()<.5: week["sun"]=None
            elif t["hours"] in("cafe","dinner","dinner_lunch") and rng.random()<.2: week["mon"]=None
            ok=lambda d:not(("A" in DISHES[d]["flags"] and "serves_alcohol" not in fac) or ("P" in DISHES[d]["flags"] and t.get("no_pork")))
            req=[d for d in t["req"] if ok(d)]; opt=[d for d in t["opt"] if ok(d) and d not in req]
            k=max(len(req),rng.randint(*t["n"])); menu=req+rng.sample(opt,min(len(opt),k-len(req)))
            if "serves_alcohol" in fac and not any("A" in DISHES[d]["flags"] and DISHES[d]["category"]=="Drinks" for d in menu): menu.append(rng.choice(["beer","wine"]))
            if not any(DISHES[d]["category"]=="Drinks" for d in menu): menu.append(rng.choice(["lime","iced_tea"]))
            pos=rng.uniform(*t["p"])+(.05 if area in("Colombo 01","Colombo 03","Colombo 07") else -.05 if grp in("TOWN","NORTH") else 0); pos=min(1,max(0,pos))
            price={d:rnd_price(min(DISHES[d]["hi"],max(DISHES[d]["lo"],DISHES[d]["lo"]*(DISHES[d]["hi"]/DISHES[d]["lo"])**pos*rng.uniform(.93,1.07)))) for d in menu}
            for ch in ORDER:
                hv=[d for d in ch if d in price]
                for d,v in zip(hv,sorted(price[d] for d in hv)): price[d]=v
            mains=[price[d] for d in menu if DISHES[d]["category"]=="Mains"] or [sum(sorted(price[d] for d in menu)[-3:])/3]
            med=statistics.median(mains); lvl=1 if med<1000 else 2 if med<2200 else 3 if med<4200 else 4
            if "buffet" in fac: lvl=3 if min(price["buffet_lunch"],price["buffet_dinner"])<6500 else 4; med=price["buffet_lunch"]
            name=names[i] if i<len(names) else names[i%len(names)]
            if name in used: name=f"{name} {area}"
            assert name not in used,name
            used.add(name); rid=str(uuid.uuid5(NS,f"{seed}:{name}"))
            for _ in range(50):
                vibe=make_vibe(rng,t,op,fac,menu,area)
                if vibe not in vibes: break
            vibes.add(vibe)
            off=lambda s:rng.uniform(0,jit)*s if s else rng.uniform(-jit,jit)
            q=rng.gauss(4.05,.4)
            R.append(dict(id=rid,name=name,type_id=t["id"],type_label=t["label"],cuisines=t["cuisine"],area=area,area_group=grp,address=f"Demo location, {area}",latitude=round(lat+off(dy),6),longitude=round(lng+off(dx),6),
             vibe_description=vibe,facilities_text="Facilities: "+", ".join(FAC[f][0] for f in sorted(fac))+"." if fac else "",mood_tags=t["moods"],noise_level=pick(rng,t["noise"]),facilities=sorted(fac),price_level=lvl,typical_main_lkr=int(med),opening_hours=week,is_demo=True,_menu=menu))
            for d in menu:
                D=DISHES[d]; M.append(dict(id=str(uuid.uuid5(NS,rid+d)),restaurant_id=rid,name=D["name"],description=D["desc"],category=D["category"],price_lkr=price[d],food101_class=D["food101"],dish_key=d,is_demo=True))
            fr=[f for f in fac if f in FACR]
            for u in rng.sample(people,rng.randint(rmin,rmax)):
                s=min(5,max(1,round(rng.gauss(q,.85)))); dish=clean(DISHES[pick(rng,menu)]["name"]).lower(); r=rng.random()
                if r<.15: txt=pick(rng,SG if s>=4 else SM if s==3 else SB); lang="singlish"
                else:
                    a,b=(GOOD,GOODP) if s>=4 else (MID,MIDP) if s==3 else (BAD,BADP); txt=pick(rng,a); lang="en"
                    if rng.random()<.55: txt+=" "+pick(rng,b)
                    if s>=4 and fr and rng.random()<.6: txt+=" "+FACR[pick(rng,sorted(fr))]
                txt=txt.format(dish=dish,area=area); txt=txt[0].upper()+txt[1:]
                V.append(dict(id=str(uuid.uuid5(NS,rid+u)),restaurant_id=rid,reviewer_key=u,rating=s,text=txt,language=lang,is_demo=True))
    return R,M,V
def validate(R,M,V):
    by={}; [by.setdefault(m["restaurant_id"],[]).append(m) for m in M]; e=[]
    def ck(c,m):
        if not c: e.append(m)
    ck(len({r["id"] for r in R})==len(R),"duplicate restaurant id"); ck(len({r["name"].lower() for r in R})==len(R),"duplicate name"); ck(len({r["vibe_description"] for r in R})==len(R),"duplicate vibe")
    ck(len({(v["restaurant_id"],v["reviewer_key"]) for v in V})==len(V),"reviewer repeated"); ck(len({m["id"] for m in M})==len(M),"duplicate menu id")
    typ={t["id"]:t for t in T}
    for r in R:
        f=set(r["facilities"]); feat=AREAS[r["area"]][6].split(); ds=[DISHES[m["dish_key"]] for m in by[r["id"]]]; t=typ[r["type_id"]]; n=r["name"]
        for k,v in NEEDS.items(): ck(k not in f or v in feat,f"{n}: {k} impossible in {r['area']}")
        ck("serves_alcohol" in f or not any("A" in d["flags"] for d in ds),f"{n}: alcohol without a bar")
        if t.get("veg"): ck(all("V" in d["flags"] for d in ds),f"{n}: meat in a vegetarian place")
        if t.get("no_pork"): ck(not any("P" in d["flags"] for d in ds),f"{n}: pork")
        if t.get("no_alc"): ck("serves_alcohol" not in f,f"{n}: alcohol")
        if t.get("adult"): ck("kids_play_area" not in f,f"{n}: play area in a bar")
        ck(5.8<r["latitude"]<9.9 and 79.6<r["longitude"]<81.95,f"{n}: outside Sri Lanka"); ck(len(by[r["id"]])>=7,f"{n}: small menu")
        pr={m["dish_key"]:m["price_lkr"] for m in by[r["id"]]}
        for d,p in pr.items(): ck(DISHES[d]["lo"]*.94<=p<=DISHES[d]["hi"]*1.06,f"{n}: price {d} {p}")
        for ch in ORDER:
            h=[pr[d] for d in ch if d in pr]; ck(h==sorted(h),f"{n}: price order {ch}")
        ck(set(r["cuisines"]) and 12<=len(r["vibe_description"].split())<=110,f"{n}: vibe length")
    ck(all(1<=v["rating"]<=5 for v in V),"rating")
    return e
def write(path,rows,cols):
    with open(path,"w",newline="",encoding="utf-8") as h:
        w=csv.writer(h); w.writerow(cols)
        for r in rows: w.writerow([json.dumps(r[c],ensure_ascii=False) if isinstance(r[c],(list,dict)) else "" if r[c] is None else str(r[c]).lower() if isinstance(r[c],bool) else r[c] for c in cols])
def main():
    a=argparse.ArgumentParser(); a.add_argument("--restaurants",type=int,default=500); a.add_argument("--seed",type=int,default=42); a.add_argument("--reviews-min",type=int,default=3); a.add_argument("--reviews-max",type=int,default=8); a.add_argument("--out",default="output"); x=a.parse_args()
    if x.restaurants<len(T): a.error(f"--restaurants must be at least {len(T)}, one per type")
    R,M,V=generate(x.restaurants,x.seed,x.reviews_min,x.reviews_max); err=validate(R,M,V)
    if err: raise SystemExit("VALIDATION FAILED\n"+"\n".join(err[:40]))
    o=Path(x.out); o.mkdir(parents=True,exist_ok=True)
    write(o/"restaurants.csv",R,[c for c in R[0] if c!="_menu"]); write(o/"menu_items.csv",M,list(M[0])); write(o/"reviews.csv",V,list(V[0]))
    Q=[]
    for i,(q,rule,fn) in enumerate(tests(),1):
        ids=[r["id"] for r in R if fn(r)]; Q.append(dict(id=i,query=q,rule=rule,relevant_count=len(ids),relevant_restaurant_ids=ids))
    write(o/"search_tests.csv",Q,list(Q[0]))
    write(o/"restaurant_types.csv",[dict(type_id=t["id"],label=t["label"],count=sum(r["type_id"]==t["id"] for r in R),cuisines=t["cuisine"],noise=t["noise"],moods=t["moods"],facilities_with_probability=t["fac"],research_source=t["source"] or "") for t in T],["type_id","label","count","cuisines","noise","moods","facilities_with_probability","research_source"])
    write(o/"price_reference.csv",[dict(dish_key=d["id"],name=d["name"],category=d["category"],low_lkr=d["lo"],high_lkr=d["hi"],basis="published price" if d["sourced"] else "estimate",food101_class=d["food101"]) for d in DISHES.values()],["dish_key","name","category","low_lkr","high_lkr","basis","food101_class"])
    n=len(M)+len(V); L=[f"Validation passed. seed={x.seed}",f"restaurants={len(R)} menu_items={len(M)} reviews={len(V)} search_tests={len(Q)}",f"types={len(T)} areas_used={len({r['area'] for r in R})}",
     f"embedding queue at 10 chunks a minute: {n} chunks = {n/600:.1f} hours","","By area group: "+str(dict(Counter(r["area_group"] for r in R))),"Price levels: "+str(dict(sorted(Counter(r["price_level"] for r in R).items()))),
     "Ratings: "+str(dict(sorted(Counter(v["rating"] for v in V).items()))),"Facilities: "+str(dict(Counter(f for r in R for f in r["facilities"]).most_common())),"Search tests with no match: "+str([q["query"] for q in Q if not q["relevant_count"]])]
    (o/"report.txt").write_text("\n".join(L),encoding="utf-8"); print("\n".join(L))
if __name__=="__main__": main()
