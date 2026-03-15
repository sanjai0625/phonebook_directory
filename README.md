# 📖 Phonebook Directory

A fast, searchable **Phonebook Directory** web app built with Python/Flask and MongoDB Atlas. Handles millions of records efficiently via server-side pagination, regex search, and MongoDB text indexing.

![Python](https://img.shields.io/badge/Python-3.12-blue) ![Flask](https://img.shields.io/badge/Flask-3.0-green) ![MongoDB](https://img.shields.io/badge/MongoDB-Atlas-brightgreen)

## ✨ Features

- 🔍 **Live search** — debounced regex search on MongoDB indexed `name` field
- 📄 **Load More** — lazy pagination (20 records/page), never loads the full DB
- ➕ **Add contacts** — with server-side phone number sanitization
- 🗑️ **Delete contacts** — optimistic UI with instant feedback
- 🔡 **A→Z sorting** — always alphabetised via MongoDB index
- 🌙 **Dark-mode UI** — glassmorphism design with indigo/violet accents

## 🗂️ Project Structure

```
phonebook/
├── app.py              # Flask backend (routes, DB logic)
├── init_db.py          # Index creation + seed data
├── requirements.txt    # Python dependencies
├── .env.example        # Environment variable template
├── templates/
│   └── index.html      # Jinja2 frontend template
└── static/
    ├── style.css       # Dark-mode CSS
    └── app.js          # Frontend state & fetch logic
```

## 🚀 Quick Start

### 1. Clone & install
```bash
git clone https://github.com/YOUR_USERNAME/phonebook.git
cd phonebook
pip install -r requirements.txt
```

### 2. Configure environment
```bash
cp .env.example .env
# Edit .env and fill in your MongoDB Atlas credentials
```

Your `.env` should look like:
```ini
MONGO_HOST=cluster0.xxxxx.mongodb.net
MONGO_USER=your_username
MONGO_PASS=your_password
MONGO_APP=Cluster0
DB_NAME=phonebook_db
COLLECTION_NAME=contacts
FLASK_SECRET_KEY=your-secret-key
```

### 3. Initialize database
```bash
python init_db.py          # indexes only
python init_db.py --seed   # indexes + 60 sample contacts
```

### 4. Run
```bash
python app.py
```
Open **http://localhost:5000**

## 🏗️ Architecture

| Layer | Tech | Purpose |
|---|---|---|
| Backend | Flask + pymongo | REST API, business logic |
| Frontend | Jinja2 + Vanilla JS | SPA-style UI, state management |
| Database | MongoDB Atlas | Storage, indexing, regex search |

### Performance Design
- **Server-side filtering** — `$regex` on indexed `name` field; never pulls full collection
- **Pagination** — `.skip()` + `.limit()` keeps payloads small
- **Text index** on `name` — millisecond search even with millions of records
- **Ascending index** on `name` — free A→Z sort

## 📡 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/contacts?q=&skip=&limit=` | Paginated + filtered contacts |
| `POST` | `/api/contacts` | Add contact (sanitizes phone) |
| `DELETE` | `/api/contacts/<id>` | Delete by ID |
| `GET` | `/api/stats` | Total contact count |

## 🔒 Security Notes

- `.env` is in `.gitignore` — **never commit your credentials**
- Phone numbers are sanitized (strips spaces, dashes, dots) before storage
- HTML output is escaped to prevent XSS
