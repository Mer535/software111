import streamlit as st
import database as db
from student3_search.matching import get_matches

def build_maps():
    """Build category and date HashMaps from the current open reports."""
    rows = db.query_all("SELECT * FROM items WHERE status = 'Open' ORDER BY id DESC")

    category_map, date_map = {}, {}
    for row in rows:
        item = dict(row)
        category_map.setdefault(item["category"].strip().lower(), []).append(item)
        date_map.setdefault(item["item_date"], []).append(item)

    return [dict(row) for row in rows], category_map, date_map


def search_items(items, category_map, date_map, item_type=None, category=None, date=None):
    results = items  # no filters means every open report

    if category:
        results = category_map.get(category.strip().lower(), [])

    if date:
        date_ids = {item["id"] for item in date_map.get(date, [])}
        results = [item for item in results if item["id"] in date_ids]

    if item_type:
        results = [item for item in results if item["item_type"] == item_type]

    return results

def show_my_matches():
    """Possible matches for the logged-in user's open reports."""
    mine = db.query_all("SELECT id, title FROM items WHERE user_id = ? AND status = 'Open'",
                        (st.session_state["user"]["id"],))

    st.subheader("Possible matches for my reports")
    found_any = False
    for report in mine:
        for match in get_matches(report["id"]):
            found_any = True
            st.info(f"Your report '{report['title']}' may match #{match['id']} "
                    f"{match['title']} · {match['location']} · {match['item_date']}")
    if not found_any:
        st.caption("No possible matches yet.")

def show_search():
    st.title("Search Items")
    show_my_matches()
    # Rebuilt on every rerun, so new and deleted reports show up right away
    items, category_map, date_map = build_maps()

    categories = sorted({item["category"] for item in items})
    dates = sorted(date_map, reverse=True)

    selected_type = st.selectbox("Report type", ["All", "Lost", "Found"])
    selected_category = st.selectbox("Select Category", ["All"] + categories)
    selected_date = st.selectbox("Select Date", ["All"] + dates)

    if st.button("Search"):
        results = search_items(
            items, category_map, date_map,
            None if selected_type == "All" else selected_type,
            None if selected_category == "All" else selected_category,
            None if selected_date == "All" else selected_date,
        )

        if results:
            st.success(f"Found {len(results)} matching items!")
            for item in results:
                with st.expander(f"{item['item_type']}: {item['title']}"):
                    st.write("Category:", item["category"])
                    st.write("Description:", item["description"])
                    st.write("Location:", item["location"])
                    st.write("Date:", item["item_date"])
        else:
            st.warning("No matching items found.")