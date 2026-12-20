# AGENTS.md

Instructions for AI coding agents working in this repo. Read `README.md` first for what the project is and its current state.

## Ground rules

- **This repo is public** (required for free GitHub Pages). Never commit secrets: no Supabase
  `service_role` / secret keys, database passwords, connection strings, or access tokens.
  The Supabase project URL and **publishable/anon** key are fine; they're designed to be public.
- Real person ids (the `?who=` values) are effectively passwords for voting. Don't commit them;
  they live only in the Supabase `public.people` table.
- `joke.html` and `index.html` are generated. Edit `build_jokes.py`, then run `python3 build_jokes.py`.
- No frameworks, no build tools, no external scripts or CDNs. One self-contained HTML file, plain JS.
- Mobile-first: big tap targets; yellow `#ffd84d` background, black, red `#d62828` accents.
- Insert joke text with `textContent`, never `innerHTML`.

## Supabase

- One shared project for several personal apps: shared tables in `public`, one schema per app (`jokes`, ...).
  New app schemas must be added to **Exposed schemas** in the Data API settings.
- Security model: RLS on, no public policies, table privileges revoked from `anon`/`authenticated`.
  The browser only calls `security definer` functions that validate input. Keep it that way.
- Database changes go in SQL files the owner runs in the SQL Editor (until migrations + CI exist).
  Make them safe to re-run.

## Publishing

Pushing to `main` publishes the site (about 1 minute). Phones cache pages for up to 10 minutes;
`index.html` exists so the QR always loads a fresh `joke.html`.
