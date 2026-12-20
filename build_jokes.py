"""Rebuild joke.html from dad-jokes.txt (one joke per line), plus the index.html loader."""
import json
from pathlib import Path

HERE = Path(__file__).parent
jokes = [j.strip() for j in (HERE / "dad-jokes.txt").read_text().splitlines() if j.strip()]
data = json.dumps(jokes, ensure_ascii=False).replace("</", "<\\/")

html = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, user-scalable=no">
<title>Dad Joke</title>
<style>
  * { box-sizing: border-box; margin: 0; }
  body {
    min-height: 100dvh; display: flex; flex-direction: column; align-items: center;
    justify-content: center; padding: 24px 20px; gap: 22px; background: #ffd84d; color: #111;
    font-family: "Arial Black", "Helvetica Neue", sans-serif; text-align: center;
    -webkit-tap-highlight-color: transparent; user-select: none;
  }
  .card {
    width: 100%; max-width: 420px; background: #fff; border: 4px solid #111; border-radius: 14px;
    padding: 26px 20px; box-shadow: 0 6px 0 #111; display: flex; flex-direction: column; gap: 18px;
  }
  .setup { font-size: 24px; line-height: 1.25; }
  .punch { font-family: Arial, sans-serif; font-size: 21px; font-weight: bold; color: #d62828; }
  button {
    font: inherit; font-size: 22px; border: 4px solid #111; border-radius: 14px;
    padding: 16px; width: 100%; max-width: 360px; cursor: pointer;
    background: #111; color: #ffd84d; box-shadow: 0 6px 0 #000;
  }
  button:active { transform: translateY(4px); box-shadow: 0 2px 0 #000; }
  button.reveal { background: #d62828; color: #fff; }
  .hidden { display: none !important; }
  .rate { display: flex; justify-content: center; gap: 14px; }
  .rate button {
    width: auto; padding: 4px 10px; font-size: 18px; border-width: 2px; border-radius: 10px;
    background: #fff; box-shadow: none; opacity: .55;
  }
  .rate button:active { transform: none; }
  .rate button.picked { opacity: 1; background: #ffd84d; }
</style>
</head>
<body>
  <div class="card">
    <div class="setup" id="setup"></div>
    <div class="punch hidden" id="punch"></div>
    <div class="rate hidden" id="rate">
      <button id="up" aria-label="Liked it">👍</button>
      <button id="down" aria-label="Didn't like it">👎</button>
      <button id="heart" aria-label="Loved it">❤️</button>
    </div>
  </div>

  <button id="reveal" class="reveal hidden">Tell me</button>
  <button id="next">Another one</button>

<script>
  const JOKES = __JOKES__;
  const $ = id => document.getElementById(id);
  let last = -1;
  // Votes stay on this phone for now: { jokeIndex: "up" | "down" | "heart" }.
  const votes = JSON.parse(localStorage.getItem("jokeVotes") || "{}");

  function showRate() {
    $("up").classList.toggle("picked", votes[last] === "up");
    $("down").classList.toggle("picked", votes[last] === "down");
    $("heart").classList.toggle("picked", votes[last] === "heart");
    $("rate").classList.remove("hidden");
  }

  let advancing = null;
  function vote(v) {
    if (advancing) return; // ignore extra taps while moving on
    votes[last] = v;
    localStorage.setItem("jokeVotes", JSON.stringify(votes));
    showRate();
    // Flash the picked button briefly, then move on to the next joke.
    advancing = setTimeout(show, 600);
  }

  function show() {
    clearTimeout(advancing);
    advancing = null;
    let i;
    do { i = Math.floor(Math.random() * JOKES.length); } while (i === last && JOKES.length > 1);
    last = i;
    const joke = JOKES[i];
    // Question-style jokes get the punchline held back until "Tell me".
    const q = joke.indexOf("? ");
    const split = q > 0 && q < joke.length - 2;
    $("setup").textContent = split ? joke.slice(0, q + 1) : joke;
    $("punch").textContent = split ? joke.slice(q + 2) : "";
    $("punch").classList.add("hidden");
    $("reveal").classList.toggle("hidden", !split);
    $("rate").classList.add("hidden");
    if (!split) showRate();
  }

  $("reveal").onclick = () => { $("punch").classList.remove("hidden"); $("reveal").classList.add("hidden"); showRate(); };
  $("up").onclick = () => vote("up");
  $("down").onclick = () => vote("down");
  $("heart").onclick = () => vote("heart");
  $("next").onclick = show;
  show();
</script>
</body>
</html>
""".replace("__JOKES__", data)

(HERE / "joke.html").write_text(html)

# The QR points at index.html. Phones cache it for ~10 minutes, so it never changes:
# it forwards to joke.html with a timestamp so the phone always fetches the latest version.
loader = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Dad Joke</title>
<script>
  const q = new URLSearchParams(location.search);
  q.set("v", Date.now());
  location.replace("joke.html?" + q);
</script>
</head>
<body style="background:#ffd84d"></body>
</html>
"""
(HERE / "index.html").write_text(loader)
print(f"joke.html built with {len(jokes)} jokes")
