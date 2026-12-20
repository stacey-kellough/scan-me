# Dad Joke QR

Scan the QR code, get a random dad joke. Tap **Tell me** for the punchline, then rate it
👍 / 👎 / ❤️ (heart = exceptionally good); rating moves on to a new joke automatically.
**Another one** skips to a new joke without rating.

Live site: https://stacey-kellough.github.io/scan-me/ (GitHub Pages, `main` branch, repo root)

## Files

| File | What it is |
| --- | --- |
| `index.html` | Tiny redirect page the QR points at. Forwards to `joke.html?v=<timestamp>` (keeps query params like `?who=`) so phones never show a stale cached page. Rarely changes. |
| `joke.html` | The joke page. **Generated** by `build_jokes.py`; don't edit by hand. |
| `build_jokes.py` | Builds `joke.html` (jokes embedded) and `index.html` from `dad-jokes.txt`. |
| `dad-jokes.txt` | 743 jokes, one per line, from the icanhazdadjoke.com API. Joke id = line number, starting at 0. |
| `microwave.html` | Older "stop the microwave at 0:01" mini game. Still online, not linked. |
| `supabase_setup.sql` | Database setup for storing votes (not wired into the page yet). |
| `qr-code.png` / `qr-code.svg` | QR code for the live site. Never needs reprinting. |

## Build and publish

```bash
python3 build_jokes.py          # regenerates joke.html and index.html
git add -A && git commit -m "Update jokes" && git push
```

GitHub Pages updates about a minute after a push.

## Current state

- **Votes are saved only on the phone** (`localStorage` key `jokeVotes`, `{jokeId: "up"|"down"|"heart"}`).
  Nothing is sent anywhere yet.
- **Supabase project exists** (one shared project for all personal apps; schema per app).
  `supabase_setup.sql` defines:
  - `public.people` — one row per person / QR code: internal `id` (goes in the link as `?who=<id>`),
    private `label`, and the `display_name` the person types the first time.
  - `jokes.ratings` — one vote per person per joke (`up` / `down` / `heart`); re-voting changes it.
  - The page gets **no table access**. It may only call `public.set_my_name()` and `jokes.rate()`,
    which ignore unknown person ids. Reading happens in the Supabase dashboard.

## Next steps

1. Run `supabase_setup.sql` in the Supabase SQL Editor; add people rows; expose the `jokes` schema in the Data API settings.
2. Wire the page to Supabase with the project URL + **publishable/anon key only** (public by design).
3. "What should we call you?" prompt on first visit; one QR code per person (`?who=<id>`).
4. Optional read-only `joke_reader` database login for asking questions about the votes.
5. Later: move code to a private repo; a GitHub Action applies Supabase migrations and publishes the built site here.
