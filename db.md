# Configure and run the User CRUD project

This project serves a single HTML page and its REST API from the same FastAPI server. The page is at `/`; the API uses `/api/users`. No frontend web server or separate API URL is needed.

## Requirements

- Python 3.10 or newer
- MySQL Server 8.x
- A MySQL account that can create/use the `curd_python` database (or an existing database with the same schema)

## 1. Create the database and table

From the project directory, run the schema script using the MySQL command-line client:

```powershell
mysql -u root -p < schema.sql
```

Enter the MySQL password when prompted. The script creates database `curd_python` and table `users`. It is safe to run again; it does not delete existing data.

Equivalent SQL, suitable for MySQL Workbench:

```sql
CREATE DATABASE IF NOT EXISTS curd_python
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE curd_python;

CREATE TABLE IF NOT EXISTS users (
    id INT UNSIGNED NOT NULL AUTO_INCREMENT,
    firstName VARCHAR(100) NOT NULL,
    lastName VARCHAR(100) NOT NULL,
    emailId VARCHAR(254) NOT NULL,
    `password` VARCHAR(255) NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uq_users_emailId (emailId)
);
```

The `id` column is the primary key needed to identify one user for edit/delete. `emailId` is unique. The `password` column contains a salted PBKDF2 hash, never the original password.

## 2. Install and configure Python

In PowerShell, from the project directory:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

If PowerShell prevents environment activation, either allow it for the current terminal according to your organization's policy, or run the commands directly with `.\.venv\Scripts\python.exe` and `.\.venv\Scripts\uvicorn.exe`.

The app's default local connection is host `127.0.0.1`, port `3306`, user `root`, empty password, database `curd_python`. Set environment variables before starting the server when your MySQL credentials differ:

```powershell
$env:DB_HOST = "127.0.0.1"
$env:DB_PORT = "3306"
$env:DB_USER = "root"
$env:DB_PASSWORD = "your-mysql-password"
$env:DB_NAME = "curd_python"
```

Use your own MySQL password; do not put real credentials into source files.

## 3. Run the application

```powershell
uvicorn main:app --reload
```

Open **http://127.0.0.1:8000/**. The page loads its CSS and JavaScript from `/static/` and sends requests to the same origin at `/api/users`, so there is no cross-origin URL configuration or form redirection.

Interactive API documentation is available at **http://127.0.0.1:8000/docs**.

## Single-page operations

- **Create:** Enter all fields and choose **Add user**.
- **Read:** The user directory loads automatically; **Refresh list** reloads it.
- **Update:** Choose **Edit**, change the fields, then choose **Save changes**. Leave password blank to retain the current password.
- **Delete:** Choose **Delete** and confirm.

Passwords must contain at least 8 characters. The API never includes password values or password hashes in responses. Email addresses must be unique.

## REST endpoints

| Method | Path | Purpose |
| --- | --- | --- |
| `GET` | `/api/users` | List users |
| `GET` | `/api/users/{user_id}` | Get one user |
| `POST` | `/api/users` | Create user (JSON body) |
| `PUT` | `/api/users/{user_id}` | Update user (JSON body) |
| `DELETE` | `/api/users/{user_id}` | Delete user |

Example create request:

```json
{
  "firstName": "Ada",
  "lastName": "Lovelace",
  "emailId": "ada@example.com",
  "password": "a-long-password"
}
```

## Troubleshooting

- **Page does not open:** Confirm Uvicorn is running, then use exactly `http://127.0.0.1:8000/`.
- **API returns a database error:** Confirm MySQL Server is running, the `curd_python` database and `users` table exist, and `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, and `DB_NAME` match your MySQL setup. Restart Uvicorn after changing the variables.
- **Duplicate email:** Each user must have a different `emailId`; the API returns HTTP `409`.
- **User not found:** The ID may have been deleted. Refresh the list and retry.
- **Port already in use:** Start on another port, for example `uvicorn main:app --reload --port 8001`, then open `http://127.0.0.1:8001/`.
- **JavaScript/static files fail to load:** Open the page through the FastAPI URL, not by opening `static/index.html` directly from the file system.
