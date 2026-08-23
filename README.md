# Rentora

Rentora is a rental-property marketplace MVP. Seekers search, view, and contact
listers directly on WhatsApp. Listers publish and manage properties. Admins
moderate users, properties, and reports.

**Flow:** Seek → Find → View → Contact

## Tech stack

- **Backend:** Python, Flask, Flask-SQLAlchemy, Flask-Login, Werkzeug password hashing
- **Database:** SQLite (MVP) — connection string is swappable for PostgreSQL via `DATABASE_URL`
- **Frontend:** HTML5, CSS3, vanilla JavaScript, Jinja2 templates
- **Media:** Local file storage by default; storage layer is abstracted (`utils/storage.py`) so it can be swapped for Cloudinary later without touching routes

## Project structure

```
rentora/
├── app.py                 # App factory, blueprint registration, error handlers
├── config.py               # Environment-based configuration
├── extensions.py           # Shared db / login_manager instances
├── seed.py                  # Development sample data
├── requirements.txt
├── .env.example
│
├── models/
│   ├── user.py
│   ├── property.py          # Property, PropertyImage, PropertyVideo
│   ├── favorite.py
│   └── report.py
│
├── routes/
│   ├── auth.py               # register / login / logout
│   ├── main.py                # homepage, search, property detail, favorites, reports
│   ├── seeker.py
│   ├── lister.py               # dashboard, add/edit/delete property, uploads
│   └── admin.py
│
├── utils/
│   ├── storage.py             # local/cloud upload abstraction
│   └── helpers.py              # WhatsApp link builder, price formatting
│
├── templates/                  # Jinja2 templates (base, seeker/, lister/, admin/, errors/)
├── static/
│   ├── css/style.css
│   ├── js/app.js
│   └── uploads/                 # local image/video storage (gitignored in production)
└── instance/
    └── database.db              # created automatically on first run
```

## Setup

### 1. Create a virtual environment

**macOS / Linux**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows**
```bash
python -m venv venv
venv\Scripts\activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

Copy `.env.example` to `.env` and fill in a real `SECRET_KEY` for anything
beyond local development:

```bash
cp .env.example .env
```

### 4. Run the app

```bash
python3 app.py
```

The database tables are created automatically on first run — no manual
migration step needed. The app will be available at `http://127.0.0.1:5000`.

### 5. (Optional) Seed sample data

```bash
python3 seed.py
```

This creates two sample listers, one sample seeker, one admin account, and
six sample properties with placeholder images. Printed credentials:

- Lister: `ememobong.lister@example.com` / `password123`
- Seeker: `ifeoma.seeker@example.com` / `password123`
- Admin: `admin@rentora.example.com` / `adminpass123`

## Switching to PostgreSQL later

Set `DATABASE_URL` in `.env` (or in your host's environment variables panel)
to a PostgreSQL connection string, e.g.:

```
DATABASE_URL=postgresql://user:password@localhost:5432/rentora
```

`psycopg2-binary` is already in `requirements.txt`, so no extra install step
is needed. URLs in the older `postgres://` form (used by Render, Heroku, and
similar platforms) are normalized automatically — you don't need to edit them.

**Why this matters for deployment:** most hosting platforms rebuild your
app's container/filesystem on every deploy or restart. A local SQLite file
does not survive that — it gets wiped, so your data resets. Postgres runs as
a separate, persistent service, so it's the right choice for anything beyond
local development.

## Switching to Cloudinary later

Set `UPLOAD_STORAGE_BACKEND=cloudinary` and the three `CLOUDINARY_*`
variables in `.env` (from your [Cloudinary dashboard](https://cloudinary.com/console)).
The `cloudinary` package is already in `requirements.txt`. No route or
template changes are needed — every upload route already calls
`save_image()` / `save_video()` from `utils/storage.py`, which switches
backends automatically based on this one setting.

Uploaded images are automatically capped at 1600x1600 and served through
Cloudinary's automatic format/quality optimization, so listing photos stay
sharp and load fast without the lister needing to resize anything.

**This matters for the same reason as the database:** local disk storage
does not survive a redeploy on most hosts, so property photos would vanish
after every deploy unless stored externally.

## Deploying

1. Push the code to a host that runs Python web apps (Render, Railway,
   Fly.io, a VPS, etc.).
2. Provision a Postgres database on that host (or an external one) and set
   `DATABASE_URL`.
3. Create a Cloudinary account (free tier is enough to start) and set
   `UPLOAD_STORAGE_BACKEND=cloudinary` plus the three `CLOUDINARY_*` vars.
4. Set `FLASK_ENV=production` and a strong random `SECRET_KEY`.
5. Set the start command to `gunicorn app:app` (already declared in the
   included `Procfile` for platforms that read it automatically).
6. Deploy. Tables are created automatically on first boot.

## Notes

- Passwords are hashed with Werkzeug; plain-text passwords are never stored.
- Ownership is always verified server-side — a lister cannot edit or delete
  another lister's properties, and dashboards are role-gated.
- Every state-changing form is protected with a CSRF token (Flask-WTF).
- WhatsApp contact links are generated from the lister's stored phone number
  using the `wa.me` format, normalized for Nigerian numbers.
