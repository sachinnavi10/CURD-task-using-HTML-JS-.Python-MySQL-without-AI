# User CRUD REST API

A beginner-friendly, single-page CRUD project built with **HTML, CSS, JavaScript, Python, FastAPI, and MySQL**. The browser page and REST API are served from one FastAPI application, so the frontend can call same-origin `/api/...` endpoints without a separate frontend server.

> **Database name:** `curd_python`
> **MySQL table:** `users`

## Features

- Create, list, update, and delete users from one page.
- FastAPI request validation and interactive API docs.
- Simple MySQL queries using parameterized values.
- Unique email constraint and useful HTTP error responses.
- Passwords stored as salted PBKDF2 hashes; password fields/hashes are not returned by the API.
- Update a user without changing their password by leaving the password field blank.

## Requirements

- Python 3.10+
- MySQL Server, including the MySQL service provided by XAMPP
- A MySQL account that can create/use `curd_python`

## Installation and run

### 1. Start MySQL

If using XAMPP, open the XAMPP Control Panel and start **MySQL**. Confirm that its port matches the configured `DB_PORT` (the default is `3306`). Apache is not required for this app.

### 2. Create the database

From the repository folder, import `schema.sql` using the MySQL CLI:

```powershell
mysql -u root -p < schema.sql
```

For a default XAMPP root account with no password, press Enter when prompted. Or open phpMyAdmin, select **Import**, and import `schema.sql`.

The script creates `curd_python` and its `users` table if they do not already exist. It does not erase existing data. The table includes an auto-increment `id` key for selecting a user to edit or delete.

### 3. Create a Python environment and install packages

In PowerShell, from the project folder:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

If PowerShell blocks activation, run the virtual environment executables directly:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

### 4. Configure the MySQL connection

The default settings are host `127.0.0.1`, port `3306`, user `root`, empty password, and database `curd_python`. Set environment variables before starting Uvicorn if your MySQL account differs:

```powershell
$env:DB_HOST = "127.0.0.1"
$env:DB_PORT = "3306"
$env:DB_USER = "root"
$env:DB_PASSWORD = "your-mysql-password"
$env:DB_NAME = "curd_python"
```

Do not store real credentials in source code or commit them to Git.

### 5. Start and open the application

```powershell
py -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```

Open **http://127.0.0.1:8000/**. Do not open `static/index.html` directly from File Explorer for CRUD; `file://` pages cannot call this API. FastAPI's interactive API documentation is at **http://127.0.0.1:8000/docs**.

## Project layout

```text
.
├── main.py             # FastAPI app, validation models, and REST endpoints
├── db.py               # MySQL connection, CRUD queries, and password hashing
├── schema.sql          # Creates curd_python.users
├── requirements.txt    # Python dependencies
├── db.md               # Detailed database setup and troubleshooting
└── static/
    ├── index.html      # Single-page form and user list
    ├── app.js          # Fetch calls and page interactions
    └── styles.css      # Page layout and responsive styles
```

## How it works

1. `main.py` serves `static/index.html` at `/` and mounts CSS/JavaScript under `/static`.
2. The page uses JavaScript `fetch()` to call the same server's `/api/users` routes.
3. FastAPI validates JSON request bodies with Pydantic models.
4. `db.py` opens a MySQL connection, executes parameterized SQL, and commits writes.
5. API responses omit the password column.

### Example: validated request model and create endpoint

This is the same pattern used in `main.py`:

```python
class UserCreate(BaseModel):
    firstName: str = Field(min_length=1, max_length=100)
    lastName: str = Field(min_length=1, max_length=100)
    emailId: str = Field(min_length=3, max_length=254)
    password: str = Field(min_length=8, max_length=128)


@app.post("/api/users", status_code=status.HTTP_201_CREATED)
def add_user(user: UserCreate):
    user_id = db.create_user(
        user.firstName, user.lastName, user.emailId, user.password
    )
    return db.get_user(user_id)
```

FastAPI parses and validates the incoming JSON before calling the endpoint. Invalid fields receive a `422 Unprocessable Entity` response.

### Example: parameterized MySQL insert

The values are passed separately from the SQL, rather than concatenated into a query:

```python
cursor.execute(
    """
    INSERT INTO users (firstName, lastName, emailId, `password`)
    VALUES (%s, %s, %s, %s)
    """,
    (first_name, last_name, email, hash_password(password)),
)
connection.commit()
```

### Example: frontend API request

`static/app.js` sends JSON to the API without reloading or navigating away from the page:

```javascript
await fetch("/api/users", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify(user),
});
```

The same page also uses `GET` to load users, `PUT` to update, and `DELETE` to remove.

## REST endpoints

| Method | Path | Purpose | Typical success |
| --- | --- | --- | --- |
| `GET` | `/api/users` | List users | `200 OK` |
| `GET` | `/api/users/{user_id}` | Get one user | `200 OK` |
| `POST` | `/api/users` | Create user | `201 Created` |
| `PUT` | `/api/users/{user_id}` | Update user | `200 OK` |
| `DELETE` | `/api/users/{user_id}` | Delete user | `204 No Content` |

### Example JSON body

```json
{
  "firstName": "Ada",
  "lastName": "Lovelace",
  "emailId": "ada@example.com",
  "password": "a-long-password"
}
```

### Example PowerShell API request

```powershell
$body = @{
  firstName = "Ada"
  lastName = "Lovelace"
  emailId = "ada@example.com"
  password = "a-long-password"
} | ConvertTo-Json

Invoke-RestMethod `
  -Uri "http://127.0.0.1:8000/api/users" `
  -Method Post `
  -ContentType "application/json" `
  -Body $body
```

## Troubleshooting

- **`ERR_CONNECTION_REFUSED`:** Start the server from the project folder with `py -m uvicorn main:app --host 127.0.0.1 --port 8000 --reload`.
- **API returns `503`:** Make sure XAMPP MySQL is running and `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, and `DB_NAME` match your MySQL setup. Confirm that `curd_python.users` exists.
- **Duplicate email (`409`):** Each user must use a unique `emailId`.
- **Validation error (`422`):** Check required values and field-length limits. The browser also checks email format, and new passwords must be at least 8 characters.
- **Page looks broken when opened from disk:** Use `http://127.0.0.1:8000/` rather than opening the HTML file directly.
- **Port 8000 is occupied:** Run `py -m uvicorn main:app --host 127.0.0.1 --port 8001 --reload` and open `http://127.0.0.1:8001/`.

More database details are in [db.md](db.md). Interview preparation questions and answers are in [interview_questions.md](interview_questions.md).
