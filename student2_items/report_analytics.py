
import streamlit as st
from database import query_all


def show_report_analytics():

    """
    Display analytics for the currently logged-in user's reports.
    """

    user = st.session_state.get("user")

    if not user or "id" not in user:
        st.warning("Please log in to view your report analytics.")
        return

    st.subheader("My Reports Analytics")
    st.caption("A summary of your Lost & Found reports.")

    # Get reports belonging to the current user
    rows = query_all(
        """
        SELECT id, item_type, title, category, status, item_date, created_at
        FROM items
        WHERE user_id = ?
        ORDER BY id DESC
        """,
        (user["id"],),
    )

    if not rows:
        st.info("You have not published any reports yet.")
        return

    reports = [dict(row) for row in rows]

    total_reports = len(reports)

    lost_count = sum(
        row["item_type"] == "Lost" for row in reports
    )

    found_count = sum(
        row["item_type"] == "Found" for row in reports
    )

    recovered_count = sum(
        row["status"] == "Recovered" for row in reports
    )

    open_count = sum(
        row["status"] == "Open" for row in reports
    )

    under_claim_count = sum(
        row["status"] == "Under Claim" for row in reports
    )

    archived_count = sum(
        row["status"] == "Archived" for row in reports
    )

    # Calculate recovery percentage
    recovery_rate = (
        recovered_count / total_reports
    ) * 100

    # Display statistics
    col1, col2, col3 = st.columns(3)

    col1.metric("Total Reports", total_reports)
    col2.metric("Lost Items", lost_count)
    col3.metric("Found Items", found_count)

    col4, col5, col6 = st.columns(3)

    col4.metric("Open", open_count)
    col5.metric("Under Claim", under_claim_count)
    col6.metric("Recovered", recovered_count)

    st.metric("Recovery Rate", f"{recovery_rate:.1f}%")

    # Reports by status
    status_counts = {}

    for row in reports:
        status = row["status"] or "Unspecified"
        status_counts[status] = status_counts.get(status, 0) + 1

    st.divider()

    st.markdown("#### Reports by Status")
    st.bar_chart(status_counts)

    # Reports by type
    type_counts = {
        "Lost": lost_count,
        "Found": found_count
    }

    st.markdown("#### Reports by Type")
    st.bar_chart(type_counts)

    # Reports by category
    category_counts = {}

    for row in reports:
        category = row["category"] or "Unspecified"

        category_counts[category] = (
            category_counts.get(category, 0) + 1
        )

    st.markdown("#### Reports by Category")
    st.bar_chart(category_counts)

    # Recent reports
    st.divider()

    st.markdown("#### My Recent Reports")

    recent_reports = [
        {
            "Report ID": row["id"],
            "Type": row["item_type"],
            "Item": row["title"],
            "Category": row["category"],
            "Status": row["status"],
            "Date": row["item_date"]
        }
        for row in reports[:10]
    ]

    st.dataframe(
        recent_reports,
        use_container_width=True,
        hide_index=True
    )
