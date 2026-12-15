# ER diagram

```mermaid
erDiagram
    USERS ||--o{ OFFERS : "posts (baker)"
    USERS ||--o{ RESERVATIONS : "reserves (customer)"
    OFFERS ||--o{ RESERVATIONS : "has"

    USERS {
        int id PK
        varchar email UK
        varchar full_name
        varchar password_hash "Argon2"
        varchar role "owner | baker | cashier | customer"
        timestamptz created_at
    }

    OFFERS {
        int id PK
        int baker_id FK
        varchar title
        text description
        varchar image
        int original_price "CHECK > 0"
        int discount_price "CHECK 0 < x < original_price"
        int total_portions "CHECK > 0"
        int available_portions "CHECK 0 <= x <= total_portions"
        timestamptz pickup_deadline
        timestamptz created_at
    }

    RESERVATIONS {
        int id PK
        int offer_id FK "ON DELETE CASCADE"
        int user_id FK
        int quantity "CHECK > 0"
        int unit_price "price at reservation time"
        varchar pickup_code UK
        varchar status "active | cancelled | collected"
        timestamptz created_at
        timestamptz collected_at
    }
```

Partial unique index `uq_reservations_one_active (offer_id, user_id) WHERE status = 'active'` guarantees one active reservation per customer and item.