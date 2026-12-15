CREATE TABLE IF NOT EXISTS notif (id TEXT PRIMARY KEY, at INTEGER NOT NULL, sub TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS notif_at ON notif (at);
CREATE TABLE IF NOT EXISTS players (pid TEXT PRIMARY KEY, name TEXT NOT NULL, icon TEXT NOT NULL, at INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS kills (env TEXT NOT NULL, day TEXT NOT NULL, n INTEGER NOT NULL, PRIMARY KEY (env, day));
CREATE TABLE IF NOT EXISTS xfer (code TEXT PRIMARY KEY, data TEXT NOT NULL, at INTEGER NOT NULL);
-- ranking per map x difficulty: prog = bosses beaten in one run from stage 1 (3 = cleared), ms = time of the last of them
CREATE TABLE IF NOT EXISTS runs (env TEXT NOT NULL, map TEXT NOT NULL, dif INTEGER NOT NULL, pid TEXT NOT NULL, prog INTEGER NOT NULL, ms INTEGER NOT NULL, cfg TEXT NOT NULL, at INTEGER NOT NULL, PRIMARY KEY (env, map, dif, pid));
CREATE INDEX IF NOT EXISTS runs_rank ON runs (env, map, dif, prog DESC, ms ASC);
DROP TABLE IF EXISTS times;
-- account saves (Firebase login): one save per account and per game (test / prod); at = server time of the last write
CREATE TABLE IF NOT EXISTS saves (uid TEXT NOT NULL, env TEXT NOT NULL, data TEXT NOT NULL, sum TEXT NOT NULL, at INTEGER NOT NULL, PRIMARY KEY (uid, env));
