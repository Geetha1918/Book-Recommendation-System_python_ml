import streamlit as st
import pandas as pd
import random
import os

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Folio · Book Recommendations",
    page_icon="📖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS ────────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,300;0,400;0,600;0,700;1,300;1,400;1,600&family=Cinzel:wght@400;600;700&family=IBM+Plex+Mono:wght@300;400;500&display=swap');

:root {
  --bg:        #0D0B08;
  --surface:   #141210;
  --card:      #1A1713;
  --border:    #2C2620;
  --gold:      #D4A843;
  --gold-dim:  #8A6B28;
  --rust:      #C4522A;
  --cream:     #F0E6D3;
  --muted:     #7A6A58;
}

*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
html, body { background-color: var(--bg) !important; }

.stApp,
[data-testid="stAppViewContainer"],
[data-testid="stHeader"],
.main,
section.main,
.block-container {
  background-color: var(--bg) !important;
}

[data-testid="stHeader"] { display: none !important; }
#MainMenu, footer { visibility: hidden; }

html, body, p, span, div, label, h1, h2, h3, h4, h5, h6,
[class*="st-"], .stMarkdown, .stText {
  font-family: 'IBM Plex Mono', monospace;
  color: var(--cream);
}

.block-container {
  padding: 2rem 2.5rem 4rem !important;
  max-width: 1400px !important;
}

/* ── SIDEBAR ── */
[data-testid="stSidebar"] {
  background-color: var(--surface) !important;
  border-right: 1px solid var(--border) !important;
  min-width: 280px !important;
}
[data-testid="stSidebar"] > div {
  background-color: var(--surface) !important;
}
[data-testid="stSidebar"] * {
  color: var(--cream) !important;
  font-family: 'IBM Plex Mono', monospace !important;
}
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
  font-family: 'Cinzel', serif !important;
  color: var(--gold) !important;
}
[data-testid="stSidebar"] .stSelectbox > div > div,
[data-testid="stSidebar"] .stMultiSelect > div > div {
  background-color: var(--card) !important;
  border: 1px solid var(--border) !important;
  color: var(--cream) !important;
}
[data-testid="stSidebar"] hr { border-color: var(--border) !important; }

/* ── MAIN SELECTBOX ── */
.stSelectbox > div > div {
  background-color: var(--card) !important;
  border: 1px solid var(--border) !important;
  border-radius: 6px !important;
  color: var(--cream) !important;
  font-family: 'IBM Plex Mono', monospace !important;
}
.stSelectbox > div > div:focus-within {
  border-color: var(--gold) !important;
  box-shadow: 0 0 0 2px rgba(212,168,67,0.15) !important;
}
.stSelectbox label {
  color: var(--muted) !important;
  font-size: 0.7rem !important;
  letter-spacing: 0.15em !important;
  text-transform: uppercase !important;
}

/* ── BUTTON ── */
.stButton > button {
  background: transparent !important;
  color: var(--gold) !important;
  border: 1px solid var(--gold) !important;
  border-radius: 3px !important;
  font-family: 'Cinzel', serif !important;
  font-size: 0.75rem !important;
  letter-spacing: 0.2em !important;
  padding: 0.7rem 2rem !important;
  transition: all 0.3s ease !important;
}
.stButton > button:hover {
  background: var(--gold) !important;
  color: var(--bg) !important;
  box-shadow: 0 0 20px rgba(212,168,67,0.3) !important;
}

.stSpinner > div { border-top-color: var(--gold) !important; }
</style>
""", unsafe_allow_html=True)

# ── CONSTANTS ──────────────────────────────────────────────────────────────────
ACCENTS = ["#D4A843", "#C4522A", "#4A7A5C", "#5A6B9A", "#8A4A7A", "#7A8A3A"]

GENRE_ICONS = {
    "Classic Fiction": "📜", "Dystopian": "🌑", "Magical Realism": "✨",
    "Romance": "🌹", "Science Fiction": "🚀", "Gothic Fiction": "🕯️",
    "Philosophical Fiction": "🧠", "Psychology": "🔮", "Philosophy": "⚗️",
    "Post-Apocalyptic": "💀", "Historical Fiction": "🏛️", "Mystery": "🔍",
    "General": "📖",
}

SAMPLE_BOOKS = [
    {"title": "To Kill a Mockingbird",        "author": "Harper Lee",             "genre": "Classic Fiction",       "rating": 4.8, "year": 1960, "pages": 281,  "description": "A powerful story of racial injustice and moral growth in the American South."},
    {"title": "1984",                          "author": "George Orwell",          "genre": "Dystopian",             "rating": 4.7, "year": 1949, "pages": 328,  "description": "A chilling vision of a totalitarian society under constant surveillance."},
    {"title": "The Great Gatsby",              "author": "F. Scott Fitzgerald",    "genre": "Classic Fiction",       "rating": 4.5, "year": 1925, "pages": 180,  "description": "The tragic pursuit of the American Dream in the Roaring Twenties."},
    {"title": "One Hundred Years of Solitude", "author": "Gabriel García Márquez", "genre": "Magical Realism",       "rating": 4.7, "year": 1967, "pages": 417,  "description": "Seven generations of the Buendía family in the mythical town of Macondo."},
    {"title": "Brave New World",               "author": "Aldous Huxley",          "genre": "Dystopian",             "rating": 4.6, "year": 1932, "pages": 311,  "description": "A future world of pleasure and conformity where freedom has been engineered away."},
    {"title": "The Catcher in the Rye",        "author": "J.D. Salinger",          "genre": "Classic Fiction",       "rating": 4.3, "year": 1951, "pages": 277,  "description": "Holden Caulfield's disenchanted wandering through New York City."},
    {"title": "Pride and Prejudice",           "author": "Jane Austen",            "genre": "Romance",               "rating": 4.7, "year": 1813, "pages": 432,  "description": "Elizabeth Bennet navigates love, class, and wit in Regency England."},
    {"title": "Crime and Punishment",          "author": "Fyodor Dostoevsky",      "genre": "Philosophical Fiction", "rating": 4.6, "year": 1866, "pages": 545,  "description": "A student commits murder and wrestles with guilt, morality, and redemption."},
    {"title": "The Alchemist",                 "author": "Paulo Coelho",           "genre": "Philosophy",            "rating": 4.5, "year": 1988, "pages": 208,  "description": "A shepherd boy's journey to find his Personal Legend."},
    {"title": "Dune",                          "author": "Frank Herbert",          "genre": "Science Fiction",       "rating": 4.8, "year": 1965, "pages": 688,  "description": "A young nobleman navigates treachery and destiny on a desert planet."},
    {"title": "Wuthering Heights",             "author": "Emily Brontë",           "genre": "Gothic Fiction",        "rating": 4.4, "year": 1847, "pages": 342,  "description": "A wild, passionate love story set on the Yorkshire moors."},
    {"title": "The Brothers Karamazov",        "author": "Fyodor Dostoevsky",      "genre": "Philosophical Fiction", "rating": 4.7, "year": 1880, "pages": 796,  "description": "Faith, doubt, and morality through the story of three brothers."},
    {"title": "Anna Karenina",                 "author": "Leo Tolstoy",            "genre": "Classic Fiction",       "rating": 4.6, "year": 1878, "pages": 864,  "description": "A married aristocrat's affair leads to tragedy in Imperial Russia."},
    {"title": "Fahrenheit 451",                "author": "Ray Bradbury",           "genre": "Dystopian",             "rating": 4.5, "year": 1953, "pages": 249,  "description": "A fireman tasked with burning books begins to question his world."},
    {"title": "The Picture of Dorian Gray",    "author": "Oscar Wilde",            "genre": "Gothic Fiction",        "rating": 4.5, "year": 1890, "pages": 254,  "description": "A beautiful man remains young while his portrait ages and decays."},
    {"title": "Beloved",                       "author": "Toni Morrison",          "genre": "Historical Fiction",    "rating": 4.4, "year": 1987, "pages": 321,  "description": "A former enslaved woman is haunted by the ghost of her dead daughter."},
    {"title": "Slaughterhouse-Five",           "author": "Kurt Vonnegut",          "genre": "Science Fiction",       "rating": 4.6, "year": 1969, "pages": 275,  "description": "Billy Pilgrim becomes unstuck in time after surviving the Dresden bombing."},
    {"title": "The Road",                      "author": "Cormac McCarthy",        "genre": "Post-Apocalyptic",      "rating": 4.4, "year": 2006, "pages": 287,  "description": "A father and son journey through a devastated America carrying the fire of hope."},
    {"title": "Never Let Me Go",               "author": "Kazuo Ishiguro",         "genre": "Dystopian",             "rating": 4.3, "year": 2005, "pages": 288,  "description": "Students at an English boarding school slowly uncover their grim purpose."},
    {"title": "Middlemarch",                   "author": "George Eliot",           "genre": "Classic Fiction",       "rating": 4.6, "year": 1871, "pages": 904,  "description": "Idealism, marriage, and reform in a fictional English Midlands town."},
    {"title": "The Name of the Rose",          "author": "Umberto Eco",            "genre": "Mystery",               "rating": 4.4, "year": 1980, "pages": 502,  "description": "A monk investigates murders in a medieval Italian monastery."},
    {"title": "The Stranger",                  "author": "Albert Camus",           "genre": "Philosophical Fiction", "rating": 4.4, "year": 1942, "pages": 123,  "description": "An indifferent Frenchman in Algeria commits a senseless act of violence."},
    {"title": "Invisible Man",                 "author": "Ralph Ellison",          "genre": "Classic Fiction",       "rating": 4.4, "year": 1952, "pages": 581,  "description": "An unnamed Black man navigates racial injustice and identity in America."},
    {"title": "The Trial",                     "author": "Franz Kafka",            "genre": "Philosophical Fiction", "rating": 4.3, "year": 1925, "pages": 255,  "description": "A man is arrested and prosecuted by a remote, inaccessible authority."},
    {"title": "Lolita",                        "author": "Vladimir Nabokov",       "genre": "Classic Fiction",       "rating": 4.2, "year": 1955, "pages": 317,  "description": "A darkly lyrical, morally complex confession from an unreliable narrator."},
]

# ── LOAD DATA ──────────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    if os.path.exists("books.csv"):
        try:
            df = pd.read_csv("books.csv", on_bad_lines="skip")
            df.columns = [c.lower().strip() for c in df.columns]
            if "title" not in df.columns:
                raise ValueError
            for col, default in [("author","Unknown"),("genre","General"),("rating",4.0),("year",""),("pages",""),("description","")]:
                if col not in df.columns:
                    df[col] = default
            return df[["title","author","genre","rating","year","pages","description"]].dropna(subset=["title"])
        except Exception:
            pass
    return pd.DataFrame(SAMPLE_BOOKS)

df = load_data()
genres_all = sorted(df["genre"].dropna().unique().tolist())

# ── SIDEBAR ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="padding:1rem 0 0.5rem;">
      <div style="font-family:'Cinzel',serif;font-size:1.4rem;color:#D4A843;letter-spacing:0.1em;">FOLIO</div>
      <div style="font-family:'IBM Plex Mono',monospace;font-size:0.62rem;color:#7A6A58;letter-spacing:0.18em;margin-top:2px;">READING COMPASS</div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("---")

    st.markdown('<div style="font-size:0.65rem;letter-spacing:0.18em;color:#7A6A58;margin-bottom:6px;">▸ FILTER BY GENRE</div>', unsafe_allow_html=True)
    genre_filter = st.selectbox("Genre", ["All Genres"] + genres_all, label_visibility="collapsed")

    st.markdown('<div style="font-size:0.65rem;letter-spacing:0.18em;color:#7A6A58;margin:14px 0 6px;">▸ MIN RATING</div>', unsafe_allow_html=True)
    min_rating = st.slider("Min Rating", 1.0, 5.0, 4.0, 0.1, label_visibility="collapsed")

    st.markdown('<div style="font-size:0.65rem;letter-spacing:0.18em;color:#7A6A58;margin:14px 0 6px;">▸ RECOMMENDATIONS</div>', unsafe_allow_html=True)
    num_recs = st.slider("Num Recs", 3, 9, 6, 3, label_visibility="collapsed")

    st.markdown("---")
    st.markdown('<div style="font-size:0.65rem;letter-spacing:0.18em;color:#7A6A58;margin-bottom:10px;">▸ DISCOVERY METHOD</div>', unsafe_allow_html=True)
    method = st.radio(
        "Method",
        ["✦ Genre Match", "⟳ Random Discovery", "◈ AI-Powered", "★ Top Rated"],
        label_visibility="collapsed",
    )

    st.markdown("---")
    st.markdown('<div style="font-size:0.65rem;letter-spacing:0.18em;color:#7A6A58;margin-bottom:10px;">▸ SORT RESULTS BY</div>', unsafe_allow_html=True)
    sort_by = st.radio(
        "Sort",
        ["Rating ↓", "Year ↓", "Year ↑", "Title A–Z"],
        label_visibility="collapsed",
    )

    st.markdown("---")
    st.markdown("""
    <div style="font-family:'Cormorant Garamond',serif;font-style:italic;font-size:0.88rem;color:#5A4A38;line-height:1.7;padding:0.5rem 0;">
      "Not all those who wander are lost."
      <div style="font-family:'IBM Plex Mono',monospace;font-style:normal;font-size:0.6rem;color:#4A3A2A;margin-top:6px;letter-spacing:0.1em;">— J.R.R. Tolkien</div>
    </div>
    """, unsafe_allow_html=True)

# ── HEADER ─────────────────────────────────────────────────────────────────────
st.markdown("""
<div style="display:flex;align-items:flex-end;justify-content:space-between;border-bottom:1px solid #2C2620;padding-bottom:1.2rem;margin-bottom:2rem;">
  <div>
    <div style="font-family:'Cinzel',serif;font-size:3rem;font-weight:700;color:#D4A843;letter-spacing:0.05em;line-height:1;">Folio</div>
    <div style="font-family:'Cormorant Garamond',serif;font-style:italic;font-size:1rem;color:#7A6A58;margin-top:4px;">A curated book recommendation experience</div>
  </div>
  <div style="text-align:right;">
    <div style="font-family:'IBM Plex Mono',monospace;font-size:0.62rem;color:#D4A843;letter-spacing:0.2em;">VOL. II &nbsp;·&nbsp; DARK EDITION</div>
  </div>
</div>
""", unsafe_allow_html=True)

# ── FILTER ─────────────────────────────────────────────────────────────────────
filtered_df = df.copy()
if genre_filter != "All Genres":
    filtered_df = filtered_df[filtered_df["genre"] == genre_filter]
filtered_df = filtered_df[filtered_df["rating"] >= min_rating]

total       = len(df)
f_count     = len(filtered_df)
avg_rating  = round(filtered_df["rating"].mean(), 2) if not filtered_df.empty else 0
genre_count = df["genre"].nunique()
top_genre   = df["genre"].value_counts().idxmax() if not df.empty else "—"

# ── STATS STRIP ────────────────────────────────────────────────────────────────
st.markdown(f"""
<div style="display:grid;grid-template-columns:repeat(5,1fr);gap:1px;background:#2C2620;border:1px solid #2C2620;border-radius:8px;overflow:hidden;margin-bottom:2rem;">
  <div style="background:#141210;padding:1rem 1.2rem;text-align:center;">
    <div style="font-family:'Cinzel',serif;font-size:1.6rem;color:#D4A843;">{total}</div>
    <div style="font-family:'IBM Plex Mono',monospace;font-size:0.58rem;color:#7A6A58;letter-spacing:0.15em;margin-top:4px;">TOTAL BOOKS</div>
  </div>
  <div style="background:#141210;padding:1rem 1.2rem;text-align:center;">
    <div style="font-family:'Cinzel',serif;font-size:1.6rem;color:#C4522A;">{f_count}</div>
    <div style="font-family:'IBM Plex Mono',monospace;font-size:0.58rem;color:#7A6A58;letter-spacing:0.15em;margin-top:4px;">IN SELECTION</div>
  </div>
  <div style="background:#141210;padding:1rem 1.2rem;text-align:center;">
    <div style="font-family:'Cinzel',serif;font-size:1.6rem;color:#D4A843;">{avg_rating}★</div>
    <div style="font-family:'IBM Plex Mono',monospace;font-size:0.58rem;color:#7A6A58;letter-spacing:0.15em;margin-top:4px;">AVG RATING</div>
  </div>
  <div style="background:#141210;padding:1rem 1.2rem;text-align:center;">
    <div style="font-family:'Cinzel',serif;font-size:1.6rem;color:#4A7A5C;">{genre_count}</div>
    <div style="font-family:'IBM Plex Mono',monospace;font-size:0.58rem;color:#7A6A58;letter-spacing:0.15em;margin-top:4px;">GENRES</div>
  </div>
  <div style="background:#141210;padding:1rem 1.4rem;text-align:center;">
    <div style="font-family:'Cormorant Garamond',serif;font-size:0.95rem;color:#D4A843;font-style:italic;">{top_genre}</div>
    <div style="font-family:'IBM Plex Mono',monospace;font-size:0.58rem;color:#7A6A58;letter-spacing:0.15em;margin-top:4px;">TOP GENRE</div>
  </div>
</div>
""", unsafe_allow_html=True)

# ── TWO-COLUMN LAYOUT ──────────────────────────────────────────────────────────
col_sel, col_prev = st.columns([1, 1], gap="large")

with col_sel:
    st.markdown('<div style="font-family:\'IBM Plex Mono\',monospace;font-size:0.65rem;letter-spacing:0.2em;color:#D4A843;margin-bottom:8px;">▸ CHOOSE YOUR BOOK</div>', unsafe_allow_html=True)

    book_options = sorted(filtered_df["title"].dropna().unique().tolist())
    if not book_options:
        st.warning("No books match current filters. Showing all.")
        book_options = sorted(df["title"].dropna().unique().tolist())

    selected_title = st.selectbox("Book", book_options, label_visibility="collapsed")

    st.markdown('<div style="font-family:\'IBM Plex Mono\',monospace;font-size:0.65rem;letter-spacing:0.15em;color:#7A6A58;margin:1.2rem 0 0.6rem;">▸ BROWSE BY GENRE</div>', unsafe_allow_html=True)
    genre_cols = st.columns(3)
    for gi, g in enumerate(genres_all[:9]):
        icon = GENRE_ICONS.get(g, "📖")
        count = len(df[df["genre"] == g])
        with genre_cols[gi % 3]:
            st.markdown(f"""
            <div style="background:#1A1713;border:1px solid #2C2620;border-radius:4px;padding:6px 8px;margin-bottom:6px;">
              <span style="font-size:0.75rem;">{icon}</span>
              <span style="font-family:'IBM Plex Mono',monospace;font-size:0.58rem;color:#9A8A78;margin-left:4px;">{g[:11]}</span>
              <span style="font-family:'IBM Plex Mono',monospace;font-size:0.52rem;color:#5A4A38;display:block;margin-top:2px;">({count} books)</span>
            </div>
            """, unsafe_allow_html=True)

with col_prev:
    sel_row = df[df["title"] == selected_title].iloc[0] if selected_title in df["title"].values else None
    if sel_row is not None:
        rating_val = float(sel_row["rating"])
        filled     = int(round(rating_val))
        stars_f    = "★" * filled
        stars_e    = "☆" * (5 - filled)
        year_str   = f"{int(sel_row['year'])}" if str(sel_row.get("year","")).strip() not in ["","nan"] else "Timeless"
        pages_str  = f"{int(sel_row['pages'])} pp" if str(sel_row.get("pages","")).strip() not in ["","nan","0"] else ""
        gicon      = GENRE_ICONS.get(sel_row["genre"], "📖")
        desc       = str(sel_row.get("description","") or "")

        st.markdown(f"""
        <div style="background:#141210;border:1px solid #2C2620;border-left:3px solid #D4A843;border-radius:8px;padding:1.6rem 1.8rem;min-height:320px;">
          <div style="font-family:'IBM Plex Mono',monospace;font-size:0.6rem;letter-spacing:0.2em;color:#D4A843;margin-bottom:1rem;">◈ CURRENTLY SELECTED</div>
          <div style="font-family:'IBM Plex Mono',monospace;font-size:0.6rem;color:#5A6B9A;letter-spacing:0.12em;margin-bottom:6px;">{gicon} {sel_row['genre'].upper()}</div>
          <div style="font-family:'Cormorant Garamond',serif;font-size:1.7rem;font-weight:600;color:#F0E6D3;line-height:1.3;margin-bottom:0.5rem;">{sel_row['title']}</div>
          <div style="font-family:'Cormorant Garamond',serif;font-style:italic;font-size:1rem;color:#7A6A58;margin-bottom:1rem;">by {sel_row['author']}</div>
          <div style="display:flex;gap:1rem;flex-wrap:wrap;margin-bottom:1rem;">
            <span style="font-family:'IBM Plex Mono',monospace;font-size:0.62rem;color:#D4A843;">{stars_f}<span style="opacity:0.2">{stars_e}</span> {rating_val}</span>
            <span style="font-family:'IBM Plex Mono',monospace;font-size:0.62rem;color:#5A4A38;">📅 {year_str}</span>
            {"<span style='font-family:IBM Plex Mono,monospace;font-size:0.62rem;color:#5A4A38;'>📄 " + pages_str + "</span>" if pages_str else ""}
          </div>
          {"<div style='font-family:Cormorant Garamond,serif;font-style:italic;font-size:0.92rem;color:#5A4A38;line-height:1.6;border-top:1px solid #2C2620;padding-top:0.8rem;'>" + desc + "</div>" if desc else ""}
        </div>
        """, unsafe_allow_html=True)

# ── DISCOVER BUTTON ────────────────────────────────────────────────────────────
st.markdown("<br>", unsafe_allow_html=True)
col_btn, _ = st.columns([1, 4])
with col_btn:
    clicked = st.button("✦  DISCOVER BOOKS")

# ── RECOMMENDATIONS ────────────────────────────────────────────────────────────
if clicked:
    pool = filtered_df[filtered_df["title"] != selected_title].copy()
    if pool.empty:
        pool = df[df["title"] != selected_title].copy()

    method_clean = method.split(" ", 1)[1].strip() if " " in method else method

    if method_clean == "Genre Match" and sel_row is not None:
        same  = pool[pool["genre"] == sel_row["genre"]]
        other = pool[pool["genre"] != sel_row["genre"]]
        recs  = pd.concat([same, other]).head(num_recs)
    elif method_clean == "Random Discovery":
        recs = pool.sample(min(num_recs, len(pool)))
    elif method_clean == "Top Rated":
        recs = pool.sort_values("rating", ascending=False).head(num_recs)
    else:
        recs = pool.sort_values("rating", ascending=False).head(num_recs)

    if sort_by == "Rating ↓":
        recs = recs.sort_values("rating", ascending=False)
    elif sort_by == "Year ↓":
        recs = recs.sort_values("year", ascending=False)
    elif sort_by == "Year ↑":
        recs = recs.sort_values("year", ascending=True)
    elif sort_by == "Title A–Z":
        recs = recs.sort_values("title", ascending=True)

    recs = recs.reset_index(drop=True)

    st.markdown("""
    <div style="display:flex;align-items:center;gap:1rem;margin:2rem 0 1.5rem;">
      <div style="flex:1;height:1px;background:#2C2620;"></div>
      <div style="font-family:'IBM Plex Mono',monospace;font-size:0.65rem;letter-spacing:0.25em;color:#D4A843;">◈ RECOMMENDED FOR YOU ◈</div>
      <div style="flex:1;height:1px;background:#2C2620;"></div>
    </div>
    """, unsafe_allow_html=True)

    cols_per_row = 3
    for row_start in range(0, len(recs), cols_per_row):
        cols = st.columns(cols_per_row, gap="medium")
        for ci, col in enumerate(cols):
            i = row_start + ci
            if i >= len(recs):
                break
            book   = recs.iloc[i]
            accent = ACCENTS[i % len(ACCENTS)]
            r_val  = float(book["rating"])
            filled = int(round(r_val))
            stars  = "★" * filled + '<span style="opacity:0.2">★</span>' * (5 - filled)
            yr     = f"{int(book['year'])}" if str(book.get("year","")).strip() not in ["","nan"] else "Classic"
            pg     = f"{int(book['pages'])} pp" if str(book.get("pages","")).strip() not in ["","nan","0"] else ""
            raw_d  = str(book.get("description","") or "")
            desc   = raw_d[:120] + ("…" if len(raw_d) > 120 else "")
            gicon  = GENRE_ICONS.get(book["genre"], "📖")

            with col:
                st.markdown(f"""
                <div style="background:#141210;border:1px solid #2C2620;border-top:2px solid {accent};border-radius:8px;padding:1.3rem;margin-bottom:1rem;">
                  <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.8rem;">
                    <div style="font-family:'IBM Plex Mono',monospace;font-size:0.58rem;color:#5A4A38;letter-spacing:0.15em;">No. {i+1:02d}</div>
                    <div style="font-size:0.9rem;">{gicon}</div>
                  </div>
                  <div style="font-family:'Cormorant Garamond',serif;font-size:1.1rem;font-weight:600;color:#F0E6D3;line-height:1.4;margin-bottom:0.4rem;">{book['title']}</div>
                  <div style="font-family:'Cormorant Garamond',serif;font-style:italic;font-size:0.85rem;color:#7A6A58;margin-bottom:0.8rem;">by {book['author']}</div>
                  <div style="font-family:'IBM Plex Mono',monospace;font-size:0.65rem;color:{accent};margin-bottom:0.7rem;">{stars} {r_val}</div>
                  <div style="display:flex;gap:5px;flex-wrap:wrap;margin-bottom:0.8rem;">
                    <span style="font-family:'IBM Plex Mono',monospace;font-size:0.55rem;background:#1A1713;border:1px solid #2C2620;color:#9A8A78;padding:2px 7px;border-radius:2px;">{book['genre']}</span>
                    <span style="font-family:'IBM Plex Mono',monospace;font-size:0.55rem;background:#1A1713;border:1px solid #2C2620;color:#9A8A78;padding:2px 7px;border-radius:2px;">{yr}</span>
                    {f'<span style="font-family:IBM Plex Mono,monospace;font-size:0.55rem;background:#1A1713;border:1px solid #2C2620;color:#9A8A78;padding:2px 7px;border-radius:2px;">{pg}</span>' if pg else ""}
                  </div>
                  {"<div style='font-family:Cormorant Garamond,serif;font-style:italic;font-size:0.8rem;color:#4A3A2A;line-height:1.5;border-top:1px solid #2C2620;padding-top:0.6rem;'>"+desc+"</div>" if desc else ""}
                </div>
                """, unsafe_allow_html=True)

    # ── AI INSIGHT ─────────────────────────────────────────────────────────────
    if method_clean == "AI-Powered":
        st.markdown("""
        <div style="display:flex;align-items:center;gap:1rem;margin:2rem 0 1.5rem;">
          <div style="flex:1;height:1px;background:#2C2620;"></div>
          <div style="font-family:'IBM Plex Mono',monospace;font-size:0.65rem;letter-spacing:0.25em;color:#5A6B9A;">◈ AI LITERARY CURATOR ◈</div>
          <div style="flex:1;height:1px;background:#2C2620;"></div>
        </div>
        """, unsafe_allow_html=True)

        with st.spinner("Consulting the literary oracle…"):
            try:
                import anthropic
                client = anthropic.Anthropic()
                rec_titles = ", ".join(recs["title"].tolist())
                author_name = sel_row['author'] if sel_row is not None else 'Unknown'
                prompt = (
                    f"I just read '{selected_title}' by {author_name}. "
                    f"A recommendation engine suggested these books: {rec_titles}. "
                    "In 3 elegant sentences, explain what connects these books thematically "
                    "to my choice and why a reader who loved the original would enjoy them. "
                    "Write in a warm, literary, independent-bookshop-curator tone. Be specific and insightful."
                )
                message = client.messages.create(
                    model="claude-sonnet-4-20250514",
                    max_tokens=350,
                    messages=[{"role": "user", "content": prompt}],
                )
                insight = message.content[0].text
                st.markdown(f"""
                <div style="background:#0F0F14;border:1px solid #2A2A40;border-left:3px solid #5A6B9A;border-radius:8px;padding:1.5rem 1.8rem;margin-top:1rem;">
                  <div style="font-family:'IBM Plex Mono',monospace;font-size:0.6rem;letter-spacing:0.2em;color:#5A6B9A;margin-bottom:0.8rem;">◈ LITERARY INSIGHT</div>
                  <div style="font-family:'Cormorant Garamond',serif;font-style:italic;font-size:1.05rem;color:#C0B0A0;line-height:1.8;">{insight}</div>
                </div>
                """, unsafe_allow_html=True)
            except Exception:
                st.markdown("""
                <div style="background:#140F0A;border:1px solid #3A2A1A;border-radius:8px;padding:1.2rem 1.5rem;">
                  <div style="font-family:'IBM Plex Mono',monospace;font-size:0.65rem;color:#C4522A;">Set ANTHROPIC_API_KEY to enable AI insights.</div>
                </div>
                """, unsafe_allow_html=True)

    # ── SESSION STATS ──────────────────────────────────────────────────────────
    def safe_pages(x):
        try:
            v = int(x)
            return v if v > 0 else 0
        except:
            return 0

    total_pages = recs["pages"].apply(safe_pages).sum()
    year_vals   = recs["year"].apply(lambda x: int(x) if str(x).strip() not in ["","nan"] else 0)
    avg_year    = int(year_vals[year_vals > 0].mean()) if year_vals[year_vals > 0].any() else "—"
    genres_rec  = recs["genre"].nunique()

    st.markdown(f"""
    <div style="display:grid;grid-template-columns:repeat(3,1fr);gap:1px;background:#2C2620;border:1px solid #2C2620;border-radius:8px;overflow:hidden;margin-top:2rem;">
      <div style="background:#141210;padding:1rem 1.4rem;text-align:center;">
        <div style="font-family:'Cinzel',serif;font-size:1.3rem;color:#D4A843;">{len(recs)}</div>
        <div style="font-family:'IBM Plex Mono',monospace;font-size:0.58rem;color:#7A6A58;letter-spacing:0.15em;margin-top:4px;">BOOKS FOUND</div>
      </div>
      <div style="background:#141210;padding:1rem 1.4rem;text-align:center;">
        <div style="font-family:'Cinzel',serif;font-size:1.3rem;color:#4A7A5C;">{total_pages:,}</div>
        <div style="font-family:'IBM Plex Mono',monospace;font-size:0.58rem;color:#7A6A58;letter-spacing:0.15em;margin-top:4px;">TOTAL PAGES</div>
      </div>
      <div style="background:#141210;padding:1rem 1.4rem;text-align:center;">
        <div style="font-family:'Cinzel',serif;font-size:1.3rem;color:#5A6B9A;">{genres_rec}</div>
        <div style="font-family:'IBM Plex Mono',monospace;font-size:0.58rem;color:#7A6A58;letter-spacing:0.15em;margin-top:4px;">GENRES COVERED</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

# ── FOOTER ─────────────────────────────────────────────────────────────────────
st.markdown("""
<div style="text-align:center;padding:2.5rem 0 1rem;border-top:1px solid #2C2620;margin-top:3rem;">
  <div style="font-family:'Cinzel',serif;font-size:0.8rem;color:#D4A843;letter-spacing:0.3em;">FOLIO</div>
  <div style="font-family:'IBM Plex Mono',monospace;font-size:0.6rem;color:#3A2A1A;letter-spacing:0.12em;margin-top:6px;">BOOK RECOMMENDATION SYSTEM &nbsp;·&nbsp; CRAFTED WITH ❤ BY GEETHA SRI</div>
</div>
""", unsafe_allow_html=True)
