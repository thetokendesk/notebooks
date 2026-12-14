# Kestrine Cold Brew launch model

Use the two yellow selectors on **Summary** to change the demand case and co-packer independently. The workbook opens on **Base / Riverbend**. The forecast covers April 2027 through March 2030. February and March 2027 capture setup payments so the funding calculation starts with the first dollar spent.

## What the launch needs

With Riverbend, the base case needs **$57,396 in August 2027**. Monthly operating profit first reaches break-even in **July 2027**. Cumulative cash pays back in **December 2028** and stays positive at each subsequent month-end. This case includes the three prospective grocery stores buying 1,500 cans a month from July 2027.

Riverbend is the default because its smaller runs reduce peak funding by **$22,040** and avoid projected expiry in the base case. Blue Ridge's lower filling cost brings base-case payback forward by three months. Holding all other Base / Riverbend assumptions fixed, setting grocery volume to zero moves cash payback to **April 2029**. Fewer early runs shift peak funding to **$55,152 in January 2028**. The table uses the assumptions saved with the workbook.

| Demand | Co-packer | Peak funding | First operating break-even | First cash payback | Cans expired | March 2030 cash¹ |
|---|---|---:|---|---|---:|---:|
| Low | Riverbend | $116,432 | Beyond plan | Beyond plan | 0 | ($111,507) |
| Low | Blue Ridge | $217,050 | June 2029 | Beyond plan | 133,626 | ($212,125) |
| Base | Riverbend | $57,396 | July 2027 | December 2028 | 0 | $143,373 |
| Base | Blue Ridge | $79,436 | August 2027 | September 2028 | 15,897 | $201,677 |
| High | Riverbend | $50,305 | July 2027 | March 2028 | 0 | $469,364 |
| High | Blue Ridge | $63,367 | July 2027 | December 2027 | 1,932 | $615,752 |

¹ Cumulative incremental cash before financing. The high case with Blue Ridge dips below zero again in January 2028 and achieves sustained month-end payback in February 2028. “Beyond plan” means the threshold is still unmet at the end of the forecast.

## Demand and café substitution

- The launch is one 8 oz Original can. The possible decaf extension has no committed volume, recipe cost or artwork budget. Prices and costs stay at the quoted levels throughout.
- Café rates cover all three sites combined and apply every calendar day. Low and High use 70% and 130% of Base café rates, launch online orders and wholesale volumes. Online orders grow from 105, 150 or 195 boxes at 2%, 5% or 7% per month. Each month rounds the compounded forecast to whole boxes.
- Wholesale ramps in equal monthly steps to month six, then holds steady. Grocery is unsigned. Low assumes zero grocery sales. Base and High start in month four at 1,500 and 1,950 cans per month across all three stores. Kestrine receives $2.25 per can.
- Low, Base and High assume 45%, 30% and 15% of café cans replace an iced drink. Tom expects a similar margin per drink. With iced-specific costs unavailable, the model uses the trailing year's blended café contribution. In November 2025 through October 2026, the three cafés earned $3.76 gross profit per drink on a $5.45 average ticket. Deducting the avoided card fee gives **$3.59 of lost contribution per displaced drink**. This reduces project earnings and cash once. [Channel sales history](data/sales-monthly.csv)

## Production, shelf life and cash

- **Run planning.** Each shipment arrives packed on the first of the month. Orders precede receipt by the quoted three or six weeks. The model uses older stock first and orders the smallest whole number of minimum-sized runs that can cover the remaining forecast demand. It assumes the sales forecast is available at the order date. Freight is $450 per run, including when several runs arrive together.
- **Expiry.** Sales accrue evenly through each month for stock allocation. Each batch can sell for 120 calendar days from packing. Only demand falling before its expiration can draw from that batch. The remaining cans are written off at landed cost in the expiration month. The **Batches** sheet shows every production month's sell-through.
- **Supplier cash.** Coffee and sleeves are paid for with the production order. Sleeves are purchased in lots of 50,000 and unused sleeves carry forward. Blue Ridge's $12,000 signing deposit applies $6,000 to each of its first two run invoices. Filling and inbound freight are paid on receipt. The 30 g of coffee in each can costs $0.456 at $15.20/kg. Total landed cost per can is $1.272 with Riverbend and $1.004 with Blue Ridge.
- **Sales and overhead.** Café and online cash arrives in the sale month. The 3% card fee covers both merchandise and shipping charged. Wholesale and grocery pay the following month. Artwork is paid in March 2027. Marketing is spread evenly over the first three sales months, then continues at $3,000 per month. Cold storage and the delivery role start in April.
- **Funding and payback.** Each month's cash budget pays setup and supplier bills first, then collects customer cash and settles operating costs. Peak funding is the largest deficit at either the pre-collection point or month-end. The Base / Riverbend month-end deficit alone peaks at $48,418. Operating break-even uses monthly incremental profit. Cash payback uses the first nonnegative cumulative month-end after setup.
- **Scope.** The forecast measures incremental, pre-tax, unfinanced cash. Existing corporate rent and general payroll stay with the ongoing business. Expired cans have zero recovery value. Procurement covers receipts through March 2030. Outstanding receivables, loose sleeves and finished inventory retain book value at that date, with cash recognized only as collected.

The **Data** sheet contains both monthly CSVs. Its trailing average of **3,724 kg roasted per month** gives the production schedule a comparison for the size of each coffee commitment. The live model starts from the November 2026 launch brief. [Launch brief](inputs/cold-brew-notes.md) · [Roastery cost history](data/costs-monthly.csv)

All six combinations passed the workbook checks. A separate daily stock calculation matched monthly sales, production, expiry, cash requirements and payback for each combination.
