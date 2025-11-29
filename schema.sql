
CREATE TABLE users (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  email TEXT UNIQUE NOT NULL,
  password TEXT NOT NULL,
  token TEXT,
  subscription TEXT DEFAULT 'free',
  license_key TEXT DEFAULT '',
  created_at INTEGER
);
