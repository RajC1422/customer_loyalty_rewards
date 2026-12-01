# Architecture

## Stack choice

- **Python + Flask:** lightweight web framework that is easy to understand, demonstrate, and extend.
- **SQLite:** relational database with transactions and constraints, requiring no separate server for local evaluation.
- **Werkzeug security:** password hashing and verification.
- **Bootstrap 5:** responsive interface without a frontend build step.
- **unittest:** included with Python, so automated tests need no additional test framework.

## Main components

1. Browser pages: home, registration, customer login, customer dashboard, admin login, admin dashboard, code manager.
2. Flask routes: validate input, enforce session access, apply business rules, and render templates.
3. Database layer: parameterized SQL queries, foreign keys, transactions, and uniqueness constraints.
4. Reward-code service logic: hash supplied codes, verify unused status, atomically mark redeemed, add points, and write an audit event.

## Data model

- `customers`: customer profile, unique email, password hash, points balance.
- `reward_codes`: SHA-256 code hash, point value, status, optional redeemer and redemption time.
- `redemptions`: immutable claim record; `reward_code_id` is unique so one code cannot be claimed twice.
- `admin_events`: basic audit trail for code generation, disabling, and redemption.

## Entity relationship diagram

```mermaid
erDiagram
    CUSTOMERS ||--o{ REDEMPTIONS : makes
    REWARD_CODES ||--o| REDEMPTIONS : consumed_by
    CUSTOMERS ||--o{ REWARD_CODES : redeems
    CUSTOMERS {
        int id PK
        string name
        string email UK
        string password_hash
        int points
    }
    REWARD_CODES {
        int id PK
        string code_hash UK
        int points
        string status
        int redeemed_by FK
        datetime redeemed_at
    }
    REDEMPTIONS {
        int id PK
        int customer_id FK
        int reward_code_id FK UK
        int points_awarded
        datetime redeemed_at
    }
    ADMIN_EVENTS {
        int id PK
        string event
        string details
        datetime created_at
    }
```

## Redemption sequence

```mermaid
sequenceDiagram
    actor Customer
    participant Web as Flask application
    participant DB as SQLite database
    Customer->>Web: Submit code while signed in
    Web->>Web: Normalize code and calculate SHA-256
    Web->>DB: Begin immediate transaction
    Web->>DB: Find matching code hash
    DB-->>Web: Code status and points
    Web->>DB: Conditional update unused → redeemed
    Web->>DB: Add points and redemption record
    Web->>DB: Add audit event and commit
    Web-->>Customer: Success and updated points
```

## Purchase proof and fraud considerations

The customer reads a unique code from inside the product box. The server stores only a hash of the code. On redemption, the application uses a transaction and conditional state update; repeated claims fail. The redemption table's unique constraint adds another guard against duplicate claims. In a real factory, codes must be generated securely, printed under controlled conditions, and placed inside sealed packaging. Production should add rate limiting, HTTPS, CSRF protection, email verification, and operational monitoring.
