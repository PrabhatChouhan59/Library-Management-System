# Library Management System

A beginner-friendly full-stack Library Management System built with **Python, Django, PostgreSQL, Docker, and Bootstrap**. It provides a simple catalogue for readers and a dashboard for library staff to manage books and lending activity.

## What the project does

A library can use this application to keep track of its books, registered members, and book loans. Members can create an account, browse the catalogue, borrow available books, see their due dates, and return books. Librarians can add and edit books, issue books to members, and review recent loans from a dashboard.

The Django Admin site is also enabled so staff can manage the underlying records directly.

## Main features

- **Book catalogue:** browse and search by title, author, category, or ISBN.
- **Member accounts:** members can register and log in with Django authentication.
- **Role-based access:** member pages and librarian pages have separate access checks.
- **Book borrowing:** stock is reduced when a loan is created.
- **Book returns:** stock is restored when a loan is returned.
- **Loan tracking:** each loan stores its member, book, issue date, due date, and return date.
- **Automatic fine calculation:** overdue fine is calculated from the number of days after the due date.
- **Librarian dashboard:** shows book, member, active-loan, and overdue-loan counts.
- **Django Admin:** manage books, members, and loans through `/admin/`.
- **Docker setup:** Docker Compose starts the Django application and PostgreSQL database together.

## Technology used

| Technology | Purpose |
| --- | --- |
| Python | Main programming language |
| Django | Backend framework, authentication, ORM, forms, and admin |
| PostgreSQL | Relational database when running with Docker Compose |
| Bootstrap 5 | Responsive user interface |
| Docker | Container image for the application |
| Docker Compose | Runs the application and database together |

## Project structure

```text
library_management_system/
├── config/
│   ├── __init__.py
│   ├── asgi.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── library/
│   ├── fixtures/
│   │   └── sample_books.json
│   ├── migrations/
│   │   └── 0001_initial.py
│   ├── static/library/
│   │   └── style.css
│   ├── templates/
│   │   ├── library/
│   │   │   ├── base.html
│   │   │   ├── book_detail.html
│   │   │   ├── book_form.html
│   │   │   ├── book_list.html
│   │   │   ├── issue_loan.html
│   │   │   ├── librarian_dashboard.html
│   │   │   └── my_loans.html
│   │   └── registration/
│   │       ├── login.html
│   │       └── register.html
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── decorators.py
│   ├── forms.py
│   ├── models.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
├── .dockerignore
├── .env.example
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── manage.py
└── requirements.txt
```

## Database design

The project has three application models:

- **Book:** stores title, author, ISBN, category, total copies, and available copies.
- **Member:** extends a Django user with contact information and a role (`member` or `librarian`).
- **Loan:** connects one member to one book and stores issue, due, and return dates. It also records whether a fine has been paid.

Django's built-in `User` model handles passwords and sessions. The `Member` model has a one-to-one relationship with a user. A `Loan` has foreign keys to both `Member` and `Book`.

## Business rules

The default settings are intentionally simple and can be changed using environment variables:

| Rule | Default |
| --- | ---: |
| Standard loan period | 14 days |
| Fine per overdue day | ₹5.00 |
| Maximum active loans per member | 5 |

Fine calculation:

```text
fine = overdue days × daily fine rate
```

For example, returning a book 3 days after its due date results in a fine of ₹15 when the daily rate is ₹5. The fine is calculated when the loan is viewed; the project does not currently include an online payment gateway or a fine-payment workflow.

## Requirements

For the Docker setup, install:

- Docker Engine or Docker Desktop
- Docker Compose v2 (`docker compose` command)

For a local run without Docker:

- Python 3.10 or newer
- pip

## Run with Docker (recommended)

1. Open a terminal in the project folder.
2. Copy the example environment file:

   ```bash
   cp .env.example .env
   ```

3. Review `.env` and change the example database password and Django secret key.
4. Build and start the containers:

   ```bash
   docker compose up --build
   ```

5. Open the application:

   - Website: <http://localhost:8000/>
   - Django Admin: <http://localhost:8000/admin/>

The first start may take a little longer because Docker needs to download the Python and PostgreSQL images. Database migrations run automatically when the web container starts.

### Create an administrator account

Open a second terminal in the project folder and run:

```bash
docker compose exec web python manage.py createsuperuser
```

Follow the prompts. Use this account to sign in at `/admin/`.

### Create a librarian account

1. Sign in to `/admin/` using the superuser account.
2. Under **Users**, add a user and enable **Staff status** if that person also needs Django Admin access.
3. Under **Members**, add a member record for that user and set **Role** to `Librarian`.
4. The librarian can now open the **Librarian** page in the main application.

A regular visitor can register from the website. New registrations automatically receive the `Member` role.

To load a few sample books into an empty database, run:

```bash
docker compose exec web python manage.py loaddata sample_books
```

For a local non-Docker run, use `python manage.py loaddata sample_books` instead.

### Stop the application

Press `Ctrl + C` in the terminal running Compose, then run:

```bash
docker compose down
```

To stop the containers and also delete the PostgreSQL data volume, run:

```bash
docker compose down -v
```

**Warning:** `-v` permanently deletes the database data stored in the Compose volume.

## Run locally without Docker

The local setup uses SQLite by default so you can try the application without installing PostgreSQL.

```bash
# 1. Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate       # Linux/macOS
# .venv\Scripts\activate       # Windows PowerShell

# 2. Install dependencies
pip install -r requirements.txt

# 3. Apply migrations
python manage.py migrate

# 4. Create an admin user
python manage.py createsuperuser

# 5. Start the development server
python manage.py runserver
```

Then visit <http://127.0.0.1:8000/>. Docker Compose is the normal project setup when you specifically want to run it with PostgreSQL.

## Run tests

With Docker running:

```bash
docker compose exec web python manage.py test
```

For the local setup:

```bash
python manage.py test
```

The included tests cover overdue fine calculation and basic member borrowing behaviour.

## Useful commands

```bash
# Check Django configuration
python manage.py check

# Create a new migration after changing a model
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Open a Django shell
python manage.py shell
```

When using Docker, add `docker compose exec web` before these commands.

## Notes and current limitations

- This is a learning and portfolio project. The built-in Django development server is used in the Docker configuration; it should be replaced with a production WSGI/ASGI server before a real deployment.
- The fine amount is calculated automatically, but paying or recording a fine payment is not implemented as a complete workflow.
- Bootstrap is loaded from a CDN, so the browser needs internet access to load Bootstrap styling.
- The default values in `.env.example` are for local development only. Use strong secrets and database credentials outside a local machine.

## Possible improvements

- Add pagination and export of loan records.
- Add a fine payment and receipt workflow.
- Add email reminders before and after due dates.
- Add a reservation queue for books that are not available.
- Add a production deployment configuration with Gunicorn, static-file serving, and HTTPS.

## License

This project is provided for learning and portfolio use. You may modify it for your own use.
