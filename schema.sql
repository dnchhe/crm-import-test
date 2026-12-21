-- время в UTC

CREATE TABLE IF NOT EXISTS leads (
    source      TEXT NOT NULL,   -- vk, tilda
    account     TEXT NOT NULL,
    external_id TEXT NOT NULL,   -- уникален только внутри кабинета
    visit_id    TEXT,            -- без FK, визит может прийти позже
    created_at  TEXT NOT NULL,
    PRIMARY KEY (source, account, external_id)
);

CREATE TABLE IF NOT EXISTS visits (
    id         TEXT PRIMARY KEY,
    utm_source TEXT,
    visited_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS bookings (
    id               TEXT PRIMARY KEY,
    lead_source      TEXT NOT NULL,
    lead_account     TEXT NOT NULL,
    lead_external_id TEXT NOT NULL,
    houses           INTEGER NOT NULL,
    nights           INTEGER NOT NULL,
    created_at       TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS cancellations (
    booking_id   TEXT PRIMARY KEY,
    cancelled_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS payments (
    id         TEXT PRIMARY KEY,
    booking_id TEXT NOT NULL,
    amount     INTEGER NOT NULL,
    paid_at    TEXT NOT NULL
);

-- по времени оплаты, а не по времени прихода
CREATE VIEW IF NOT EXISTS first_payments AS
SELECT booking_id, MIN(paid_at) AS paid_at
FROM payments
GROUP BY booking_id;
