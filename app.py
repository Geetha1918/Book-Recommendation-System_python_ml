"""BookPulse: a SQL-first reader-commerce analytics and recommendation app."""
from pathlib import Path
import streamlit as st
from data_engine import build_warehouse, get_kpis, get_campaigns, get_segments, get_recommendations, get_search_recommendations, search_books, get_query_plan

st.set_page_config(page_title="BookPulse | Retail Intelligence", page_icon="📚", layout="wide")
ROOT = Path(__file__).parent

@st.cache_resource
def warehouse():
    return build_warehouse(ROOT / "data" / "bookpulse.duckdb", ROOT / "books.csv")

conn = warehouse()
st.title("BookPulse")
st.caption("SQL-first reader-commerce intelligence: find promotions that lift sales but leak margin.")
page = st.sidebar.radio("Workspace", ["Executive overview", "Promotion detective", "Customer segments", "Recommendations", "Query lab"])
st.sidebar.caption("Demo data is generated deterministically from the supplied book catalogue. No customer data is collected.")

if page == "Executive overview":
    for column, (label, value, delta) in zip(st.columns(4), get_kpis(conn)):
        column.metric(label, value, delta)
    st.subheader("Business question")
    st.info("Which promotion should the growth team stop, redesign, or scale based on incremental revenue and contribution margin?")
    st.subheader("Promotion health")
    st.dataframe(get_campaigns(conn), use_container_width=True, hide_index=True)
    st.caption("Decision rule: a campaign that produces revenue but negative contribution margin is a profit leak, not a winner.")

elif page == "Promotion detective":
    campaigns = get_campaigns(conn)
    selected = st.selectbox("Choose a campaign", campaigns["campaign"].tolist())
    row = campaigns[campaigns["campaign"] == selected].iloc[0]
    left, right = st.columns(2)
    left.metric("Campaign revenue", f"₹{row['revenue']:,.0f}")
    right.metric("Contribution margin", f"₹{row['contribution_margin']:,.0f}", f"{row['margin_pct']:.1f}%")
    if row["contribution_margin"] < 0:
        st.error(f"Recommendation: pause **{selected}**. It drives purchases but loses money after discount and acquisition cost.")
    else:
        st.success(f"Recommendation: keep **{selected}**, but monitor margin as discount depth changes.")
    st.dataframe(conn.execute("""
        SELECT b.title, COUNT(*) AS orders, ROUND(SUM(o.net_revenue), 2) AS revenue,
               ROUND(SUM(o.net_revenue - b.unit_cost), 2) AS contribution_margin
        FROM fact_orders o JOIN dim_books b USING(book_id) JOIN dim_campaigns c USING(campaign_id)
        WHERE c.campaign_name = ? GROUP BY b.title ORDER BY contribution_margin ASC LIMIT 12
    """, [selected]).df(), use_container_width=True, hide_index=True)

elif page == "Customer segments":
    st.subheader("RFM segments that need a business action")
    st.dataframe(get_segments(conn), use_container_width=True, hide_index=True)
    st.caption("RFM = recency, frequency, monetary value. The actions are intentionally human-readable, not just model labels.")

elif page == "Recommendations":
    st.subheader("Find your next book")
    st.write("Search by a book title, author, or genre. Choose one result to receive content-based recommendations.")
    query = st.text_input("Search the catalogue", placeholder="Try: Harry Potter, Orwell, or mystery")
    if query.strip():
        matches = search_books(conn, query)
        if matches.empty:
            st.warning("No matches found. Try a shorter title, author name, or genre.")
        else:
            labels = (matches["title"] + " — " + matches["author"] + " (" + matches["genre"] + ")").tolist()
            chosen_label = st.selectbox("Select a book", labels)
            selected_book_id = int(matches.iloc[labels.index(chosen_label)]["book_id"])
            st.subheader("Because you searched for this")
            st.dataframe(get_search_recommendations(conn, selected_book_id), use_container_width=True, hide_index=True)
    else:
        st.info("Enter a search to get personal recommendations. The customer-based demo remains below for analyst use.")
    with st.expander("Analyst demo: recommendations for an existing customer"):
        customers = conn.execute("SELECT customer_id FROM dim_customers ORDER BY customer_id LIMIT 200").df()["customer_id"].tolist()
        st.dataframe(get_recommendations(conn, st.selectbox("Demo customer", customers)), use_container_width=True, hide_index=True)

else:
    st.subheader("Query performance lab")
    st.write("Xeno values the ability to diagnose why a query slows down at scale. This page exposes the SQL and its query plan.")
    mode = st.radio("Compare", ["Baseline query", "Optimized query"], horizontal=True)
    sql, plan = get_query_plan(conn, optimized=mode == "Optimized query")
    st.code(sql, language="sql"); st.code(plan, language="text")
    if mode == "Optimized query":
        st.success("The optimized version aggregates once and joins the result, avoiding a repeated correlated subquery. In PostgreSQL, validate this with EXPLAIN ANALYZE and indexes on join/filter keys.")
    else:
        st.warning("This query repeats an aggregation for every customer. It is readable, but it does not scale well.")
