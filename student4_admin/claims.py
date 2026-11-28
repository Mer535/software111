# Claims Verification & Management Module for FindIt NU
import streamlit as st
from datetime import datetime
from database import query_all, query_one, execute


def show_claims():
    user = st.session_state["user"]
    st.subheader("Submit a Recovery Claim")
    items = query_all("""SELECT id, title, item_type, location FROM items
                         WHERE status='Open' AND user_id<>? ORDER BY id DESC""", (user["id"],))
    if not items:
        st.info("There are no open reports to claim.")
        return
    options = {f"#{x['id']} – {x['item_type']}: {x['title']} ({x['location']})": x["id"] for x in items}
    with st.form("claim_form"):
        selected = st.selectbox("Choose the item", list(options.keys()))
        message = st.text_area("Why do you think this item belongs to you?")
        proof = st.text_area("Additional identifying details (do not share passwords or sensitive data)")
        submitted = st.form_submit_button("Submit claim")
    if submitted:
        if not message.strip():
            st.error("Please explain why you are claiming this item.")
        else:
            item_id = options[selected]
            existing = query_one(
                "SELECT id FROM claims WHERE item_id=? AND claimant_id=? AND status='Pending'",
                (item_id, user["id"])
            )
            if existing:
                st.warning("You already have a pending claim for this item.")
            else:
                execute("""INSERT INTO claims
                    (item_id, claimant_id, message, proof_details, status, created_at)
                    VALUES (?, ?, ?, ?, 'Pending', ?)""",
                    (item_id, user["id"], message.strip(), proof.strip(),
                     datetime.now().isoformat(timespec="seconds")))
                st.success("Claim submitted. The administration will review it.")

    st.markdown("#### My submitted claims")
    claims = query_all("""SELECT c.*, i.title AS item_title
                          FROM claims c JOIN items i ON i.id=c.item_id
                          WHERE c.claimant_id=? ORDER BY c.id DESC""", (user["id"],))
    if claims:
        st.dataframe([dict(c) for c in claims], use_container_width=True)
    else:
        st.info("You have not submitted any claims.")