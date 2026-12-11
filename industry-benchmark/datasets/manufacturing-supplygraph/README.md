# Manufacturing: SupplyGraph

Source: SupplyGraph (Wasi, Islam and Akib, 2024, arXiv 2401.15299), https://github.com/CIOL-SUST/SupplyGraph.
A real fast-moving consumer goods maker in Bangladesh: daily production, factory issue, distributor sales orders and
deliveries for 41 product codes, 1 January to 9 August 2023, plus which plants and storage locations hold each product.

Licence is unclear (LGPL-2.1 on the GitHub repo; CC BY-NC-SA 4.0 reported for the paper), so neither the raw files
nor the built database are committed. Run fetch.sh, then build.py.

The daily figures are totals per product, not split by plant, and carry no order ids, prices, stock counts or causes.
Questions: 11 answerable (A), 5 stand-in only (P), 20 the records cannot answer (N).
