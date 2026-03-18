from pymongo import MongoClient

client = None

def init_db(app):
    global client
    uri = app.config["MONGO_URI"]
    db_name = app.config["MONGO_DB"]
    client = MongoClient(uri)
    db = client[db_name]

    # Collections
    app.mongo = {
        "db": db,
        "users": db["users"],
        "internships": db["internships"],
        "applications": db["applications"],
    }

    # Helpful indexes
    app.mongo["users"].create_index("email", unique=True)
    app.mongo["internships"].create_index([("title", 1), ("company", 1), ("location", 1)])
    app.mongo["applications"].create_index([("user_id", 1), ("internship_id", 1)], unique=True)

    return db
