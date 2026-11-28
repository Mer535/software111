#Hello 
import streamlit as st
from datetime import date, datetime
from pathlib import Path
from database import execute

UPLOAD_DIR = Path(__file__).resolve().parents[1] / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)


def show_reporting():
    st.subheader("Report a Lost or Found Item")
    with st.form("report_item_form"):
        item_type = st.selectbox("Report type", ["Lost", "Found"])
        title = st.text_input("Item name")
        category = st.selectbox("Category", [
            "Electronics", "Books & Notes", "ID / Cards", "Keys",
            "Clothing", "Bags", "Accessories", "Other"
        ])
        description = st.text_area("Description (include identifying details)")
        location = st.text_input("Location in NU")
        item_date = st.date_input("Date lost/found", value=date.today())
        photo = st.file_uploader("Item photo (optional)", type=["png", "jpg", "jpeg"])
        submitted = st.form_submit_button("Publish report", use_container_width=True)

    if submitted:
        if not title.strip() or not description.strip() or not location.strip():
            st.error("Please enter the item name, description, and location.")
            return
        image_path = ""
        if photo is not None:
            safe_name = f"{datetime.now().strftime('%Y%m%d%H%M%S%f')}_{Path(photo.name).name}"
            destination = UPLOAD_DIR / safe_name
            destination.write_bytes(photo.getbuffer())
            image_path = str(destination.relative_to(UPLOAD_DIR.parent))
        execute(
            """INSERT INTO items
            (user_id, item_type, title, description, category, location, item_date,
             image_path, status, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'Open', ?)""",
            (st.session_state["user"]["id"], item_type, title.strip(), description.strip(),
             category, location.strip(), item_date.isoformat(), image_path,
             datetime.now().isoformat(timespec="seconds"))
        )
        st.success("Your report has been published.")
