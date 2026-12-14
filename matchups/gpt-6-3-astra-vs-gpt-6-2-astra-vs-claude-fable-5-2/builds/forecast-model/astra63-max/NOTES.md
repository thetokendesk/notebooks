# Kestrine Cold Brew | April 2027 launch

**I’d start with Riverbend if the team can substantiate the online order forecast.** Its smaller minimum saves $29,483 in peak funding versus Blue Ridge under Base demand and avoids projected spoilage. Blue Ridge earns $37,304 more over three years, but 37,916 cans expire and its deposit ties up cash early. Both suppliers lose money in Low.

For Riverbend, plan for **about $66,000 of available cash** under Base if bills might come due before sales receipts. That covers the modeled $65,581 timing stress. The worst month-end deficit is $47,056 in January 2028. The Low case would require substantially more and would still be losing money at the end.

## Using the workbook

On **Summary**, use the yellow dropdowns in **B5** for Low, Base or High, **D5** for the co-packer and **F5** for grocery. **Case** follows the scenario, **Signed** includes the stores and **None** excludes them. Both quotes update against the same sales. The selected packer drives the rust line, headline numbers, Annual and Monthly.

Change the blue values on yellow in **Inputs**. Shared terms link to the middle column. **Sales** builds volumes, prices, invoices and collections. Each packer has its own production and payments sheet. **Checks** reconciles both. **Data** contains the historical source figures. A dash indicates zero. Dollar totals display rounded amounts.

## Scenario results at the supplied settings

These figures are a snapshot with Riverbend and grocery set to Case. The workbook recalculates when inputs change.

| Case | Cans sold | Revenue incl. shipping | Operating profit | Peak month-end need | First operating break-even | Cash payback | Mar 2030 cash |
| --- | ---: | ---: | ---: | ---: | --- | --- | ---: |
| Low | 142,982 | $455,490 | ($97,584) | $114,602 | Not reached | Not reached | ($114,602) |
| Base | 287,600 | $963,225 | $115,056 | $47,056 | Jul 2027 | Apr 2029 | $94,277 |
| High | 454,879 | $1,480,523 | $351,834 | $36,434 | Jul 2027 | Apr 2028 | $324,331 |

**Operating break-even** is the first selling month with nonnegative incremental operating profit. **Cash payback** starts when cash since setup is nonnegative and stays so through the forecast. Monthly rows 60–66 also show sustained monthly profitability, cumulative profit recovery, first cash recovery and both funding measures. Base cumulative profit first covers setup and operating losses in December 2028. The $20,779 difference between closing profit and cash represents receivables, prepaid coffee and unused packaging.

## What could change the decision

- **Online demand.** Base grows from 150 boxes at launch to 257 in March 2028 and 827 in March 2030. That final month’s product revenue is 144% of the recent average for the whole online shop, excluding subscriptions. Keeping other Base inputs fixed, 3% monthly growth pays back in January 2030. At 2%, closing cash is negative by $20,685. Test growth in Inputs E9.
- **Grocery contracts.** The three interested stores are unsigned. Turning on Signed adds 1,500 cans a month from July 2027. Under Base with Riverbend, payback moves to October 2028 and peak month-end need rises to $48,418.
- **Shelf life.** Blue Ridge’s first 25,000 cans include 8,881 that expire in July 2027 under Base. Confirm run dates, refrigerated capacity and any minimum remaining shelf life customers require before committing.

## Forecast choices

Tom and Maya’s November 2026 brief in `inputs/cold-brew-notes.md` supplies the Base demand, prices, supplier quotes and operating costs. Low and High are planning assumptions. The model covers Original only, with flat nominal US dollar prices and costs. It measures incremental results before tax, interest and financing. No additional equipment, overhead allocation, discounts, returns or decaf launch are assumed.

| Demand driver | Low | Base | High |
| --- | ---: | ---: | ---: |
| Café cans per day, May–September / other months | 28 / 14 | 40 / 20 | 50 / 25 |
| Launch boxes / monthly growth | 100 / 2% | 150 / 5% | 180 / 6% |
| Wholesale cans, launch to month six | 350 to 1,750 | 500 to 2,500 | 650 to 3,250 |
| Café cans replacing iced coffee | 45% | 30% | 15% |
| Grocery from month four | No | No | Yes |

- Café rates cover all three locations and use calendar days. Online orders compound from the original starting level and round to full boxes. Wholesale grows in equal steps and holds after month six. The 3% card fee includes online shipping.
- `data/sales-monthly.csv` and `data/costs-monthly.csv` provide the latest full year, November 2025 through October 2026. With no iced-coffee breakdown, the weighted café contribution after goods and card fees is the proxy for a displaced drink, $3.59. The model deducts this lost margin once. The quoted roasted cost gives $0.456 per can. Roast loss is already reflected in roasted coffee cost.
- February and March 2027 cover setup. Pay artwork in February. Spread launch marketing evenly over April–June, then switch to the ongoing budget. Staff and storage start in April. Retail receipts arrive at sale. Wholesale and grocery pay the next month by assumption. Inputs E53 allows same-month settlement.
- Assume one first-of-month run when usable inventory falls short. Fill the greater of the shortage and the quoted minimum. Sell oldest stock first, with demand spread evenly by day. The fill day counts toward 120 usable days. Expired stock has no recovery. Freight is spread across each run, and finished goods remain at cost until sold or discarded.
- Pay for coffee and complete 50,000-unit can and sleeve lots at booking, six weeks ahead for Blue Ridge or three for Riverbend. Carry unused sets forward. Pay fill and freight at delivery. Credit Blue Ridge’s $12,000 signing deposit equally on the first two invoices.
- April and May 2030 appear only to calculate purchases due before the March close. There is no forced liquidation. Production assumes orders can be scheduled on time without stockouts or manufacturing losses beyond expiry.

## Verification

I compared monthly profit and cash with a separate day-by-day inventory calculation for all 18 combinations of scenario, packer and grocery setting. April Base sales independently total 2,900 cans and $10,500 including shipping. Riverbend needs $19,148 before launch for artwork, the first 8,000 cans’ coffee and one packaging lot.

The standalone LibreOffice conversion in the guide could not start in this workspace. I used the supplied `preview` recalculation, scanned test copies for formula errors and inspected all nine final sheet previews. The workbook retains Excel formulas, cached results and automatic recalculation.
