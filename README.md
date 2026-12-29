# Single-page User CRUD

A small REST API project using FastAPI, MySQL, HTML, CSS, and JavaScript. It lets you create, view, edit, and delete users from one page.

## Setup

1. Install Python 3.10+ and MySQL Server.
2. Create and activate a virtual environment:
   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
3. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
4. Create the `curd_python` database and `users` table using `schema.sql`.
5. Set the MySQL connection environment variables if your local credentials differ from the defaults.
6. Start the server:
   ```powershell
   uvicorn main:app --reload
   ```
7. Open `http://127.0.0.1:8000/`. The page and REST API are served by the same app.

Full MySQL setup, configuration, API routes, and troubleshooting instructions are in [db.md](db.md).
