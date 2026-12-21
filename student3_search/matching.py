import streamlit as st
from database import query_all, query_one, execute
from student3_search.matching import get_matches
 
 
def show_item_management():
    user = st.session_state["user"]
    st.subheader("Manage My Reports")
    rows = query_all("SELECT * FROM items WHERE user_id=? ORDER BY id DESC", (user["id"],))
    if not rows:
        st.info("You have not published any reports.")
        return
    for item in rows:
        with st.expander(f"#{item['id']} – {item['item_type']}: {item['title']} ({item['status']})"):
            st.write(item["description"])
            st.caption(f"{item['category']} · {item['location']} · {item['item_date']}")
            if item["image_path"]:
                st.image(item["image_path"], width=220)
            for match in get_matches(item["id"]):
                st.info(f"Possible match: #{match['id']} {match['title']} · "
                        f"{match['location']} · {match['item_date']}")
            with st.form(f"edit_item_{item['id']}"):
                title = st.text_input("Item name", value=item["title"])
                description = st.text_area("Description", value=item["description"])
                location = st.text_input("Location", value=item["location"])
                status = st.selectbox("Status", ["Open", "Under Claim", "Recovered", "Archived"],
                                      index=["Open", "Under Claim", "Recovered", "Archived"].index(item["status"]))
                save = st.form_submit_button("Save changes")
            if save:
                execute("""UPDATE items SET title=?, description=?, location=?, status=?
                           WHERE id=? AND user_id=?""",
                        (title.strip(), description.strip(), location.strip(), status,
                         item["id"], user["id"]))
                st.success("Report updated.")
                st.rerun()
            if st.button("Delete report", key=f"delete_item_{item['id']}"):
                execute("DELETE FROM claims WHERE item_id=?", (item["id"],))
                execute("DELETE FROM matches WHERE lost_item_id=? OR found_item_id=?",
                        (item["id"], item["id"]))
                execute("DELETE FROM items WHERE id=? AND user_id=?", (item["id"], user["id"]))
                st.warning("Report deleted.")
                st.rerun()
