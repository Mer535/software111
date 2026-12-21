import hashlib
import hmac
import os
import streamlit as st
from datetime import datetime
from database import query_one, execute


def hash_password(password: str) -> str:
    """Hash a password with PBKDF2-HMAC-SHA256 and a random salt."""
    salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 200_000)
    return salt.hex() + "$" + digest.hex()


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        salt_hex, digest_hex = stored_hash.split("$", 1)
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(digest_hex)
        actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 200_000)
        return hmac.compare_digest(actual, expected)
    except (ValueError, TypeError):
        return False


def register_user(username, full_name, email, phone, password):
    username = username.strip().lower()
    if not username or not full_name.strip() or not email.strip() or len(password) < 8:
        return False, "Please complete all required fields. Password must be at least 8 characters."
    if query_one("SELECT id FROM users WHERE username = ?", (username,)):
        return False, "This username is already registered."
    execute(
        """INSERT INTO users
        (username, full_name, email, phone, password_hash, role, is_active, created_at)
        VALUES (?, ?, ?, ?, ?, 'student', 1, ?)""",
        (username, full_name.strip(), email.strip(), phone.strip(),
         hash_password(password), datetime.now().isoformat(timespec="seconds"))
    )
    return True, "Account created successfully. You can now log in."


def login_user(username, password):
    user = query_one(
        "SELECT * FROM users WHERE username = ? AND is_active = 1",
        (username.strip().lower(),)
    )
    if user and verify_password(password, user["password_hash"]):
        st.session_state["user"] = {
            "id": user["id"], "username": user["username"],
            "full_name": user["full_name"], "role": user["role"]
        }
        return True
    return False


def logout_user():
    st.session_state.pop("user", None)
    st.rerun()


def show_auth_page():
    st.title("🔐 FindIt NU – Account")
    tab_login, tab_register = st.tabs(["Login", "Create account"])

    with tab_login:
        with st.form("login_form"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Login", use_container_width=True)
        if submitted:
            if login_user(username, password):
                st.success("Login successful.")
                st.rerun()
            else:
                st.error("Incorrect username or password, or the account is inactive.")

    with tab_register:
        with st.form("register_form"):
            full_name = st.text_input("Full name")
            username = st.text_input("Choose username")
            email = st.text_input("University email")
            phone = st.text_input("Phone (optional)")
            password = st.text_input("Password (minimum 8 characters)", type="password")
            confirm = st.text_input("Confirm password", type="password")
            submitted = st.form_submit_button("Register", use_container_width=True)
        if submitted:
            if password != confirm:
                st.error("Passwords do not match.")
            else:
                ok, message = register_user(username, full_name, email, phone, password)
                if ok:
                    # Log the new user in automatically, no separate login needed
                    login_user(username, password)
                    st.rerun()
                else:
                    st.error(message)
