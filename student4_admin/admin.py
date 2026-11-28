# Admin Dashboard & System Administration Module for FindIt NU
import streamlit as st
from database import query_all, query_one, execute
from datetime import datetime


def _log_action(admin_id, action, target_type, target_id):
    execute("""INSERT INTO admin_actions (admin_id, action, target_type, target_id, created_at)
               VALUES (?, ?, ?, ?, ?)""",
            (admin_id, action, target_type, target_id,
             datetime.now().isoformat(timespec="seconds")))


def show_admin_dashboard():
    if st.session_state["user"]["role"] != "admin":
        st.error("Admin access only.")
        return
    admin_id = st.session_state["user"]["id"]
    st.subheader("Administration Dashboard")
    users = query_one("SELECT COUNT(*) AS n FROM users")["n"]
    items = query_one("SELECT COUNT(*) AS n FROM items")["n"]
    pending = query_one("SELECT COUNT(*) AS n FROM claims WHERE status='Pending'")["n"]
    recovered = query_one("SELECT COUNT(*) AS n FROM items WHERE status='Recovered'")["n"]
    a, b, c, d = st.columns(4)
    a.metric("Users", users)
    b.metric("Reports", items)
    c.metric("Pending claims", pending)
    d.metric("Recovered items", recovered)

    st.markdown("#### Review claims")
    claims = query_all("""SELECT c.*, i.title AS item_title, u.full_name AS claimant_name
                          FROM claims c JOIN items i ON i.id=c.item_id
                          JOIN users u ON u.id=c.claimant_id ORDER BY c.id DESC""")
    for claim in claims:
        with st.expander(f"Claim #{claim['id']} – {claim['item_title']} – {claim['status']}"):
            st.write("Claimant:", claim["claimant_name"])
            st.write("Reason:", claim["message"])
            st.write("Additional details:", claim["proof_details"] or "None")
            st.write("Status:", claim["status"])
            if claim["status"] == "Pending":
                note = st.text_input("Admin note", key=f"note_{claim['id']}")
                x, y = st.columns(2)
                if x.button("Approve", key=f"approve_{claim['id']}"):
                    execute("UPDATE claims SET status='Approved', admin_note=? WHERE id=?",
                            (note, claim["id"]))
                    execute("UPDATE items SET status='Under Claim' WHERE id=?", (claim["item_id"],))
                    _log_action(admin_id, "Approved claim", "claim", claim["id"])
                    st.success("Claim approved.")
                    st.rerun()
                if y.button("Reject", key=f"reject_{claim['id']}"):
                    execute("UPDATE claims SET status='Rejected', admin_note=? WHERE id=?",
                            (note, claim["id"]))
                    _log_action(admin_id, "Rejected claim", "claim", claim["id"])
                    st.warning("Claim rejected.")
                    st.rerun()

    st.markdown("#### Confirm recovery")
    approved = query_all("""SELECT c.id AS claim_id, c.item_id, i.title, u.full_name
                            FROM claims c JOIN items i ON i.id=c.item_id
                            JOIN users u ON u.id=c.claimant_id
                            WHERE c.status='Approved' AND i.status<>'Recovered'""")
    if approved:
        for row in approved:
            st.write(f"Claim #{row['claim_id']} – {row['title']} – {row['full_name']}")
            if st.button("Confirm item recovered", key=f"recover_{row['claim_id']}"):
                execute("UPDATE items SET status='Recovered' WHERE id=?", (row["item_id"],))
                _log_action(admin_id, "Confirmed recovery", "item", row["item_id"])
                st.success("Item marked as recovered.")
                st.rerun()
    else:
        st.info("No approved claims awaiting recovery confirmation.")

    st.markdown("#### User management")
    all_users = query_all("SELECT id, username, full_name, email, role, is_active FROM users ORDER BY id")
    for u in all_users:
        if u["role"] == "admin":
            continue
        col1, col2 = st.columns([4, 1])
        col1.write(f"**{u['full_name']}** (@{u['username']}) — {'Active' if u['is_active'] else 'Suspended'}")
        label = "Suspend" if u["is_active"] else "Reactivate"
        if col2.button(label, key=f"user_toggle_{u['id']}"):
            new_status = 0 if u["is_active"] else 1
            execute("UPDATE users SET is_active=? WHERE id=?", (new_status, u["id"]))
            _log_action(admin_id, label + " user", "user", u["id"])
            st.rerun()

    st.markdown("#### Recent admin actions")
    actions = query_all("SELECT * FROM admin_actions ORDER BY id DESC LIMIT 20")
    if actions:
        st.dataframe([dict(x) for x in actions], use_container_width=True)