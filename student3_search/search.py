import database as db

def Retrieve_from_database():

    rows = db.query_all("""  
        SELECT *
        FROM items
        WHERE item_type = 'Lost'
          AND status = 'Open'
    """)
    category_map = {} # create category hashmap
    date_map = {} # create date_lost hashmap 
    for row in rows:

        item = dict(row)

        # HashMap 1: Category
        category = item["category"].strip().lower()

        if category not in category_map:
            category_map[category] = []

        category_map[category].append(item)

        # HashMap 2: Date lost
        date = item["item_date"]

        if date not in date_map:
            date_map[date] = []

        date_map[date].append(item)

    return category_map, date_map