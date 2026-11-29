import streamlit as st
from database import init_db

init_db()

from student1_auth.auth import show_auth_page, logout_user
from student1_auth.profile import show_profile
from student2_items.reporting import show_reporting
from student2_items.item_management import show_item_management
from student3_search.search import show_search
from student4_admin.claims import show_claims
from student4_admin.admin import show_admin_dashboard

st.set_page_config(page_title="FindIt NU | Lost & Found", page_icon="🔎", layout="wide")

# Global visual styling only. Application logic and database operations are unchanged.
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    --navy: #142B4A;
    --blue: #245B83;
    --teal: #18A999;
    --ink: #172B3A;
    --muted: #6B7C8F;
    --surface: #FFFFFF;
    --canvas: #F4F7FB;
}
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
.stApp { background: linear-gradient(180deg, #F7FAFD 0%, #F1F5F9 100%); color: var(--ink); }
.block-container { max-width: 1240px; padding-top: 2rem; padding-bottom: 3rem; }
h1, h2, h3 { color: var(--navy); letter-spacing: -0.035em; }
h1 { font-weight: 800; }
h2, h3 { font-weight: 700; }
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #142B4A 0%, #1B4162 100%);
    border-right: 0;
}
[data-testid="stSidebar"] * { color: #F5FAFF !important; }
[data-testid="stSidebar"] [data-testid="stRadio"] label {
    background: rgba(255,255,255,.07);
    border: 1px solid rgba(255,255,255,.09);
    border-radius: 11px;
    padding: 9px 12px;
    margin: 4px 0;
    transition: .2s ease;
}
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background: rgba(24,169,153,.22);
    border-color: rgba(24,169,153,.55);
}
[data-testid="stSidebar"] button {
    background: #18A999 !important;
    color: white !important;
    border: 0 !important;
    border-radius: 10px !important;
}
.stButton > button, .stFormSubmitButton > button {
    background: linear-gradient(135deg, #176B78, #18A999);
    color: white;
    border: 0;
    border-radius: 10px;
    padding: .62rem 1.1rem;
    font-weight: 650;
    box-shadow: 0 5px 14px rgba(24,169,153,.16);
    transition: transform .15s ease, box-shadow .15s ease;
}
.stButton > button:hover, .stFormSubmitButton > button:hover {
    color: white;
    border: 0;
    transform: translateY(-1px);
    box-shadow: 0 8px 20px rgba(24,169,153,.25);
}
input, textarea, [data-baseweb="select"] > div {
    border-radius: 10px !important;
}
[data-testid="stTextInput"] input, [data-testid="stTextArea"] textarea {
    background: #FFFFFF;
    border: 1px solid #DCE5EE;
}
[data-testid="stTextInput"] input:focus, [data-testid="stTextArea"] textarea:focus {
    border-color: #18A999;
    box-shadow: 0 0 0 2px rgba(24,169,153,.12);
}
[data-testid="stForm"], [data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: 16px;
}
[data-testid="stExpander"] {
    background: white;
    border: 1px solid #E3EAF1;
    border-radius: 14px;
    overflow: hidden;
}
[data-testid="stMetric"] {
    background: white;
    border: 1px solid #E4EBF2;
    border-radius: 14px;
    padding: 15px 17px;
    box-shadow: 0 5px 18px rgba(20,43,74,.04);
}
[data-testid="stMetricLabel"] { color: #6B7C8F; }
[data-testid="stMetricValue"] { color: #142B4A; font-weight: 800; }
[data-testid="stTabs"] button {
    font-weight: 650;
}
[data-testid="stDataFrame"] {
    border: 1px solid #E3EAF1;
    border-radius: 12px;
    overflow: hidden;
}
hr { border-color: #E1E9F0; }
.findit-brand {
    background: linear-gradient(115deg, #142B4A 0%, #245B83 58%, #18A999 100%);
    padding: 25px 30px;
    border-radius: 20px;
    color: white;
    margin-bottom: 24px;
    box-shadow: 0 12px 28px rgba(20,43,74,.13);
}
.findit-brand h1 { color: white !important; margin: 0; font-size: 2.15rem; }
.findit-brand p { color: rgba(255,255,255,.86); margin: 7px 0 0; font-size: .98rem; }
.findit-kicker {
    color: #BCEDE7;
    text-transform: uppercase;
    letter-spacing: .16em;
    font-size: .72rem;
    font-weight: 800;
    margin-bottom: 8px;
}
@media (max-width: 700px) {
    .block-container { padding: 1rem 1rem 2rem; }
    .findit-brand { padding: 20px; }
    .findit-brand h1 { font-size: 1.7rem; }
}
</style>
""", unsafe_allow_html=True)

# init_db()

st.markdown("""
<div class="findit-brand">
  <div class="findit-kicker">Nile University · Campus Community</div>
  <h1>🔎 FindIt NU</h1>
  <p>Lost something? Found something? Let's help it find its way home.</p>
</div>
""", unsafe_allow_html=True)

if "user" not in st.session_state:
    show_auth_page()
else:
    user = st.session_state["user"]
    with st.sidebar:
        st.markdown(f"### Welcome, {user['full_name']}")
        st.caption(f"@{user['username']} · {user['role'].title()}")
        pages = ["Search items", "Report an item", "My reports", "Submit a claim", "My profile"]
        if user["role"] == "admin":
            pages.append("Admin dashboard")
        page = st.radio("Navigation", pages)
        st.divider()
        if st.button("Logout", use_container_width=True):
            logout_user()

    if page == "Search items":
        show_search()
    elif page == "Report an item":
        show_reporting()
    elif page == "My reports":
        show_item_management()
    elif page == "Submit a claim":
        show_claims()
    elif page == "My profile":
        show_profile()
    elif page == "Admin dashboard":
        show_admin_dashboard()

st.divider()
st.caption("FindIt NU · Phase 1 MVP · Built with Python, Streamlit and SQLite")