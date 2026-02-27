# SDC 307 NMS

A Django application with user authentication. Users sign in to access protected content and can log out from the navbar.

## Overview

- **Sign in** at `/accounts/login/` with username and password
- **Home page** at `/` (protected; requires authentication)
- **Log out** via the navbar button when signed in
- **Dark theme** applied consistently across the app

The project uses Django's built-in auth, SQLite for development, and includes a `seed_user` management command for creating development users. Docker support is included for containerized deployment.

## Screenshots

**Login**

![Login page](docs/login-page.png)

**Home (signed in)**

![Home page](docs/home-page.png)

## Design

**Sequence diagram — sign-in flow**

![Sequence diagram](docs/sequence-diagram.png)

**Component diagram — architecture**

![Component diagram](docs/component-diagram.png)

## Getting Started

**Local**
```bash
uv sync
uv run python manage.py migrate
uv run python manage.py seed_user
uv run python manage.py runserver
```

Sign in with `devuser` / `devpass123`.

**Docker**
```bash
docker compose up
```

Access at http://127.0.0.1:8000.
