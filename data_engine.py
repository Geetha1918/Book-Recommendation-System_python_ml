"""Deterministic demo warehouse and SQL queries for BookPulse."""
from pathlib import Path
import duckdb
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.neighbors import NearestNeighbors

def build_warehouse(db_path: Path, csv_path: Path):
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = duckdb.connect(str(db_path))
    has_orders = conn.execute("SELECT COUNT(*) FROM information_schema.tables WHERE table_name='fact_orders'").fetchone()[0]
    has_full_catalogue = has_orders and conn.execute("SELECT COUNT(*) FROM dim_books").fetchone()[0] > 1000
    if has_full_catalogue: return conn
    # Rebuild old local demo databases created before the full-catalogue upgrade.
    conn.execute("DROP TABLE IF EXISTS fact_orders; DROP TABLE IF EXISTS dim_campaigns; DROP TABLE IF EXISTS dim_customers; DROP TABLE IF EXISTS dim_books")
    books = pd.read_csv(csv_path, on_bad_lines="skip").rename(columns={"bookID": "book_id", "authors": "author", "average_rating": "rating", "  num_pages": "pages"})
    books = books[["book_id", "title", "author", "rating", "language_code", "pages", "ratings_count", "publisher"]].dropna(subset=["title"]).copy()
    books["genre"] = books["title"].str.extract(r"\(([^)]+)\)", expand=False).fillna("General Fiction").str.split().str[0]
    books["unit_cost"] = (3 + (books.index % 11) * 1.2).round(2); books["list_price"] = (books["unit_cost"] * 2.6).round(2)
    rng = np.random.default_rng(42)
    customers = pd.DataFrame({"customer_id": range(1, 2501), "city": rng.choice(["Delhi", "Bengaluru", "Mumbai", "Pune", "Hyderabad"], 2500), "signup_month": rng.integers(1, 13, 2500)})
    campaigns = pd.DataFrame({"campaign_id": [1,2,3,4], "campaign_name": ["New Reader 20%", "Weekend Flash 35%", "Mystery Club", "Win-back Email"], "acquisition_cost": [1.0, 7.0, 0.6, 0.9]})
    n = 30000; order_books = books.sample(n=n, replace=True, random_state=42).reset_index(drop=True); campaign_ids = rng.choice([1,2,3,4], n, p=[.30,.22,.28,.20])
    discount = np.select([campaign_ids==1, campaign_ids==2, campaign_ids==3, campaign_ids==4], [.20,.35,.12,.15])
    orders = pd.DataFrame({"order_id": range(1,n+1), "customer_id": rng.integers(1,2501,n), "book_id": order_books.book_id, "campaign_id": campaign_ids, "order_date": pd.Timestamp("2026-01-01") + pd.to_timedelta(rng.integers(0,240,n), unit="D"), "net_revenue": (order_books.list_price.to_numpy() * (1-discount)).round(2)})
    for name, frame in [("books_df",books),("customers_df",customers),("campaigns_df",campaigns),("orders_df",orders)]: conn.register(name, frame)
    conn.execute("CREATE TABLE dim_books AS SELECT * FROM books_df; CREATE TABLE dim_customers AS SELECT * FROM customers_df; CREATE TABLE dim_campaigns AS SELECT * FROM campaigns_df; CREATE TABLE fact_orders AS SELECT * FROM orders_df")
    return conn

def get_kpis(conn):
    revenue, orders, customers, margin = conn.execute("SELECT SUM(o.net_revenue), COUNT(*), COUNT(DISTINCT o.customer_id), SUM(o.net_revenue-b.unit_cost-c.acquisition_cost) FROM fact_orders o JOIN dim_books b USING(book_id) JOIN dim_campaigns c USING(campaign_id)").fetchone()
    return [("Net revenue", f"₹{revenue:,.0f}", "30K orders"), ("Contribution margin", f"₹{margin:,.0f}", f"{margin/revenue:.1%}"), ("Active customers", f"{customers:,}", "8-month window"), ("Average order value", f"₹{revenue/orders:,.2f}", "after discount")]

CAMPAIGN_SQL = """SELECT c.campaign_name AS campaign, ROUND(SUM(o.net_revenue),2) AS revenue, ROUND(SUM(o.net_revenue-b.unit_cost-c.acquisition_cost),2) AS contribution_margin, ROUND(100*SUM(o.net_revenue-b.unit_cost-c.acquisition_cost)/SUM(o.net_revenue),1) AS margin_pct FROM fact_orders o JOIN dim_books b USING(book_id) JOIN dim_campaigns c USING(campaign_id) GROUP BY c.campaign_name ORDER BY contribution_margin"""
def get_campaigns(conn): return conn.execute(CAMPAIGN_SQL).df()
def get_segments(conn): return conn.execute("""WITH rfm AS (SELECT customer_id, date_diff('day', MAX(order_date), DATE '2026-09-01') AS recency_days, COUNT(*) AS orders, SUM(net_revenue) AS spend FROM fact_orders GROUP BY customer_id) SELECT CASE WHEN recency_days < 45 AND orders >= 12 THEN 'Champions' WHEN recency_days > 120 THEN 'At risk' ELSE 'Potential loyalists' END AS segment, COUNT(*) AS customers, ROUND(AVG(spend),2) AS avg_spend, CASE WHEN recency_days > 120 THEN 'Send a low-cost personalised win-back' ELSE 'Recommend a relevant next read' END AS recommended_action FROM rfm GROUP BY 1,4 ORDER BY customers DESC""").df()
def get_recommendations(conn, customer_id):
    books = conn.execute("SELECT book_id, title, author, genre, rating FROM dim_books").df()
    purchased = conn.execute("SELECT DISTINCT b.book_id, b.genre FROM fact_orders o JOIN dim_books b USING(book_id) WHERE customer_id=?", [customer_id]).df()
    corpus = (books.title + " " + books.author + " " + books.genre).fillna("")
    matrix = TfidfVectorizer(stop_words="english").fit_transform(corpus)
    purchased_indices = books.index[books.book_id.isin(purchased.book_id)]
    if not len(purchased_indices): return books.sort_values("rating", ascending=False).head(10)[["title","author","genre","rating"]]
    profile = np.asarray(matrix[purchased_indices].mean(axis=0))
    model = NearestNeighbors(metric="cosine", algorithm="brute").fit(matrix)
    distances, indices = model.kneighbors(profile, n_neighbors=min(len(books), len(purchased_indices) + 10))
    results = books.iloc[indices[0]].copy()
    results["recommendation_score"] = 1 - distances[0]
    results = results[~results.book_id.isin(purchased.book_id)].head(10)
    return results[["title","author","genre","rating","recommendation_score"]].round(3)
def search_books(conn, query):
    """Return title, author, and genre matches without constructing SQL from user input."""
    term = f"%{query.strip().lower()}%"
    return conn.execute("""
        SELECT book_id, title, author, genre, rating FROM dim_books
        WHERE lower(title) LIKE ? OR lower(author) LIKE ? OR lower(genre) LIKE ?
        ORDER BY rating DESC, title LIMIT 25
    """, [term, term, term]).df()
def get_search_recommendations(conn, book_id):
    """Recommend ten similar books to a selected search result using KNN."""
    books = conn.execute("SELECT book_id, title, author, genre, rating FROM dim_books").df()
    corpus = (books.title + " " + books.author + " " + books.genre).fillna("")
    matrix = TfidfVectorizer(stop_words="english").fit_transform(corpus)
    selected_index = books.index[books.book_id == book_id]
    if selected_index.empty: return pd.DataFrame(columns=["title", "author", "genre", "rating", "similarity"])
    model = NearestNeighbors(metric="cosine", algorithm="brute").fit(matrix)
    distances, indices = model.kneighbors(matrix[selected_index[0]], n_neighbors=min(len(books), 11))
    results = books.iloc[indices[0]].copy()
    results["similarity"] = 1 - distances[0]
    results = results.query("book_id != @book_id").head(10)
    return results[["title", "author", "genre", "rating", "similarity"]].round(3)
def get_query_plan(conn, optimized=False):
    sql = """WITH customer_spend AS (SELECT customer_id, SUM(net_revenue) AS spend FROM fact_orders GROUP BY customer_id) SELECT c.customer_id, s.spend FROM dim_customers c JOIN customer_spend s USING(customer_id) WHERE s.spend > 100""" if optimized else """SELECT c.customer_id, (SELECT SUM(o.net_revenue) FROM fact_orders o WHERE o.customer_id=c.customer_id) AS spend FROM dim_customers c WHERE (SELECT SUM(o.net_revenue) FROM fact_orders o WHERE o.customer_id=c.customer_id) > 100"""
    return sql, conn.execute("EXPLAIN " + sql).fetchone()[1]
