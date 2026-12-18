# Quick-commerce shelf gap model (snacks)

An independent category-management project by **Ansh Gupta**.

**Live demo:** open `index.html` through GitHub Pages (Settings → Pages → Deploy from branch → `main` / root).

> This copy runs on **simulated data**. The model is built so that a brand or platform team can upload its own availability data and get the same analysis.

## The problem

Quick commerce in India has moved from a race on delivery time to a race on availability. Every dark store holds its own stock, so the same SKU can be in stock in one area and empty in the next. Published benchmarks (Bernstein, Oct 2026) put average in-stock rates at about 94% on Blinkit and about 82–84% on Zepto and Swiggy Instamart. Industry coverage also shows sponsored ads still being served for items that a local dark store has run out of.

A category manager loses sales and ad money to this, usually without seeing where.

**The question:** in snacks, where are we losing sales on quick commerce, how much is it worth, and what should be fixed first?

## What the model does

| Output | How it is calculated |
|---|---|
| In-stock rate by app × area | in-stock checks ÷ checks where the SKU is listed |
| Revenue at stake per day | daily units × OOS share × avg selling price × lost-sale rate |
| Ad spend on empty shelves | (sponsored and OOS checks ÷ checks) × ad spend per SKU per store per day |
| Assortment gaps | SKUs one app lists and another doesn't; value = avg demand where listed × price × 50% |
| Price parity flags | SKUs priced 8% or more above the cheapest app |
| **Ranked fix list** | each SKU × app × area gets one action, ranked by ₹ at stake |

Action rules: not listed → **list it** · sponsored while out of stock → **pause ads and restock** · OOS in half the checks or more → **raise safety stock** · OOS only in evening checks → **add an evening top-up** · OOS in 25–49% of checks → **raise the reorder point**.

The lost-sale rate, ad spend and number of dark stores are editable on the page.

## Data

- `data/simulated_shelf_audit.csv`: 1,440 checks (40 SKUs × 3 apps × 3 Bengaluru areas × 4 rounds).
- `data/template_blank.csv`: the columns a team fills in to run the model on real data.
- `gen_data.py`: the script that generated the simulated data (seeded, reproducible).

How the simulated data was built: in-stock probabilities are tuned to the Bernstein platform averages (simulated result: Blinkit 94.7%, Zepto 82.2%, Instamart 84.3%). MRPs are indicative public prices from Dec 2026. Daily demand per dark store is an assumption. A few patterns are planted for the model to find (for example, a namkeen replenishment gap on one app in one area). **The findings demonstrate the model. They are not market facts.**

## Run it on real data

1. Export availability checks in the template's columns (or record a shelf audit by hand).
2. Open the page, then **Upload CSV** or paste the data.
3. Everything is calculated in the browser. No data leaves the device.

## Limits

- A snapshot shows how often a shelf is empty, not why (late replenishment, forecast error or listing errors).
- Demand per store is an estimate until sell-through data is plugged in.
- Not every out-of-stock is a lost sale for the brand, so tune the lost-sale rate.

## Tech

One static HTML page, plain JavaScript and PapaParse for CSV parsing. No build step.

---
*Independent study for portfolio purposes. Not done for, or endorsed by, any platform or brand. Brand names are used only to describe products.*
