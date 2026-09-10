# BookPulse — Reader-Commerce Intelligence

**BookPulse answers a problem revenue dashboards routinely miss:** which marketing campaigns create orders but destroy contribution margin?

It upgrades the original book recommendation project into a SQL-first analytics application. The app creates a reproducible reader-commerce warehouse from the book catalogue, investigates promotion profitability, segments customers, and generates hybrid book recommendations that can support repeat purchases.

## Why this project is different

- **Business outcome, not just a chart:** recommends whether to pause, redesign, or keep a campaign based on contribution margin.
- **SQL at realistic scale:** deterministic demo warehouse with 30,000 orders, 2,500 customers, a catalogue, and campaign-cost data.
- **Query-performance story:** Query Lab contrasts a correlated-subquery baseline with a pre-aggregation approach and shows its `EXPLAIN` plan.
- **ML used where it helps:** TF-IDF content similarity plus a customer purchase-genre signal creates repeat-purchase recommendations.
- **Search-to-recommend flow:** readers can search by title, author, or genre, select a book, and receive content-similar suggestions.
- **Hosted-app ready:** Streamlit, DuckDB, and no secrets required for the demo.

## Architecture

`books.csv → dim_books`  
`synthetic deterministic orders → fact_orders`  
`dim_customers + dim_campaigns + fact_orders → SQL metrics → Streamlit decisions`

## Run locally

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Push this repository to GitHub and deploy `app.py` with Streamlit Community Cloud. The database is created automatically on first run.

## Interview walkthrough

1. Ask: *which promotion looks successful by revenue but loses profit?*
2. Explain that SQL joins net revenue, book unit cost, and campaign acquisition cost to calculate contribution margin.
3. Open **Query lab**: repeated correlated aggregations can degrade at scale; aggregate once and join instead.
4. Open **Customer segments** and explain its action-oriented RFM result.
5. Explain that the recommender supports repeat purchase, not business decisions by itself.

## Important data note

The supplied book catalogue is real project data. Customers, campaigns, costs, orders, and currency amounts are **synthetic, deterministic demonstration data**. Do not claim these as real company results.

## Resume bullets (use only after deploying)

- Built and deployed **BookPulse**, a SQL-first reader-commerce analytics application that models a 30K-order warehouse and identifies promotion profit leaks using contribution-margin analysis.
- Designed customer RFM segmentation and hybrid TF-IDF recommendation workflows to translate purchase data into retention actions.
- Diagnosed a correlated SQL aggregation pattern with `EXPLAIN` and implemented a pre-aggregation-and-join alternative for more scalable query execution.
