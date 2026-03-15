import os
import re
from urllib.parse import quote_plus
from bson import ObjectId
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request
from pymongo import ASCENDING, MongoClient
from pymongo.errors import ConnectionFailure

load_dotenv(override=True)

MONGO_HOST = os.getenv("MONGO_HOST", "localhost:27017")
MONGO_USER = os.getenv("MONGO_USER", "")
MONGO_PASS = os.getenv("MONGO_PASS", "")
MONGO_APP  = os.getenv("MONGO_APP", "")
DB_NAME    = os.getenv("DB_NAME", "phonebook_db")
COLLECTION = os.getenv("COLLECTION_NAME", "contacts")
SECRET_KEY = os.getenv("FLASK_SECRET_KEY", "dev-secret-key")
PAGE_SIZE  = 20


def build_mongo_uri() -> str:
    if MONGO_USER and MONGO_PASS:
        user = quote_plus(MONGO_USER)
        pwd  = quote_plus(MONGO_PASS)
        app_param = f"?appName={quote_plus(MONGO_APP)}" if MONGO_APP else ""
        return f"mongodb+srv://{user}:{pwd}@{MONGO_HOST}/{app_param}"
    return f"mongodb://{MONGO_HOST}/"


app = Flask(__name__)
app.secret_key = SECRET_KEY

client     = MongoClient(build_mongo_uri(), serverSelectionTimeoutMS=5000)
db         = client[DB_NAME]
collection = db[COLLECTION]


def ensure_indexes():
    collection.create_index([("name", ASCENDING)], name="name_asc")
    existing = collection.index_information()
    if not any(info.get("textIndexVersion") for info in existing.values()):
        collection.create_index([("name", "text")], name="name_text")


try:
    client.admin.command("ping")
    ensure_indexes()
    print("✅  Connected to MongoDB.")
except ConnectionFailure:
    print("⚠️  MongoDB not reachable — check your .env")


def sanitize_phone(raw: str) -> str:
    raw = raw.strip()
    if raw.startswith("+"):
        return "+" + re.sub(r"[^\d]", "", raw[1:])
    return re.sub(r"[^\d]", "", raw)


def contact_to_dict(doc) -> dict:
    return {
        "id": str(doc["_id"]),
        "name": doc.get("name", ""),
        "phone_number": doc.get("phone_number", ""),
    }


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/contacts", methods=["GET"])
def get_contacts():
    q     = request.args.get("q", "").strip()
    skip  = max(int(request.args.get("skip", 0)), 0)
    limit = min(int(request.args.get("limit", PAGE_SIZE)), 100)

    query_filter = {}
    if q:
        query_filter["name"] = {"$regex": re.escape(q), "$options": "i"}

    total  = collection.count_documents(query_filter)
    cursor = (
        collection
        .find(query_filter, {"_id": 1, "name": 1, "phone_number": 1})
        .sort("name", ASCENDING)
        .skip(skip)
        .limit(limit)
    )
    contacts = [contact_to_dict(doc) for doc in cursor]

    return jsonify({
        "contacts": contacts,
        "total":    total,
        "skip":     skip,
        "limit":    limit,
        "has_more": (skip + limit) < total,
    })


@app.route("/api/contacts", methods=["POST"])
def add_contact():
    data  = request.get_json(silent=True) or {}
    name  = data.get("name", "").strip()
    phone = sanitize_phone(data.get("phone_number", ""))

    errors = []
    if not name:
        errors.append("Name is required.")
    if len(name) > 120:
        errors.append("Name must be 120 characters or fewer.")
    if not phone:
        errors.append("Phone number is required.")
    if len(phone) > 20:
        errors.append("Phone number is too long.")

    if errors:
        return jsonify({"error": "; ".join(errors)}), 400

    doc = {"name": name, "phone_number": phone}
    result = collection.insert_one(doc)
    doc["_id"] = result.inserted_id
    return jsonify({"contact": contact_to_dict(doc), "message": "Contact added!"}), 201


@app.route("/api/contacts/<contact_id>", methods=["DELETE"])
def delete_contact(contact_id: str):
    try:
        oid = ObjectId(contact_id)
    except Exception:
        return jsonify({"error": "Invalid contact ID."}), 400

    result = collection.delete_one({"_id": oid})
    if result.deleted_count == 0:
        return jsonify({"error": "Contact not found."}), 404
    return jsonify({"message": "Contact deleted."}), 200


@app.route("/api/stats", methods=["GET"])
def stats():
    return jsonify({"total": collection.count_documents({})})


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
