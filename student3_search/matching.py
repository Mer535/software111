
from database import query_all, execute
from difflib import SequenceMatcher


def calculate_similarity(text1, text2):
    """Calculate similarity between two text values."""
    return SequenceMatcher(
        None,
        text1.lower().strip(),
        text2.lower().strip()
    ).ratio()


def match_lost_found():
    """Find and store potential matches between Lost and Found reports."""

    lost_items = query_all("""
        SELECT * FROM items
        WHERE item_type = 'Lost' AND status = 'Open'
    """)

    found_items = query_all("""
        SELECT * FROM items
        WHERE item_type = 'Found' AND status = 'Open'
    """)

    matches_found = 0

    for lost in lost_items:
        for found in found_items:

            # Compare categories
            if lost["category"].lower() != found["category"].lower():
                continue

            # Calculate similarity scores
            title_score = calculate_similarity(
                lost["title"], found["title"]
            )

            description_score = calculate_similarity(
                lost["description"], found["description"]
            )

            location_score = calculate_similarity(
                lost["location"], found["location"]
            )

            # Calculate weighted matching score
            score = (
                title_score * 0.4 +
                description_score * 0.3 +
                location_score * 0.3
            )

            # Store matches with a score of 50% or higher
            if score >= 0.5:

                execute("""
                    INSERT OR IGNORE INTO matches
                    (lost_item_id, found_item_id, score, created_at)
                    VALUES (?, ?, ?, datetime('now'))
                """, (
                    lost["id"],
                    found["id"],
                    round(score * 100, 2)
                ))

                matches_found += 1

    return matches_found
