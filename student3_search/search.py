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

#Build once. If a new item is added is added/deleted after the Hashmaps have been built, the diciontaries will not update and will need to be rebuilt
category_map, date_map = Retrieve_from_database() # <- This line for rebuilding 

def search_lost_items(category=None, date=None):

    if category and date:

        category_results = category_map.get(
            category.strip().lower(), []
        )

        date_results = date_map.get(date, [])

        date_ids = {item["id"] for item in date_results}

        return [
            item for item in category_results
            if item["id"] in date_ids
        ]

    elif category:
        return category_map.get(category.strip().lower(), [])

    elif date:
        return date_map.get(date, [])

    return []