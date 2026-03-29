-- Taskmaster schema — idempotent (safe to run multiple times)

CREATE TABLE IF NOT EXISTS categories (
    id    SERIAL PRIMARY KEY,
    name  TEXT   NOT NULL UNIQUE,
    color TEXT   NOT NULL DEFAULT '#6B7280'
);

CREATE TABLE IF NOT EXISTS tasks (
    id          SERIAL      PRIMARY KEY,
    title       TEXT        NOT NULL,
    description TEXT        NOT NULL DEFAULT '',
    priority    TEXT        NOT NULL DEFAULT 'medium'
                            CHECK (priority IN ('low', 'medium', 'high')),
    category_id INTEGER     REFERENCES categories(id) ON DELETE SET NULL,
    done        BOOLEAN     NOT NULL DEFAULT FALSE,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS tasks_priority_idx    ON tasks (priority);
CREATE INDEX IF NOT EXISTS tasks_category_id_idx ON tasks (category_id);
CREATE INDEX IF NOT EXISTS tasks_done_idx        ON tasks (done);
