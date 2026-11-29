import streamlit as st
from database import query_one, execute, query_all
from student1_auth.auth import hash_password


def show_profile():
    user = st.session_state["user"]
    row = query_one("SELECT * FROM users WHERE id = ?", (user["id"],))
    st.subheader("My Profile")
    with st.form("profile_form"):
        full_name = st.text_input("Full name", value=row["full_name"])
        email = st.text_input("Email", value=row["email"])
        phone = st.text_input("Phone", value=row["phone"] or "")
        submitted = st.form_submit_button("Save profile")
    if submitted:
        execute("UPDATE users SET full_name=?, email=?, phone=? WHERE id=?",
                (full_name.strip(), email.strip(), phone.strip(), user["id"]))
        st.session_state["user"]["full_name"] = full_name.strip()
        st.success("Profile updated.")

    st.markdown("#### Change password")
    with st.form("change_password_form"):
        new_password = st.text_input("New password", type="password")
        confirm = st.text_input("Confirm new password", type="password")
        change = st.form_submit_button("Change password")
    if change:
        if len(new_password) < 8:
            st.error("Password must be at least 8 characters.")
        elif new_password != confirm:
            st.error("Passwords do not match.")
        else:
            execute("UPDATE users SET password_hash=? WHERE id=?",
                    (hash_password(new_password), user["id"]))
            st.success("Password changed.")

    st.markdown("#### My activity")
    items = query_all("SELECT id, item_type, title, status, created_at FROM items WHERE user_id=? ORDER BY id DESC",
                      (user["id"],))
    claims = query_all("""SELECT c.id, i.title, c.status, c.created_at
                          FROM claims c JOIN items i ON i.id=c.item_id
                          WHERE c.claimant_id=? ORDER BY c.id DESC""", (user["id"],))
    st.write("My item reports")
    st.dataframe([dict(x) for x in items], use_container_width=True) if items else st.info("No reports yet.")
    st.write("My claims")
    st.dataframe([dict(x) for x in claims], use_container_width=True) if claims else st.info("No claims yet.")

    st.markdown("#### Deactivate account")
    if st.button("Deactivate my account", type="secondary"):
        execute("UPDATE users SET is_active=0 WHERE id=?", (user["id"],))
        st.session_state.pop("user", None)
        st.warning("Your account has been deactivated.")
        st.rerun()
