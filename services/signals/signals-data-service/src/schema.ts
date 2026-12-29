// Tables are created at startup if missing. Days are read as text to avoid timezone problems
import type { Pool } from 'pg'
import { SIGNS } from './signs.ts'

const signList = SIGNS.map((s) => `'${s}'`).join(', ')

export const SCHEMA = `
CREATE TABLE IF NOT EXISTS horoscopes (
  sign        TEXT        NOT NULL CHECK (sign IN (${signList})),
  day         DATE        NOT NULL,
  text        TEXT        NOT NULL,
  fetched_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
  PRIMARY KEY (sign, day)
);
CREATE TABLE IF NOT EXISTS signals (
  company_id      TEXT             NOT NULL,
  day             DATE             NOT NULL,
  ceo_id          TEXT             NOT NULL,
  ceo_name        TEXT,
  sign            TEXT             NOT NULL CHECK (sign IN (${signList})),
  horoscope_date  DATE             NOT NULL,
  score           DOUBLE PRECISION NOT NULL CHECK (score BETWEEN -1 AND 1),
  signal          TEXT             NOT NULL CHECK (signal IN ('buy', 'hold', 'sell')),
  computed_at     TIMESTAMPTZ      NOT NULL DEFAULT now(),
  PRIMARY KEY (company_id, day)
);
-- added after the table: this also upgrades the databases that already exist
ALTER TABLE signals ADD COLUMN IF NOT EXISTS company_name TEXT;
-- the user's own list of followed companies. user_id is the uuid of user-data-service (another database: no foreign key)
CREATE TABLE IF NOT EXISTS favourites (
  user_id       UUID        NOT NULL,
  company_id    TEXT        NOT NULL,
  company_name  TEXT,
  added_at      TIMESTAMPTZ NOT NULL DEFAULT now(),
  PRIMARY KEY (user_id, company_id)
);
-- the market-cap ranking of a day: one JSON document (a snapshot of an external answer), not worth normalising
CREATE TABLE IF NOT EXISTS top_companies (
  day         DATE        NOT NULL PRIMARY KEY,
  items       JSONB       NOT NULL CHECK (jsonb_typeof(items) = 'array' AND jsonb_array_length(items) > 0),
  fetched_at  TIMESTAMPTZ NOT NULL DEFAULT now()
);`

export async function migrate(pool: Pick<Pool, 'query'>): Promise<void> {
  await pool.query(SCHEMA)
}
