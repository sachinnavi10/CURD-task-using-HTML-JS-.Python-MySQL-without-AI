# Python Full-Stack Project Interview Questions and Answers

This guide covers this HTML/CSS/JavaScript + FastAPI + MySQL project and common Python full-stack interview topics. Answers are intentionally concise; use them as a starting point and explain your own implementation in an interview.

## Questions about this project

### 1. What does this application do?

It is a single-page user manager. HTML and CSS provide the interface, JavaScript sends asynchronous requests with `fetch()`, FastAPI exposes REST endpoints, and MySQL stores the records in `curd_python.users`.

### 2. What does CRUD mean?

CRUD means Create, Read, Update, and Delete. This app maps those operations to `POST`, `GET`, `PUT`, and `DELETE` HTTP methods.

### 3. Why is there an `id` column when the requested user fields are first name, last name, email, and password?

The auto-increment primary key provides a stable identifier for targeting one record in read, update, and delete routes. Names and email addresses are data fields; the email can be changed, but a primary key should stay stable.

### 4. What is the role of `main.py`?

It creates the FastAPI application, mounts static files, serves the page at `/`, defines Pydantic request models, and maps HTTP routes to functions in `db.py`.

### 5. Why put the SQL in `db.py` instead of writing it in each route?

It separates HTTP handling from database work. The endpoint focuses on request/response behavior, while `db.py` owns connection creation and SQL. That makes each part easier to understand, test, and debug.

### 6. How does FastAPI validate incoming data?

The route declares a Pydantic model such as `UserCreate`. FastAPI parses the JSON body and checks field constraints before calling the endpoint. Invalid input gets a `422` response.

### 7. How does the browser communicate with the server?

The page's JavaScript calls relative paths such as `/api/users` using `fetch()`. Since FastAPI serves both the HTML and API on the same origin, this setup does not require separate CORS configuration.

### 8. Why can’t the page perform CRUD when opened with `file://`?

Opening a file directly does not run the FastAPI server. Relative API requests are not sent to the app, and browser file-origin restrictions apply. The page must be opened at `http://127.0.0.1:8000/`.

### 9. How are SQL injection risks reduced?

The MySQL connector receives SQL placeholders (`%s`) and a separate tuple of values. User input is not joined into SQL text. Database identifiers should not be dynamically composed from user input.

### 10. How does the app handle duplicate email addresses?

The database has a unique index on `emailId`, so the rule is enforced even if two requests arrive at nearly the same time. The database duplicate-key error is converted into an application error and the API returns `409 Conflict`.

### 11. What happens when a requested user does not exist?

The API returns `404 Not Found` for single-user reads, updates, or deletes when the requested ID is not in the database.

### 12. What happens to passwords?

The app hashes a password with a random salt using PBKDF2-HMAC-SHA256 before inserting or changing it. Queries that return user records intentionally select only `id`, `firstName`, `lastName`, and `emailId`. The project has no login/password verification feature.

### 13. Why does the password field use a salted hash?

If the database is exposed, a salted hash does not reveal the original password directly. Different salts also make identical passwords have different stored values. For production authentication, use a well-reviewed password-hashing library such as Argon2id or bcrypt and implement verification, login, reset, and rate-limiting flows.

### 14. Why does the update endpoint allow a blank password?

The UI supports changing other fields without changing the existing password. When the password is blank, the SQL update does not include the password column. If a password is provided, it is hashed before saving.

### 15. Why use parameterized SQL and a unique index together?

They solve different problems. Parameterized queries separate values from SQL syntax to prevent injection. The unique index enforces data integrity at the database, including concurrent requests.

### 16. Why call `commit()` after an insert, update, or delete?

The change is part of a transaction. `commit()` asks MySQL to make the transaction's changes durable. Without it, a connection may roll back uncommitted changes when it closes.

### 17. Why close cursors and connections in `finally`?

The `finally` block runs whether the query succeeds or raises an exception, helping avoid leaked database resources.

### 18. What are the main HTTP error codes used by this project?

- `404`: the requested user does not exist.
- `409`: the email address is already in use.
- `422`: the request body fails validation.
- `503`: a database operation failed or the database is unavailable.

### 19. What would you improve before deploying this project publicly?

Use a non-root MySQL account, secure secret management, HTTPS, production-grade password hashing and password verification, CSRF/authentication protections where applicable, rate limits, structured logging, migrations, tests, and a production server configuration. Avoid exposing detailed internal database errors to clients.

### 20. How would you test this application?

Test validation and HTTP responses for each route, test the database layer with a temporary/test database, and test the browser flows for create/edit/delete. Mock database dependencies for focused endpoint tests, and include integration tests against MySQL to verify schema and SQL behavior.

## Common Python questions

### 21. What is the difference between a list and a tuple?

A list is mutable; its elements can be added, removed, or replaced. A tuple is immutable after creation. Use a list for a collection that changes and a tuple for a fixed group of values.

### 22. What is the difference between `==` and `is`?

`==` compares values for equality. `is` checks whether two references point to the same object. Use `is None` to check for `None`.

### 23. What are mutable and immutable objects?

Mutable objects can be changed in place, such as lists and dictionaries. Immutable objects cannot be changed in place, such as strings, integers, and tuples. This distinction matters when objects are shared or used as default arguments.

### 24. Why should mutable default arguments generally be avoided?

Default argument expressions are evaluated once when the function is defined. A default list or dictionary can therefore be shared between calls. Use `None` as the default and create a new object inside the function.

```python
def append_item(item, items=None):
    if items is None:
        items = []
    items.append(item)
    return items
```

### 25. What is a decorator?

A decorator is a callable that wraps or modifies another callable. It is often used for cross-cutting behavior such as authorization, logging, caching, or route registration. FastAPI's `@app.get(...)` and `@app.post(...)` decorators register endpoint functions.

### 26. What is a generator?

A generator produces values lazily, usually with `yield`, instead of building and returning a complete collection at once. This can reduce memory use for large or streaming workloads.

### 27. What is a virtual environment?

A virtual environment isolates a project's Python packages from other projects and the global interpreter. It helps keep dependency versions reproducible.

### 28. What is exception handling?

`try` runs code that may fail, `except` handles a matching error, `else` runs if no exception occurred, and `finally` runs during cleanup whether or not an exception occurred.

### 29. What is a context manager?

A context manager sets up and cleans up a resource around a block, commonly used with `with`. File objects are a common example. It helps ensure cleanup even if an exception occurs.

### 30. What is the GIL?

The Global Interpreter Lock in standard CPython allows only one thread at a time to execute Python bytecode within a process. Threads can still be useful for I/O-bound concurrency. CPU-bound parallel work often benefits from processes or native code that releases the GIL.

### 31. What is the difference between synchronous and asynchronous code?

Synchronous code generally waits for an operation to finish before proceeding. Asynchronous code can yield control while waiting for I/O so another task can run. Async is useful for high-concurrency I/O workloads, but it does not automatically make CPU-heavy work faster.

## Common REST, database, and web questions

### 32. What makes an API RESTful?

A REST-style API exposes resources through URLs and uses standard HTTP methods and status codes. For example, `/api/users/12` identifies a user and `DELETE` requests removal. REST is an architectural style; following it does not automatically guarantee every REST constraint.

### 33. What is the difference between `PUT` and `PATCH`?

`PUT` commonly replaces a resource representation, while `PATCH` applies a partial change. This project's `PUT` takes all profile fields and treats the password as optional to preserve its existing value when omitted.

### 34. What do idempotent and safe mean for HTTP methods?

A safe method is intended not to change server state; `GET` is the standard example. An idempotent method has the same intended effect when repeated; `PUT` and `DELETE` are generally idempotent. `POST` is not generally idempotent.

### 35. What is a database index?

An index is an auxiliary structure that can speed up lookups and enforce uniqueness, at the cost of extra storage and slower writes. This project uses a primary-key index for `id` and a unique index for `emailId`.

### 36. What is a transaction?

A transaction groups database operations into a unit of work. ACID describes common transaction properties: atomicity, consistency, isolation, and durability. This app commits each write operation.

### 37. What is CORS?

Cross-Origin Resource Sharing is a browser security mechanism governing requests from one origin to another. This application serves the page and API from one origin, so the normal flow is same-origin.

### 38. What is the difference between authentication and authorization?

Authentication determines who a user is. Authorization determines what that authenticated identity is allowed to do. This CRUD demo does not implement either for visitors and should not be exposed as a public user-management service as-is.

### 39. What is XSS, and how can frontend code reduce risk?

Cross-site scripting occurs when untrusted content is interpreted as executable HTML or script. Render user-controlled text using `textContent` rather than injecting it as HTML. Also use context-appropriate output handling and a Content Security Policy in production.

### 40. How should application secrets be managed?

Keep secrets out of source control. Load them from environment variables for local development and from an appropriate secret manager or protected deployment configuration in production. Rotate them if they are exposed.

### 41. What is responsive design?

Responsive design adapts layout and controls to different screen sizes. This project's CSS uses flexible widths, CSS Grid, and a media query for smaller screens.

## Quick project walkthrough for an interview

> “The browser renders a single-page user interface. JavaScript sends JSON requests to FastAPI on the same origin. FastAPI validates input using Pydantic, then calls a small database module. That module uses parameterized MySQL statements against `curd_python.users`, commits writes, and excludes password hashes from returned user records. The API reports validation, duplicate-email, missing-user, and database errors with HTTP status codes.”

## Accuracy and security notes

- This demo stores passwords as salted PBKDF2 hashes but does not implement login or password verification.
- Hashing alone is not a complete authentication system. Use a vetted password-hashing package and complete authentication controls for production.
- The default MySQL connection is intended for local development. Configure a least-privilege database account and protect credentials before deployment.
