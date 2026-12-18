"""Generate SIMULATED quick-commerce shelf-audit data.

Calibrated to: Bernstein (Oct 2026) average in-stock rates by platform
(Blinkit 94.4%, Swiggy Instamart 83.8%, Zepto 82.5%) and indicative MRPs
from public listings (Dec 2026). Every number here is dummy data.
"""
import csv, json, random

random.seed(42)

# id, brand, product, sub-category, pack, indicative MRP, base daily units per dark store
SKUS = [
    ("CH01","Lay's","India's Magic Masala","Chips","48 g",20,38),
    ("CH02","Lay's","Classic Salted","Chips","48 g",20,30),
    ("CH03","Lay's","American Style Cream & Onion","Chips","48 g",20,28),
    ("CH04","Kurkure","Masala Munch","Chips","75 g",20,36),
    ("CH05","Doritos","Nacho Cheese","Chips","44 g",30,12),
    ("CH06","Bingo","Mad Angles Achaari Masti","Chips","66 g",20,18),
    ("CH07","Bingo","Tedhe Medhe Masala Tadka","Chips","60 g",20,14),
    ("CH08","Pringles","Original","Chips","107 g",110,9),
    ("CH09","Uncle Chipps","Spicy Treat","Chips","50 g",20,10),
    ("CH10","Too Yumm","Multigrain Chips","Chips","54 g",30,8),
    ("CH11","Balaji","Wafers Simply Salted","Chips","45 g",20,9),
    ("CH12","Haldiram's","Classic Salted Chips","Chips","50 g",20,8),
    ("NA01","Haldiram's","Aloo Bhujia","Namkeen","200 g",55,22),
    ("NA02","Haldiram's","Bhujia Sev","Namkeen","200 g",60,16),
    ("NA03","Haldiram's","Navrattan","Namkeen","200 g",60,12),
    ("NA04","Haldiram's","Moong Dal","Namkeen","200 g",60,13),
    ("NA05","Haldiram's","Khatta Meetha","Namkeen","200 g",55,11),
    ("NA06","Bikaji","Bikaneri Bhujia","Namkeen","200 g",60,10),
    ("NA07","Bikaji","Aloo Bhujia","Namkeen","200 g",55,8),
    ("NA08","Cornitos","Nacho Crisps Tomato Mexicana","Namkeen","60 g",50,7),
    ("BI01","Parle","Parle-G Original","Biscuits","500 g",50,20),
    ("BI02","Parle","Hide & Seek","Biscuits","100 g",30,14),
    ("BI03","Parle","Monaco","Biscuits","75 g",20,10),
    ("BI04","Britannia","Good Day Cashew","Biscuits","100 g",30,18),
    ("BI05","Britannia","Marie Gold","Biscuits","150 g",30,15),
    ("BI06","Britannia","Bourbon","Biscuits","100 g",30,14),
    ("BI07","Britannia","NutriChoice Digestive","Biscuits","200 g",50,9),
    ("BI08","Sunfeast","Dark Fantasy Choco Fills","Biscuits","75 g",45,16),
    ("BI09","Sunfeast","Mom's Magic Cashew & Almond","Biscuits","100 g",30,9),
    ("BI10","Cadbury","Oreo Original","Biscuits","120 g",35,17),
    ("BI11","Unibic","Choco Chip Cookies","Biscuits","75 g",40,7),
    ("BI12","McVitie's","Digestive","Biscuits","250 g",90,6),
    ("HE01","Farmley","Roasted Makhana Peri Peri","Better-for-you","60 g",99,6),
    ("HE02","Tata Soulfull","Ragi Bites Choco Fills","Better-for-you","75 g",50,5),
    ("HE03","Too Yumm","Veggie Stix","Better-for-you","30 g",20,6),
    ("HE04","Yoga Bar","Protein Bar","Better-for-you","60 g",100,5),
    ("HE05","Beyond Snack","Kerala Banana Chips","Better-for-you","100 g",99,4),
    ("HE06","Happilo","Roasted Salted Almonds","Better-for-you","100 g",160,4),
    ("HE07","The Whole Truth","Protein Bar","Better-for-you","52 g",110,4),
    ("HE08","Open Secret","Nutty Cookies","Better-for-you","75 g",99,3),
]

PLATFORMS = {  # target in-stock among listed SKUs, demand share multiplier
    "Blinkit": (0.935, 1.25),
    "Zepto": (0.825, 1.0),
    "Swiggy Instamart": (0.81, 0.9),
}
AREAS = {"Koramangala": 1.2, "Whitefield": 1.0, "Malleshwaram": 0.8}
ROUNDS = [("2026-12-12", "Morning"), ("2026-12-12", "Evening"),
          ("2026-12-15", "Morning"), ("2026-12-15", "Evening")]

# Not-listed (assortment gaps): mostly D2C / better-for-you on Instamart & Zepto
NOT_LISTED = {("HE05","Swiggy Instamart"),("HE08","Swiggy Instamart"),("HE02","Zepto"),
              ("HE08","Zepto"),("CH12","Blinkit"),("NA07","Zepto"),("BI11","Swiggy Instamart"),
              ("CH10","Swiggy Instamart"),("HE06","Zepto")}
# Storylines (planted so the model has something to find)
HOTSPOTS = {  # (sku prefix or id, platform, area) -> extra OOS probability
    ("NA0","Zepto","Whitefield"): 0.35,          # Haldiram's/Bikaji namkeen replenishment gap
    ("CH01","Swiggy Instamart","Koramangala"): 0.40,  # top seller runs dry in evenings
    ("CH04","Swiggy Instamart","Koramangala"): 0.35,
    ("BI08","Zepto","Koramangala"): 0.30,
    ("CH08","Swiggy Instamart","Whitefield"): 0.45,   # Pringles: sponsored but OOS
}
SPONSOR_BIAS = {"Pringles":0.6,"Doritos":0.5,"Farmley":0.55,"Yoga Bar":0.6,"The Whole Truth":0.55,
                "Happilo":0.45,"Too Yumm":0.4,"Cornitos":0.35,"Unibic":0.3,"Sunfeast":0.25,"Bingo":0.2}

max_units = max(s[6] for s in SKUS)
rows = []
for sid, brand, prod, sub, pack, mrp, units in SKUS:
    velocity = units / max_units
    # per platform/brand base discount (MRP-led price points rarely discounted)
    for plat, (instock, pshare) in PLATFORMS.items():
        listed = (sid, plat) not in NOT_LISTED
        base_oos = 1 - instock
        for area, amult in AREAS.items():
            area_pen = {"Koramangala":1.05,"Whitefield":1.15 if plat!="Blinkit" else 1.0,"Malleshwaram":0.85}[area]
            hot = 0.0
            for (key, hp, ha), extra in HOTSPOTS.items():
                if sid.startswith(key) and hp == plat and ha == area:
                    hot = extra
            sp_prob = SPONSOR_BIAS.get(brand, 0.08)
            if plat == "Zepto":
                sp_prob *= 0.8
            sponsored_listing = random.random() < sp_prob
            for date, slot in ROUNDS:
                if not listed:
                    rows.append(dict(sku_id=sid, brand=brand, product=prod, sub_category=sub, pack=pack,
                        platform=plat, area=area, date=date, slot=slot, listed="No", in_stock="No",
                        mrp="", selling_price="", discount_pct="", sponsored="No", search_rank="",
                        eta_min="", daily_units_est=round(units*pshare*amult,1)))
                    continue
                p_oos = base_oos * (0.55 + 0.9*velocity) * area_pen * (1.3 if slot=="Evening" else 0.75) + hot*(1.2 if slot=="Evening" else 0.7)
                oos = random.random() < min(p_oos, 0.95)
                if sub == "Chips" and mrp <= 30:
                    disc = random.choice([0,0,0,0,5,10])
                elif sub == "Better-for-you":
                    disc = random.choice([10,15,20,25,30])
                else:
                    disc = random.choice([0,5,8,10,12,15])
                if plat == "Swiggy Instamart" and sub != "Chips":
                    disc += random.choice([0,3,5])
                spv = round(mrp * (1 - disc/100))
                # Zepto ads are partly stock-aware: sponsored tag drops when OOS sometimes
                sponsored = sponsored_listing and not (oos and plat == "Zepto" and random.random() < 0.6)
                rank = random.randint(1,3) if sponsored else random.randint(1,12)
                eta = {"Blinkit":(8,14),"Zepto":(7,12),"Swiggy Instamart":(9,17)}[plat]
                rows.append(dict(sku_id=sid, brand=brand, product=prod, sub_category=sub, pack=pack,
                    platform=plat, area=area, date=date, slot=slot, listed="Yes",
                    in_stock="No" if oos else "Yes", mrp=mrp,
                    selling_price=spv, discount_pct=round(100*(mrp-spv)/mrp,1),
                    sponsored="Yes" if sponsored else "No", search_rank=rank,
                    eta_min=random.randint(*eta), daily_units_est=round(units*pshare*amult,1)))

cols = list(rows[0].keys())
with open("data/simulated_shelf_audit.csv","w",newline="") as f:
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)
with open("data/template_blank.csv","w",newline="") as f:
    csv.writer(f).writerow(cols)

# quick calibration check
for plat in PLATFORMS:
    L = [r for r in rows if r["platform"]==plat and r["listed"]=="Yes"]
    print(plat, len(L), round(100*sum(r["in_stock"]=="Yes" for r in L)/len(L),1))
print("rows", len(rows))
