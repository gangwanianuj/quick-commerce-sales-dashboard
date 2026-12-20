"""Generate a synthetic quick-commerce sales dataset for a Pune demo dashboard.
All numbers are made up. Output: columnar JSON for the dashboard."""
import json, math, random, sys
from datetime import date, timedelta

random.seed(20261219)
out = sys.argv[1]

END = date(2026, 12, 18)
DAYS = 90
START = END - timedelta(days=DAYS - 1)

stores = [  # name, size factor, base delivery minutes
    ("Baner", 1.30, 11.2), ("Hinjewadi Ph 1", 1.22, 12.6), ("Koregaon Park", 1.15, 10.4),
    ("Viman Nagar", 1.05, 10.9), ("Kothrud", 0.98, 11.8), ("Wakad", 0.92, 12.9),
    ("Aundh", 0.85, 10.7), ("Hadapsar", 0.80, 13.4),
]
cats = [  # name, share of orders containing it, avg basket value contribution (Rs), units per order
    ("Fruits & vegetables", 0.30, 165, 3.1), ("Dairy, bread & eggs", 0.34, 120, 2.4),
    ("Snacks & munchies", 0.22, 145, 2.6), ("Cold drinks & juices", 0.16, 130, 2.2),
    ("Atta, rice & dal", 0.12, 310, 1.6), ("Personal care", 0.09, 260, 1.5),
    ("Cleaning essentials", 0.08, 230, 1.7), ("Instant & frozen food", 0.11, 175, 2.0),
]
DIWALI = date(2026, 11, 8)

dates, rows = [], {k: [] for k in ["d", "s", "c", "o", "g", "u", "x", "t", "n", "k"]}
for i in range(DAYS):
    d = START + timedelta(days=i)
    dates.append(d.isoformat())
    trend = 1 + 0.0035 * i  # steady growth
    dow = d.weekday()
    wk = {5: 1.22, 6: 1.28, 4: 1.08}.get(dow, 1.0)
    dd = (d - DIWALI).days
    fest = 1 + 1.05 * math.exp(-(dd / 2.6) ** 2) if -8 <= dd <= 4 else 1.0
    if -3 <= dd <= 0:
        fest += 0.15
    rain = 1.0 + (0.12 if d.month == 9 and random.random() < 0.35 else 0)
    for si, (sn, sf, base_min) in enumerate(stores):
        base_orders = 980 * sf * trend * wk * fest * rain * random.uniform(0.93, 1.07)
        load = base_orders / (980 * sf)
        mins = base_min * (1 + 0.16 * (load - 1)) * random.uniform(0.95, 1.05)
        for ci, (cn, share, val, upo) in enumerate(cats):
            cf = share
            if dd in range(-8, 3) and cn in ("Snacks & munchies", "Cleaning essentials", "Cold drinks & juices"):
                cf *= 1.45
            if d.month == 12 and cn == "Personal care":
                cf *= 1.12
            o = round(base_orders * cf * random.uniform(0.9, 1.1))
            g = round(o * val * random.uniform(0.94, 1.06) * (1.04 if fest > 1.2 else 1))
            u = round(o * upo * random.uniform(0.95, 1.05))
            disc = round(g * random.uniform(0.045, 0.075) * (1.6 if fest > 1.2 else 1))
            late = round(o * max(0.02, min(0.3, (mins - 10) / 22)) * random.uniform(0.8, 1.2))
            canc = round(o * random.uniform(0.012, 0.024) * (1.4 if fest > 1.4 else 1))
            for k, v in zip(rows, [i, si, ci, o, g, u, disc, round(mins * 10), late, canc]):
                rows[k].append(v)

# orders by hour of day per store (average day), for the heatmap
curve = [0.004, 0.002, 0.001, 0.001, 0.001, 0.003, 0.018, 0.045, 0.062, 0.055, 0.047, 0.048,
         0.052, 0.05, 0.042, 0.04, 0.046, 0.058, 0.072, 0.086, 0.089, 0.078, 0.06, 0.04]
tot = sum(curve)
hourly = []
for si, (sn, sf, _) in enumerate(stores):
    tilt = 1.18 if sn in ("Hinjewadi Ph 1", "Wakad", "Baner") else 1.0  # late-evening IT crowd
    row = []
    for h, c in enumerate(curve):
        f = c / tot * (tilt if h >= 20 or h <= 1 else 1)
        if sn == "Koregaon Park" and (h >= 22 or h <= 1):
            f *= 1.35
        row.append(round(1150 * sf * f * random.uniform(0.92, 1.08)))
    hourly.append(row)

skus = [
    ("Amul Taaza toned milk 500 ml", 1, 27), ("Farm eggs, 6 pcs", 1, 54), ("Brown bread 400 g", 1, 50),
    ("Onion 1 kg", 0, 42), ("Tomato 500 g", 0, 24), ("Banana, 6 pcs", 0, 48), ("Coriander bunch", 0, 12),
    ("Potato chips, classic salted", 2, 20), ("Bhujia 400 g", 2, 105), ("Dark chocolate 80 g", 2, 99),
    ("Cola 750 ml", 3, 40), ("Coconut water 200 ml", 3, 45), ("Cold coffee can", 3, 65),
    ("Whole wheat atta 5 kg", 4, 265), ("Basmati rice 1 kg", 4, 145), ("Toor dal 1 kg", 4, 168),
    ("Shampoo 340 ml", 5, 299), ("Toothpaste 150 g", 5, 110), ("Dishwash liquid 750 ml", 6, 189),
    ("Detergent powder 1 kg", 6, 135), ("Instant noodles, 4 pack", 7, 56), ("Frozen peas 500 g", 7, 95),
    ("Paneer 200 g", 1, 90), ("Curd 400 g", 1, 35),
]
sku_out = []
for name, ci, price in skus:
    units = round(random.uniform(0.6, 1.4) * 21000 * (60 / price) ** 0.55)
    sku_out.append([name, ci, units, units * price])

data = {
    "note": "Synthetic demo data generated for illustration. Not real Blinkit, Swiggy Instamart or Zepto figures.",
    "dates": dates, "stores": [s[0] for s in stores], "cats": [c[0] for c in cats],
    "cols": ["day", "store", "cat", "orders", "gmv", "units", "discount", "mins10", "late", "cancelled"],
    "rows": rows, "hourly": hourly, "skus": sku_out,
}
with open(out, "w") as f:
    json.dump(data, f, separators=(",", ":"))
print(len(rows["o"]), "rows")
