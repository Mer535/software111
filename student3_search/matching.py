import re
from difflib import SequenceMatcher
 
from database import get_connection
 
THRESHOLD = 0.5
 
STOP_WORDS = {"a", "an", "the", "and", "or", "of", "in", "on", "at", "to", "with",
              "is", "it", "its", "my", "i", "was", "near", "found", "lost"}
 
# Different words that mean the same thing. Add more as you see them.
SYNONYMS = {"iphone": "phone", "mobile": "phone", "smartphone": "phone",
            "ipad": "tablet", "macbook": "laptop", "cover": "case",
            "broken": "cracked", "airpods": "earbuds", "earphones": "earbuds",
            "rucksack": "backpack"}
 
# If both titles name one of these and they differ, it is not the same item.
OBJECTS = {"phone", "tablet", "laptop", "earbuds", "headphones", "charger", "watch",
           "calculator", "wallet", "backpack", "keys", "book", "notebook", "jacket",
           "glasses", "bottle"}
 
 
def words(text):
    found = re.findall(r"\w+", text.lower())
    return {SYNONYMS.get(w, w) for w in found if w not in STOP_WORDS}
 
 
def overlap(a, b):
    """Share of the shorter text's words that also appear in the other one."""
    a, b = words(a), words(b)
    return len(a & b) / min(len(a), len(b)) if a and b else 0.0
 
 
def calculate_similarity(text1, text2):
    """Character similarity, useful for typos."""
    return SequenceMatcher(None, text1.lower().strip(), text2.lower().strip()).ratio()
 
 
def score_pair(lost, found):
    """Return a score from 0 to 1, or 0 if the pair is impossible."""
    if lost["category"].strip().lower() != found["category"].strip().lower():
        return 0.0
    if lost["user_id"] == found["user_id"]:
        return 0.0
    if found["item_date"] < lost["item_date"]:
        return 0.0
    lost_objects = words(lost["title"]) & OBJECTS
    found_objects = words(found["title"]) & OBJECTS
    if lost_objects and found_objects and not lost_objects & found_objects:
        return 0.0
 
    text = overlap(f"{lost['title']} {lost['description']}",
                   f"{found['title']} {found['description']}")
    title = max(overlap(lost["title"], found["title"]),
                calculate_similarity(lost["title"], found["title"]))
    location = max(overlap(lost["location"], found["location"]),
                   calculate_similarity(lost["location"], found["location"]))
    return 0.5 * text + 0.2 * title + 0.3 * location
 
 
def match_lost_found():
    """Rebuild the matches table from open reports. Returns the number of NEW matches."""
    with get_connection() as conn:
        old = {(r["lost_item_id"], r["found_item_id"]) for r in conn.execute("SELECT * FROM matches")}
        conn.execute("DELETE FROM matches")
        items = conn.execute("SELECT * FROM items WHERE status = 'Open'").fetchall()
        new = 0
        for lost in (i for i in items if i["item_type"] == "Lost"):
            for found in (i for i in items if i["item_type"] == "Found"):
                score = score_pair(lost, found)
                if score >= THRESHOLD:
                    conn.execute(
                        """INSERT INTO matches (lost_item_id, found_item_id, score, created_at)
                           VALUES (?, ?, ?, datetime('now', 'localtime'))""",
                        (lost["id"], found["id"], round(score * 100, 2)))
                    new += (lost["id"], found["id"]) not in old
    return new
 
 
def get_matches(item_id):
    """Possible matches for one report, best first."""
    match_lost_found()
    with get_connection() as conn:
        return conn.execute(
            """SELECT i.*, m.score FROM matches m
               JOIN items i ON i.id = CASE WHEN m.lost_item_id = ?
                                           THEN m.found_item_id ELSE m.lost_item_id END
               WHERE m.lost_item_id = ? OR m.found_item_id = ?
               ORDER BY m.score DESC""", (item_id, item_id, item_id)).fetchall()
 
