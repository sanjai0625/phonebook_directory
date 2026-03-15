import os
import sys
import random
from urllib.parse import quote_plus
from dotenv import load_dotenv
from pymongo import ASCENDING, MongoClient

load_dotenv(override=True)

MONGO_HOST = os.getenv("MONGO_HOST", "localhost:27017")
MONGO_USER = os.getenv("MONGO_USER", "")
MONGO_PASS = os.getenv("MONGO_PASS", "")
MONGO_APP  = os.getenv("MONGO_APP", "")
DB_NAME    = os.getenv("DB_NAME", "phonebook_db")
COLLECTION = os.getenv("COLLECTION_NAME", "contacts")


def build_mongo_uri() -> str:
    if MONGO_USER and MONGO_PASS:
        user = quote_plus(MONGO_USER)
        pwd  = quote_plus(MONGO_PASS)
        app_param = f"?appName={quote_plus(MONGO_APP)}" if MONGO_APP else ""
        return f"mongodb+srv://{user}:{pwd}@{MONGO_HOST}/{app_param}"
    return f"mongodb://{MONGO_HOST}/"


client     = MongoClient(build_mongo_uri(), serverSelectionTimeoutMS=5000)
db         = client[DB_NAME]
collection = db[COLLECTION]

print("Creating indexes …")
collection.create_index([("name", ASCENDING)], name="name_asc")
existing = collection.index_information()
if not any(info.get("textIndexVersion") for info in existing.values()):
    collection.create_index([("name", "text")], name="name_text")
    print("  ✔  name_text index created.")
else:
    print("  ✔  name_text index already exists.")
print("  ✔  name_asc index ready.")

SAMPLE_NAMES = [
    "Alice Johnson", "Bob Martinez", "Carol White", "David Brown",
    "Eleanor Davis", "Frank Wilson", "Grace Lee", "Henry Taylor",
    "Iris Anderson", "James Thomas", "Karen Jackson", "Liam Harris",
    "Mia Thompson", "Noah Garcia", "Olivia Martinez", "Peter Robinson",
    "Quinn Lewis", "Rachel Walker", "Samuel Hall", "Tina Allen",
    "Uma Young", "Victor King", "Wendy Wright", "Xander Scott",
    "Yasmin Green", "Zack Adams", "Amy Baker", "Brian Carter",
    "Cindy Mitchell", "Daniel Perez", "Eva Roberts", "Felix Turner",
    "Gloria Phillips", "Hank Campbell", "Ingrid Parker", "Jake Evans",
    "Katie Edwards", "Lena Collins", "Mark Stewart", "Nora Sanchez",
    "Oscar Morris", "Penny Rogers", "Quincy Reed", "Rosa Cook",
    "Steve Morgan", "Tara Bell", "Umar Murphy", "Vera Bailey",
    "Walter Rivera", "Xena Cooper", "Yusuf Richardson", "Zara Cox",
    "Aaron Ward", "Bella Peterson", "Carlos Gray", "Diana Ramirez",
    "Edward James", "Fiona Watson", "George Brooks", "Hannah Kelly",
]

AREA_CODES = ["212", "415", "312", "713", "305", "206", "617", "404",
              "702", "503", "214", "602"]

if "--seed" in sys.argv:
    print("\nSeeding sample contacts …")
    docs = [
        {"name": name, "phone_number": f"+1{random.choice(AREA_CODES)}{random.randint(1000000, 9999999)}"}
        for name in SAMPLE_NAMES
    ]
    collection.insert_many(docs, ordered=False)
    print(f"  ✔  Inserted {len(docs)} contacts.")
else:
    print("\nTip: run  python init_db.py --seed  to add sample contacts.")

print("\n✅  Done!")
