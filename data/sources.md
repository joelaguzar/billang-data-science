# Data sources

## Meralco benchmark

Snapshot ID `meralco-200kwh-2026-01-to-11`. Retrieved and reconciled against the original documents on 26 November 2026, Philippines time. Each CSV row links its official monthly PDF. The [Meralco Rates Archive](https://www.meralco.com.ph/governance/regulatory/rates-archive) indexes them under Typical Consumption Level.

Use the billing month printed on the document. Find the second, per-kWh section, then the 200-kWh row under **For Non-Lifeline Customers**. Transcribe the total in the last column, in PHP/kWh, using all four printed decimals. The 11 amounts match the archived source audit, including an independent programmatic comparison against the text extracted from each PDF. The records cover Meralco's fixed 200-kWh example for January through November 2026.

The utility publishes typical bills at several usage levels. This snapshot describes one consistent tier and provides no household consumption observations. Project scenarios apply the per-kWh benchmark as a flat rate. The repository includes the small factual extract and cites the originals, which are subject to [Meralco website terms](https://www.meralco.com.ph/terms-conditions).

## Synthetic data

The worked request is `fixtures/two_periods.json`. Its cumulative readings and dates are fictional. Its September and October reference rates come from the snapshot. Periods are continuous over one hypothetical meter. Rates are applied for demonstration and do not establish tariff effective dates. The notebook builds all 320 synthetic comparisons from the declared cycle lengths and daily usage settings. It includes no student or landlord records.

## Context references

- United Nations. [SDG 12, Target 12.8](https://sdgs.un.org/goals/goal12).
- ASEAN Foundation and SAP. [ASEAN Data Science Explorers storyboard requirements](https://aseandse.org/data-analytics-storyboard-requirement/). Reference for the notebook’s data storytelling approach.
- Philippine Statistics Authority. [October 2026 Consumer Price Index release](https://psa.gov.ph/price-indices/cpi-ir/node/1684084413). Optional household-cost context.
- D. V. Vivar, Department of Energy. [2023 Household Energy Consumption Survey presentation](https://iea.blob.core.windows.net/assets/f0dca78d-a348-49e2-af4a-8213a41eef13/20250610_Philippines_IEAPresentationHECS_IEAWorkshop_final.pdf), 11 June 2025. Optional national household context.
