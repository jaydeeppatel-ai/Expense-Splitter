-- 1. USERS
CREATE TABLE users (
    id            BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name          TEXT NOT NULL,
    email         TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    created_at    TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 2. GROUPS
CREATE TABLE groups (
    id         BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name       TEXT NOT NULL,
    created_by BIGINT NOT NULL REFERENCES users(id),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 3. GROUP_MEMBERS
CREATE TABLE group_members (
    id        BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    group_id  BIGINT NOT NULL REFERENCES groups(id) ON DELETE CASCADE,
    user_id   BIGINT NOT NULL REFERENCES users(id),
    joined_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (group_id, user_id)
);

-- 4. EXPENSES
CREATE TABLE expenses (
    id           BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    group_id     BIGINT NOT NULL REFERENCES groups(id) ON DELETE CASCADE,
    paid_by      BIGINT NOT NULL REFERENCES users(id),
    amount_paise BIGINT NOT NULL CHECK (amount_paise > 0),
    split_type   TEXT NOT NULL CHECK (split_type IN ('equal', 'exact', 'percentage')),
    description  TEXT NOT NULL,
    created_at   TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- 5. SPLITS
CREATE TABLE splits (
    id           BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    expense_id   BIGINT NOT NULL REFERENCES expenses(id) ON DELETE CASCADE,
    user_id      BIGINT NOT NULL REFERENCES users(id),
    amount_paise BIGINT NOT NULL CHECK (amount_paise >= 0),
    UNIQUE (expense_id, user_id)
);

CREATE INDEX idx_group_members_user_id ON group_members(user_id);
CREATE INDEX idx_expenses_group_id ON expenses(group_id);
