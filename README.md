# Catering supply chain performance

Why is spend above budget, which suppliers need attention, and where do sites pay different prices for the same item? This project analyses 12,000 purchase lines across 12 sites.

> **All data here is synthetic.** The scripts generate it, so the results show the method, not facts about any company. This is an independent portfolio project with no link to any airline or service provider.

## Results

<!-- RESULTS:START -->
| Question | Result on the synthetic data |
|---|---|
| Is spend on budget? | $38.1M against $34.7M (+9.9%): price adds $3.01M and volume adds $0.44M |
| How reliable are deliveries? | 89.2% of order lines arrive on time and in full |
| How much is bought outside contracts? | 17.3% of spend |
| Which suppliers need a review? | 9 of 32, covering 29% of spend |
| What could aligned prices save? | $0.55M a year, assuming half of the gap to the median price is recovered |
| Which category emits the most? | Meat & poultry: 29% of estimated emissions from 13% of spend |
<!-- RESULTS:END -->

![Budget variance](reports/budget_variance.png)

![Supplier map](reports/supplier_map.png)

![Price alignment](reports/price_alignment.png)

**Recommendation from this dataset:** act on price before volume. Move off-contract purchases onto contracts, then renegotiate the items with the widest price gaps between sites.

## Method

1. **Budget variance.** SQL splits each difference into a price effect and a volume effect. The two always add up to the total.
2. **Supplier score.** On-time-in-full delivery 40%, quality 30%, contract use 15%, valid audit 15%. The weights can be edited in the workbook.
3. **Review rule.** A score below 50, or an expired audit at a supplier with more than 25% of its category.
4. **Price alignment.** Compares each site with the median price for the same item and assumes half of the gap can be recovered.
5. **Emissions.** A spend-based estimate by category.

## Run it

```bash
pip install -r requirements.txt
python run.py          # rebuilds data, charts, reports and the results table above
python -m pytest       # runs the checks
```

## Files

| Path | Content |
|---|---|
| `sql/` | Budget variance, supplier performance and emissions queries |
| `src/analysis.py` | Supplier scoring and price alignment |
| `reports/supplier_scorecard.xlsx` | Scorecard with live formulas and editable weights |
| `reports/price_gap_top25.csv` | The 25 largest price gaps |

## Limits

- Emission factors are illustrative placeholders. Use a recognised source before any reporting.
- A price gap can have a valid reason, such as freight, taxes or specification. Check before negotiating.
- Off-contract and price-alignment savings overlap, so they should not be added together.
- The 50% recovery rate is an assumption, set at the top of `run.py`.

## Author

Luiz Cesar Costa Raymundo, economist. [LinkedIn](https://www.linkedin.com/in/luiz-cesar-399367a7)
