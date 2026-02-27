# Software Design: User Authentication

## 1. Sequence Diagram — Sign-In Flow

```mermaid
sequenceDiagram
    participant U as User
    participant B as Browser
    participant R as URL Router
    participant L as LoginView
    participant F as AuthenticationForm
    participant DB as Database
    participant M as Middleware

    U->>B: Navigate to / (protected)
    B->>R: GET /
    R->>M: Request
    M->>L: (delegates to home view)
    Note over M: AuthenticationMiddleware checks session
    M-->>B: 302 Redirect to /accounts/login/?next=/

    U->>B: Enter credentials, submit
    B->>R: POST /accounts/login/
    R->>L: LoginView receives request
    L->>F: Bind POST data to AuthenticationForm
    F->>DB: Query User by username
    DB-->>F: User record
    F->>F: Validate password hash
    alt Valid credentials
        F-->>L: Valid form
        L->>L: Create session
        L-->>B: 302 Redirect to next (e.g. /)
    else Invalid credentials
        F-->>L: Invalid form
        L->>L: Re-render template with errors
        L-->>B: 200 Login form with error message
    end
```

## Mermaid Editor Link

https://mermaid.ai/d/6dcc0e45-30a2-4715-a97c-ca0ab9e6c916

---

## 2. Component Diagram — Architecture

```mermaid
flowchart TB
    subgraph Presentation
        BT[Base Template]
        LT[Login Template]
        HT[Home Template]
        BT --> LT
        BT --> HT
    end

    subgraph Routing
        URL[URL Router]
    end

    subgraph Application
        HV[Home View]
        AV[Django Auth Views]
    end

    subgraph Infrastructure
        AM[AuthenticationMiddleware]
        SM[SessionMiddleware]
        CSRF[CsrfViewMiddleware]
    end

    subgraph Django Auth
        LV[LoginView]
        LogV[LogoutView]
        Form[AuthenticationForm]
        User[(User Model)]
    end

    subgraph Storage
        DB[(SQLite)]
    end

    Presentation --> URL
    URL --> HV
    URL --> AV
    AV --> LV
    AV --> LogV
    LV --> Form
    Form --> User
    User --> DB
    Infrastructure --> Application
```

## Mermaid Editor Link

https://mermaid.ai/d/891c1d47-b790-4b5a-a6bb-694d9d4fe341

---

## 3. Component Responsibilities, Interactions, and Data Flow

### Component Responsibilities

| Component                    | Responsibility                                                                                                                    |
|------------------------------|-----------------------------------------------------------------------------------------------------------------------------------|
| **Base Template**            | Shared layout (navbar, dark theme), logout button, content block for child templates                                              |
| **Login Template**           | Renders sign-in form with username/password fields, displays validation errors, includes CSRF token and `next` hidden field       |
| **Home Template**            | Protected welcome content, extends base template                                                                                  |
| **URL Router**               | Maps URLs to views: `/` → home, `/accounts/login/` → LoginView, `/accounts/logout/` → LogoutView                                  |
| **Home View**                | Renders home template; requires authentication via `@login_required`                                                              |
| **LoginView**                | Serves GET (login form) and POST (credential validation); creates session on success; redirects to `next` or `LOGIN_REDIRECT_URL` |
| **LogoutView**               | Accepts POST, destroys session, redirects to `LOGOUT_REDIRECT_URL`                                                                |
| **AuthenticationForm**       | Validates username/password against User model; raises `ValidationError` for invalid credentials                                  |
| **AuthenticationMiddleware** | Attaches `request.user` from session; enables `@login_required` to redirect unauthenticated requests                              |
| **SessionMiddleware**        | Manages session cookies and session storage                                                                                       |

### Interactions and Data Flow

1. **Unauthenticated access to protected route**: Request hits `AuthenticationMiddleware` → no session user →
   `@login_required` redirects to `LOGIN_URL` with `?next=/`.

2. **Sign-in request**: Browser POSTs credentials to LoginView. Form binds data and validates against the database. On
   success, LoginView calls `auth.login(request, user)`, which creates a session. Response is a redirect. On failure,
   the form re-renders with `non_field_errors`.

3. **Logout**: Browser POSTs to LogoutView with CSRF token. View calls `auth.logout(request)`, clearing the session.
   Redirect follows `LOGOUT_REDIRECT_URL`.

4. **Data flow**: Credentials flow from browser → form → User model (password checked via `check_password`). Session ID
   is stored in a cookie; session data is stored server-side (database or cache). No credentials are stored in the
   session; only the user ID links the session to the User record.

---

## 4. How the Design Supports Usability, Reliability, and Maintainability

**Usability.** The design separates presentation (templates) from logic (views and forms). Users see a simple login form
with clear labels and error messages. The `next` parameter returns them to the page they tried to access before login.
The navbar logout button is visible when logged in and hidden when not, reducing confusion. The dark theme is applied
consistently across base and child templates.

**Reliability.** Django’s built-in auth provides well-tested, secure behavior: password hashing, CSRF protection, and
session handling. The `AuthenticationMiddleware` guarantees `request.user` is always set. Using `@login_required` on the
home view enforces access control at the view layer. The `seed_user` management command gives a repeatable way to create
test users, and automated tests cover the main flows (login, logout, redirects, invalid credentials).

**Maintainability.** The structure follows Django conventions: URL routing in `urls.py`, views in `views.py`, templates
in a shared `templates/` directory. Reusing Django’s auth views (`django.contrib.auth.urls`) instead of custom
implementations reduces code to maintain. Configuration (redirect URLs, login URL) lives in `settings.py`, so behavior
can change without modifying view code. The component diagram clarifies how templates, views, middleware, and auth fit
together, which helps future changes and onboarding.
