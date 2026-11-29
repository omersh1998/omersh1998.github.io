"""Builds the Tomato Games website (https://tomatotomatogames.com) from _src/studio.json.

    python _src/build.py          (run from the repository root, then commit and push)

One site for every game the studio publishes:
  /                      studio home, a card per game
  /<slug>/               a page per game (banner, icon, screenshots, features, Play link once live)
  /terms.html            ONE studio-wide terms of service (virtual items, purchases, ads, fair play, Israeli law)
  /privacy-policy.html   ONE studio-wide privacy policy covering all games (each game's Play listing and in-game
                         Settings link point here)
  /app-ads.txt           ONE file for the AdMob account: it authorises ads for every app of the publisher
  /CNAME                 the custom domain

Adding a game: add an entry to "games" in studio.json, put its icon.png (512x512), banner.png (1024x500) and
shots/1.jpg..N.jpg (540x960) in _src/games/<slug>/, run this script, commit, push. Folders starting with "_" are
not published by GitHub Pages (Jekyll), so _src stays out of the live site.
"""
import html, json, os, shutil

SRC = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(SRC)

CSS = """
  :root { --bg: #fffaf6; --card: #ffffff; --ink: #1d1216; --muted: #6b5a5e; --line: #f1e2d9; --accent: #e8462f; --accent2: #ff8a3d;
          --accent-ink: #fff; --accent-text: #c4321c; --good: #1f9d55; --shadow: 0 1px 2px rgba(60,20,10,.06), 0 14px 34px -14px rgba(60,20,10,.22); }
  @media (prefers-color-scheme: dark) {
    :root { --bg: #140e10; --card: #211719; --ink: #f7ede9; --muted: #b8a6aa; --line: #33262a; --accent: #ff5f45; --accent2: #ffa057;
            --accent-ink: #1a0f0f; --accent-text: #ff7a62; --good: #3ccf7a; --shadow: 0 1px 2px rgba(0,0,0,.3), 0 18px 40px -18px rgba(0,0,0,.7); }
  }
  * { box-sizing: border-box; }
  html { scroll-behavior: smooth; scroll-padding-top: 80px; }
  body { margin: 0; background: var(--bg); color: var(--ink); font: 17px/1.6 system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
         -webkit-font-smoothing: antialiased; }
  h1, h2, h3, .brand { font-family: ui-rounded, "SF Pro Rounded", "Segoe UI Variable Display", system-ui, sans-serif;
                       letter-spacing: -.02em; line-height: 1.1; }
  a { color: var(--accent-text); }
  img { max-width: 100%; height: auto; }
  :focus-visible { outline: 3px solid var(--accent2); outline-offset: 2px; }
  .wrap { max-width: 1120px; margin: 0 auto; padding: 0 20px; }
  .muted { color: var(--muted); }
  [hidden] { display: none !important; }
  .sr { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; }

  .nav { position: sticky; top: 0; z-index: 20; background: color-mix(in srgb, var(--bg) 80%, transparent);
         backdrop-filter: saturate(1.4) blur(14px); -webkit-backdrop-filter: saturate(1.4) blur(14px); border-bottom: 1px solid var(--line); }
  .nav .wrap { display: flex; align-items: center; justify-content: space-between; height: 64px; }
  .brand { display: flex; align-items: center; gap: 10px; font-weight: 800; font-size: 19px; color: var(--ink); text-decoration: none; }
  .logo { width: 36px; height: 36px; border-radius: 12px; background: linear-gradient(135deg, var(--accent2), var(--accent));
          display: grid; place-items: center; font-size: 19px; box-shadow: 0 6px 16px -6px var(--accent); }
  .nav nav { display: flex; align-items: center; gap: 22px; }
  .nav nav a:not(.btn) { color: var(--muted); text-decoration: none; font-weight: 600; font-size: 15px; }
  .nav nav a:not(.btn):hover { color: var(--ink); }
  @media (max-width: 520px) { .nav nav a:not(.btn) { display: none; } }

  .btn { display: inline-flex; align-items: center; justify-content: center; gap: 8px; border: 0; cursor: pointer; font: inherit;
         font-weight: 700; color: var(--accent-ink); background: linear-gradient(135deg, var(--accent2), var(--accent));
         padding: 13px 22px; border-radius: 14px; text-decoration: none; white-space: nowrap;
         box-shadow: 0 8px 20px -8px var(--accent); transition: transform .15s, box-shadow .15s; }
  .btn:hover { transform: translateY(-1px); box-shadow: 0 12px 24px -8px var(--accent); }
  .btn:disabled { opacity: .6; cursor: wait; transform: none; }
  .btn.sm { padding: 9px 16px; font-size: 15px; border-radius: 12px; }
  .btn.ghost { background: var(--card); color: var(--ink); border: 1px solid var(--line); box-shadow: none; }

  .hero { position: relative; isolation: isolate; overflow: hidden; padding: 72px 0 84px; }
  .hero::before { content: ""; position: absolute; inset: 0; z-index: -1;
    background: radial-gradient(40% 55% at 82% 35%, color-mix(in srgb, var(--accent2) 30%, transparent), transparent 70%),
                radial-gradient(35% 50% at 8% 0%, color-mix(in srgb, var(--accent) 20%, transparent), transparent 70%); }
  .hero .wrap { display: grid; grid-template-columns: 1.05fr 1fr; gap: 56px; align-items: center; }
  .eyebrow { display: inline-flex; align-items: center; gap: 8px; font-size: 14px; font-weight: 700; color: var(--accent-text);
             background: color-mix(in srgb, var(--accent) 11%, transparent); padding: 6px 12px; border-radius: 999px; margin-bottom: 18px; }
  .hero h1 { font-size: clamp(40px, 6vw, 66px); margin: 0 0 18px; font-weight: 850; }
  .grad { background: linear-gradient(120deg, var(--accent), var(--accent2)); -webkit-background-clip: text; background-clip: text; color: transparent; }
  .lead { font-size: clamp(17px, 2vw, 20px); color: var(--muted); max-width: 34em; margin: 0 0 28px; }
  .actions { display: flex; gap: 12px; flex-wrap: wrap; }
  @media (max-width: 520px) { .actions .btn { flex: 1 1 100%; } }
  .collage { position: relative; aspect-ratio: 1 / .98; }
  .collage img { position: absolute; border-radius: 20px; box-shadow: var(--shadow); border: 4px solid var(--card); background: var(--card); }
  .collage .b1 { width: 82%; top: 2%; right: 0; transform: rotate(3deg); }
  .collage .b2 { width: 82%; bottom: 4%; left: 0; transform: rotate(-4deg); }
  .collage .i1, .collage .i2 { width: 22%; border-radius: 24%; }
  .collage .i1 { top: -2%; left: 6%; transform: rotate(-8deg); }
  .collage .i2 { bottom: 0; right: 6%; transform: rotate(8deg); }
  @media (max-width: 860px) { .hero .wrap { grid-template-columns: 1fr; gap: 36px; } .hero { padding: 44px 0 56px; } }

  .block { padding: 56px 0; }
  .head { margin-bottom: 26px; }
  .head h2 { font-size: clamp(28px, 4vw, 40px); margin: 0; }
  .head p { margin: 8px 0 0; color: var(--muted); }
  .games { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 340px), 1fr)); gap: 24px; }
  .card { background: var(--card); border: 1px solid var(--line); border-radius: 24px; overflow: hidden; box-shadow: var(--shadow);
          color: inherit; text-decoration: none; display: flex; flex-direction: column; transition: transform .2s; }
  .card:hover { transform: translateY(-4px); }
  .card .banner { width: 100%; aspect-ratio: 1024 / 500; object-fit: cover; display: block; }
  .card .meta { display: flex; gap: 16px; padding: 0 22px 24px; align-items: flex-start; margin-top: -34px; flex: 1; }
  .card .icon { width: 76px; height: 76px; border-radius: 20px; border: 4px solid var(--card); box-shadow: var(--shadow); flex: none; background: var(--card); }
  .card h3 { margin: 42px 0 4px; font-size: 22px; }
  .card p { margin: 0 0 12px; color: var(--muted); font-size: 15px; }
  .card .go { font-weight: 700; color: var(--accent-text); font-size: 15px; }
  .pill { display: inline-flex; align-items: center; gap: 7px; font-size: 13px; font-weight: 700; padding: 4px 11px; border-radius: 999px;
          background: color-mix(in srgb, var(--accent2) 16%, transparent); color: var(--ink); margin-right: 10px; }
  .pill::before { content: ""; width: 7px; height: 7px; border-radius: 50%; background: var(--accent2); }
  .pill.live::before { background: var(--good); }

  .join-card { position: relative; overflow: hidden; border-radius: 28px; padding: clamp(28px, 5vw, 48px); display: grid;
               grid-template-columns: 1.1fr 1fr; gap: 32px; align-items: center; color: #fff4ee;
               background: radial-gradient(60% 90% at 100% 0%, rgba(255,138,61,.45), transparent 70%), linear-gradient(135deg, #2a1216, #5a1d17 60%, #8a3019); }
  .join-card h2 { font-size: clamp(28px, 4vw, 40px); margin: 0 0 10px; }
  .join-card p { margin: 0; opacity: .85; }
  @media (max-width: 760px) { .join-card { grid-template-columns: 1fr; } }
  .wishlist { position: relative; }
  .wishlist .field { display: flex; gap: 6px; background: #fff; padding: 6px; border-radius: 16px; box-shadow: 0 10px 30px -10px rgba(0,0,0,.5); }
  .wishlist .field:focus-within { outline: 3px solid var(--accent2); outline-offset: 2px; }
  .wishlist input[type=email] { flex: 1; min-width: 0; border: 0; background: transparent; font: inherit; padding: 10px 12px; color: #1d1216; outline: none; }
  .wishlist .btn { --accent-ink: #fff; }
  @media (max-width: 420px) { .wishlist .field { flex-direction: column; } }
  .wishlist .fine { font-size: 13px; opacity: .75; margin: 10px 0 0; }
  .wishlist .fine a { color: inherit; }
  .wishlist .msg { min-height: 1.4em; margin: 8px 0 0; font-weight: 700; }
  .wishlist.done .field, .wishlist.done .fine { display: none; }
  .wishlist.done .msg { font-size: 18px; }
  .hp { position: absolute; left: -9999px; }

  .ghero { position: relative; isolation: isolate; padding: 36px 0 24px; }
  .ghero::before { content: ""; position: absolute; inset: 0; z-index: -1;
    background: radial-gradient(45% 60% at 90% 0%, color-mix(in srgb, var(--accent2) 24%, transparent), transparent 70%); }
  .ghero .wrap { display: grid; grid-template-columns: 1fr 1.15fr; gap: 44px; align-items: center; }
  .gbanner { grid-column: 2; grid-row: 1; width: 100%; aspect-ratio: 1024 / 500; object-fit: cover; border-radius: 28px; display: block;
             box-shadow: var(--shadow); transform: rotate(1.5deg); }
  .ghead { grid-column: 1; grid-row: 1; }
  .gtitle { display: flex; gap: 18px; align-items: center; }
  .gicon { width: 92px; height: 92px; border-radius: 24px; border: 4px solid var(--card); box-shadow: var(--shadow); background: var(--card); flex: none; }
  .gtitle h1 { font-size: clamp(34px, 5vw, 52px); margin: 0 0 8px; font-weight: 850; }
  .ghead .lead { margin: 18px 0; font-size: 18px; }
  .ghead .join-card { grid-template-columns: 1fr; gap: 14px; padding: 26px; border-radius: 24px; margin-top: 20px; }
  .ghead .join-card h2 { font-size: 26px; margin: 0 0 6px; }
  @media (max-width: 860px) { .ghero .wrap { grid-template-columns: 1fr; gap: 24px; } .gbanner, .ghead { grid-column: 1; grid-row: auto; } .gbanner { transform: none; } }

  .shots { display: grid; grid-auto-flow: column; grid-auto-columns: minmax(160px, 30%); gap: 14px; overflow-x: auto;
           scroll-snap-type: x mandatory; padding-bottom: 10px; }
  .shots figure { margin: 0; scroll-snap-align: start; }
  .shots img { width: 100%; border-radius: 18px; border: 1px solid var(--line); display: block; box-shadow: var(--shadow); }
  .shots figcaption { font-size: 14px; color: var(--muted); margin-top: 8px; }
  @media (min-width: 760px) { .shots { grid-auto-columns: calc((100% - 42px) / 4); } }
  .shots.wide { grid-auto-columns: minmax(270px, 85%); }
  @media (min-width: 760px) { .shots.wide { grid-auto-columns: calc((100% - 14px) / 2); } }
  .features { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 240px), 1fr)); gap: 16px; padding: 0; list-style: none; margin: 0; }
  .features li { background: var(--card); border: 1px solid var(--line); border-radius: 20px; padding: 20px 22px; box-shadow: var(--shadow); }
  .features b { display: block; font-size: 18px; margin-bottom: 4px; }
  .features span { color: var(--muted); font-size: 15px; }

  .policy { max-width: 780px; padding-top: 40px; padding-bottom: 20px; }
  .policy h1 { font-size: clamp(32px, 5vw, 44px); margin: 0 0 8px; }
  .policy h2 { font-size: 21px; margin: 30px 0 8px; }
  .policy p, .policy li { overflow-wrap: anywhere; }

  .foot { border-top: 1px solid var(--line); margin-top: 40px; padding: 32px 0 40px; color: var(--muted); font-size: 15px; }
  .foot .wrap { display: flex; gap: 18px 28px; flex-wrap: wrap; align-items: center; justify-content: space-between; }
  .foot nav { display: flex; gap: 18px; flex-wrap: wrap; align-items: center; }
  .foot a, .linkbtn { color: var(--muted); }
  .linkbtn { background: none; border: 0; font: inherit; padding: 0; cursor: pointer; text-decoration: underline; }

  .consent { position: fixed; z-index: 30; left: 16px; right: 16px; bottom: 16px; max-width: 560px; margin: 0 auto; display: flex; gap: 14px;
             align-items: center; flex-wrap: wrap; justify-content: flex-end; background: var(--card); border: 1px solid var(--line);
             border-radius: 18px; padding: 14px 16px; box-shadow: var(--shadow); font-size: 14px; }
  .consent p { margin: 0; flex: 1 1 260px; }
  .consent div { display: flex; gap: 8px; }
  @media (prefers-reduced-motion: reduce) { html { scroll-behavior: auto; } * { transition: none !important; } }
"""

# Analytics + wishlist runtime. __CFG__ is replaced with the IDs from studio.json; an empty ID turns that part off.
SCRIPT = """
var CFG = __CFG__;
window.dataLayer = window.dataLayer || [];
function gtag() { dataLayer.push(arguments); }
var consent = localStorage.getItem("consent");
// EEA, UK and Switzerland: no analytics cookies until the visitor accepts. Elsewhere: on unless they decline.
var EEA = ["AT","BE","BG","HR","CY","CZ","DK","EE","FI","FR","DE","GR","HU","IE","IT","LV","LT","LU","MT","NL","PL","PT","RO","SK","SI","ES","SE","IS","LI","NO","GB","CH"];
var denied = { ad_storage: "denied", ad_user_data: "denied", ad_personalization: "denied", analytics_storage: "denied" };
gtag("consent", "default", Object.assign({}, denied, { region: EEA }));
gtag("consent", "default", Object.assign({}, denied, { analytics_storage: "granted" }));
if (consent) gtag("consent", "update", { analytics_storage: consent });
if (CFG.ga4) {
  gtag("js", new Date()); gtag("config", CFG.ga4);
  var g = document.createElement("script"); g.async = true; g.src = "https://www.googletagmanager.com/gtag/js?id=" + CFG.ga4; document.head.appendChild(g);
}
if (CFG.clarity) {
  (function(c,l,a,r,i,t,y){c[a]=c[a]||function(){(c[a].q=c[a].q||[]).push(arguments)};t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);})(window,document,"clarity","script",CFG.clarity);
  if (consent) clarity("consentv2", { ad_Storage: "denied", analytics_Storage: consent });
}
function setConsent(v) {
  localStorage.setItem("consent", v);
  gtag("consent", "update", { analytics_storage: v });
  if (window.clarity) clarity("consentv2", { ad_Storage: "denied", analytics_Storage: v });
  document.getElementById("consent").hidden = true;
}

// Remember which ad brought the visitor, so a sign-up on another page still records it.
var q = new URLSearchParams(location.search), utm = {};
["utm_source", "utm_medium", "utm_campaign", "utm_content"].forEach(function (k) { if (q.get(k)) utm[k] = q.get(k).slice(0, 100); });
if (Object.keys(utm).length) sessionStorage.setItem("utm", JSON.stringify(utm));

document.addEventListener("DOMContentLoaded", function () {
  var box = document.getElementById("consent");
  if (!consent && (CFG.ga4 || CFG.clarity)) box.hidden = false;
  document.querySelectorAll("[data-consent]").forEach(function (b) { b.onclick = function () { setConsent(b.dataset.consent); }; });
  var open = document.getElementById("cookie-settings");
  if (open) open.onclick = function () { box.hidden = false; };

  // Every link and button click becomes a "ui_click" event with its label.
  document.addEventListener("click", function (ev) {
    var el = ev.target.closest("a, button");
    if (el) gtag("event", "ui_click", { label: (el.dataset.track || el.textContent).trim().slice(0, 80), link_url: el.href || "" });
  });

  document.querySelectorAll("form.wishlist").forEach(function (f) {
    f.addEventListener("submit", function (ev) {
      ev.preventDefault();
      var msg = f.querySelector(".msg"), btn = f.querySelector("button");
      if (!CFG.wishlist) { msg.textContent = "Sign-ups open very soon. Please check back!"; return; }
      var data = new URLSearchParams(new FormData(f));
      var u = JSON.parse(sessionStorage.getItem("utm") || "{}");
      Object.keys(u).forEach(function (k) { data.set(k, u[k]); });
      data.set("page", location.pathname);
      btn.disabled = true; msg.textContent = "Joining…";
      fetch(CFG.wishlist, { method: "POST", body: data })
        .then(function (r) { return r.json(); })
        .then(function (j) {
          if (!j.ok) throw new Error(j.error || "failed");
          f.classList.add("done");
          msg.textContent = "🎉 You're on the list! We'll email you when there's something to play.";
          gtag("event", "generate_lead", { game: data.get("game") || "studio" });
          if (window.clarity) clarity("event", "wishlist_signup");
        })
        .catch(function (err) {
          btn.disabled = false;
          msg.textContent = err.message === "invalid" ? "That email address doesn't look right. Please check it."
                                                      : "Something went wrong on our side. Please try again in a moment.";
        });
    });
  });
});
"""

e = html.escape


def page(title, desc, body, s, icon="/favicon.png", path="/", image=None, join_id="join"):
    cfg = json.dumps({"ga4": s.get("ga4_id", ""), "clarity": s.get("clarity_id", ""), "wishlist": s.get("wishlist_endpoint", "")}).replace("</", "<\\/")
    mail = e(s["support_email"])
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="theme-color" content="#e8462f">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="website">
<meta property="og:url" content="https://{s['domain']}{path}">
<meta property="og:image" content="https://{s['domain']}{image or '/' + s['games'][0]['slug'] + '/banner.png'}">
<meta name="twitter:card" content="summary_large_image">
<link rel="canonical" href="https://{s['domain']}{path}">
<link rel="icon" href="{icon}">
<style>{CSS}</style>
<script>{SCRIPT.replace("__CFG__", cfg)}</script>
</head>
<body>
<header class="nav"><div class="wrap">
  <a class="brand" href="/"><span class="logo" aria-hidden="true">🍅</span>{e(s['studio'])}</a>
  <nav><a href="/#games">Games</a><a href="mailto:{mail}">Contact</a><a class="btn sm" href="#join" data-track="nav: join">Join the testers</a></nav>
</div></header>
<main>
{body}
{join_section(s, join_id)}
</main>
<footer class="foot"><div class="wrap">
  <span>© 2026 {e(s['studio'])} · {e(s['country'])}</span>
  <nav>
    <a href="/privacy-policy.html">Privacy Policy</a>
    <a href="/terms.html">Terms of Service</a>
    <a href="mailto:{mail}">{mail}</a>
    <button class="linkbtn" id="cookie-settings" type="button">Cookie settings</button>
  </nav>
</div></footer>
<div class="consent" id="consent" role="region" aria-label="Cookie choice" hidden>
  <p>We use cookies to count visits and see what gets clicked, so we can make this site better. <a href="/privacy-policy.html#website">Learn more</a></p>
  <div><button class="btn ghost sm" type="button" data-consent="denied">Decline</button><button class="btn sm" type="button" data-consent="granted">Accept</button></div>
</div>
</body>
</html>
"""


_form_ids = iter(range(1, 1000))


def wishlist_form(s, game=None):
    n = next(_form_ids)
    slug = game["slug"] if game else ""
    return f"""<form class="wishlist">
        <label class="sr" for="email-{n}">Email address</label>
        <div class="field"><input id="email-{n}" type="email" name="email" required maxlength="254" autocomplete="email"
          placeholder="you@gmail.com"><button class="btn" type="submit">Join the list</button></div>
        <input class="hp" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">
        <input type="hidden" name="game" value="{slug}">
        <p class="fine">Use the Google account email you use on Google Play, so we can invite you to tests. No spam, leave any time.
          <a href="/privacy-policy.html#website">Privacy</a></p>
        <p class="msg" role="status" aria-live="polite"></p>
      </form>"""


def join_section(s, sid="join"):
    return f"""<section class="block" id="{sid}"><div class="wrap"><div class="join-card">
    <div><h2>Play our games before anyone else</h2>
      <p>Join the tester list and get invited to early versions on Google Play, plus a heads-up the day a new game launches.</p></div>
    {wishlist_form(s)}
  </div></div></section>"""


def store_badge(g):
    if g.get("status") == "live":
        url = "https://play.google.com/store/apps/details?id=" + g["package"]
        return f'<a class="btn" href="{url}">Get it on Google Play</a>'
    return ""


def pill(g):
    return '<span class="pill live">Out now on Google Play</span>' if g.get("status") == "live" else '<span class="pill">In testing · coming soon</span>'


def home(s):
    gs = s["games"]
    cards = "\n".join(f"""    <a class="card" href="/{g['slug']}/">
      <img class="banner" src="/{g['slug']}/banner.png" alt="" loading="lazy" width="1024" height="500">
      <div class="meta">
        <img class="icon" src="/{g['slug']}/icon.png" alt="" width="512" height="512">
        <div><h3>{e(g['name'])}</h3><p>{e(g['short'])}</p>{pill(g)}<span class="go">See the game →</span></div>
      </div>
    </a>""" for g in gs)
    a, b = gs[0]["slug"], gs[1 % len(gs)]["slug"]
    body = f"""<section class="hero"><div class="wrap">
  <div>
    <span class="eyebrow">🍅 Indie mobile game studio</span>
    <h1>{e(s['headline_start'])} <span class="grad">{e(s['headline_end'])}</span></h1>
    <p class="lead">{e(s['tagline'])}</p>
    <div class="actions"><a class="btn" href="#join" data-track="hero: join">Join the testers</a><a class="btn ghost" href="#games">Explore our games</a></div>
  </div>
  <div class="collage" aria-hidden="true">
    <img class="b1" src="/{a}/banner.png" alt="" width="1024" height="500"><img class="b2" src="/{b}/banner.png" alt="" width="1024" height="500">
    <img class="i1" src="/{a}/icon.png" alt="" width="512" height="512"><img class="i2" src="/{b}/icon.png" alt="" width="512" height="512">
  </div>
</div></section>
<section class="block" id="games"><div class="wrap">
  <div class="head"><h2>Our games</h2><p>Made for quick, colourful sessions on your phone.</p></div>
  <div class="games">
{cards}
  </div>
</div></section>"""
    return page(f"{s['studio']} · {s['tagline'].rstrip('.')}", s["tagline"], body, s)


def game_page(s, g):
    slug = g["slug"]
    shots = "\n".join(f'    <figure><img src="/{slug}/shots/{i}.jpg" alt="{e(cap)}" loading="lazy"><figcaption>{e(cap)}</figcaption></figure>'
                      for i, cap in enumerate(g.get("screenshots", []), 1))
    feats = "\n".join(f"    <li><b>{e(t)}</b><span>{e(d)}</span></li>" for t, d in g.get("features", []))
    body = f"""<section class="ghero"><div class="wrap">
  <img class="gbanner" src="/{slug}/banner.png" alt="" width="1024" height="500">
  <div class="ghead">
      <div class="gtitle"><img class="gicon" src="/{slug}/icon.png" alt="{e(g['name'])} app icon" width="512" height="512"><div><h1>{e(g['name'])}</h1>{pill(g)}</div></div>
      <p class="lead">{e(g['description'])}</p>
      {store_badge(g)}
    <div class="join-card" id="join">
      <div><h2>Get early access</h2><p>Be one of the first to play {e(g['name'])}. Join the tester list and we'll send you an invite.</p></div>
      {wishlist_form(s, g)}
    </div>
  </div>
</div></section>
""" + (f"""<section class="block"><div class="wrap">
  <div class="head"><h2>Screenshots</h2></div>
  <div class="shots{' wide' if g.get('shots_wide') else ''}">
{shots}
  </div>
</div></section>
""" if shots else "") + (f"""<section class="block"><div class="wrap">
  <div class="head"><h2>Features</h2></div>
  <ul class="features">
{feats}
  </ul>
""" + (f'  <p class="muted">{e(g["credit"])}</p>\n' if g.get("credit") else "") + "</div></section>" if feats else "")
    return page(f"{g['name']} · {s['studio']}", g["short"], body, s, icon=f"/{slug}/icon.png",
                path=f"/{slug}/", image=f"/{slug}/banner.png", join_id="join-more")


def online_names(s):
    """Games with "online": true keep accounts on the studio's own game server."""
    return ", ".join(f'<a href="/{g["slug"]}/">{e(g["name"])}</a>' for g in s["games"] if g.get("online"))


def privacy(s):
    names = ", ".join(f'<a href="/{g["slug"]}/">{e(g["name"])}</a>' for g in s["games"])
    st, mail = e(s["studio"]), e(s["support_email"])
    online = online_names(s)
    no_account = ("The Games do not ask you to create an account and we do not ask for your name, email or phone number."
                  if not online else
                  f"Except for our online games ({online}), the Games do not ask you to create an account. We never ask "
                  "for your name, email or phone number.")
    local_note = "" if not online else " In online games, progress is saved on our game server instead (section 2)."
    collected = ("<p>We do not run our own servers and do not collect personal information ourselves. The third-party "
                 "services below, which the Games use, may collect information as described in their own policies.</p>"
                 if not online else
                 f"""<p>Our online games ({online}) use our own game server, hosted on Google Cloud. When you play one, the
  server stores the nickname you choose, your game progress (level, currencies, cards, deck, campaign progress and
  achievements) and your arena results. Your nickname, level, trophies and deck are shown to other players in rankings and
  battles. The server keeps short technical logs of requests (nickname and the action), and your IP address is used to
  connect you to it. We keep this data while the game is offered. To delete your account, email us your nickname.</p>
  <p>Apart from this, we do not collect personal information ourselves. The third-party services below, which the Games
  use, may collect information as described in their own policies.</p>""")
    delete_note = "" if not online else f" To delete an online game account, email us your nickname."
    body = f"""  <article class="policy wrap">
  <h1>Privacy Policy</h1>
  <p class="muted">{st} &middot; Last updated: {e(s['policy_updated'])}</p>

  <p>This policy applies to all mobile games published by <strong>{st}</strong> ("we", "us") on Google Play
  (each a "Game"), currently: {names}, and to this website (section 10). It explains what information the Games
  collect, how it is used and the choices you have. {no_account}</p>

  <h2>1. Information stored on your device</h2>
  <p>Your game progress (levels, coins, gems, upgrades, settings such as sound and vibration) is saved on your device.
  It is not sent to us. Deleting a Game deletes this data, unless you use cloud save (section 3).{local_note}</p>

  <h2>2. Information we collect</h2>
  {collected}

  <h2>3. Third-party services</h2>
  <ul>
    <li><strong>Google AdMob</strong> (advertising). The Games show ads: short ad breaks between rounds, and "rewarded"
      ads you choose to watch for an in-game bonus. AdMob may collect your device's advertising ID, IP address, device and
      app information and ad interaction data to show, measure and (if you agree) personalise ads.
      <a href="https://policies.google.com/technologies/partner-sites">How Google uses data from apps that use its services</a>.</li>
    <li><strong>Google User Messaging Platform</strong> (consent). In the EEA, the UK and Switzerland, and where else
      required, the Games ask for your consent before personalised ads are shown. You can change your choice at any time
      from a Game's Settings ("Privacy").</li>
    <li><strong>Google Analytics for Firebase</strong> (game analytics). The Games send anonymous usage events (for
      example rounds started and finished, levels cleared, upgrades bought, tutorial completion, ads watched and
      purchases) with an app instance ID, the advertising ID, device and app information and an approximate location
      derived from the IP address. We use this only in aggregate to improve the Games. The data is kept for 2 months.
      <a href="https://firebase.google.com/support/privacy">Firebase privacy information</a>.</li>
    <li><strong>Google Play Billing</strong> (in-app purchases). Purchases are handled by Google Play. We never see your
      payment details; we only receive a confirmation and an order ID so the purchase can be delivered and restored.
      <a href="https://payments.google.com/payments/apis-secure/u/0/get_legal_document?ldo=0&amp;ldt=privacynotice">Google Payments Privacy Notice</a>.</li>
    <li><strong>Google Play Games Services</strong> (sign-in and cloud save). If you use Google Play Games, a Game signs
      you in automatically when it starts; your Play Games player ID and your saved game are then stored in your Google
      account so progress can be restored on another device. You can decline or sign out in Play Games at any time.
      <a href="https://policies.google.com/privacy">Google Privacy Policy</a>.</li>
    <li><strong>Unity</strong> (game engine). The Games are built with Unity, which may collect basic, non-identifying
      device and performance information.
      <a href="https://unity.com/legal/game-player-and-app-user-privacy-policy">Unity Player Privacy Policy</a>.</li>
  </ul>
  <p>Not every Game uses every service above; a Game never uses a service that is not listed here.</p>

  <h2>4. How information is used</h2>
  <ul>
    <li>to show ads and give you the rewards for watching them;</li>
    <li>to process and restore in-app purchases;</li>
    <li>to save and restore your progress (if you use cloud save);</li>
    <li>to understand, in aggregate, how the Games are played (for example where players get stuck) and improve them;</li>
    <li>to keep the Games working, fix problems and prevent fraud.</li>
  </ul>
  <p>We do not sell your personal information.</p>

  <h2>5. Your choices</h2>
  <ul>
    <li><strong>Ad personalisation:</strong> change your consent in a Game's Settings, or reset / opt out of your
      advertising ID in your phone's settings (Android: Settings &gt; Google &gt; Ads).</li>
    <li><strong>No ads:</strong> a Game's "No Ads" purchase removes its ad breaks and gives ad rewards instantly, without ads.</li>
    <li><strong>Cloud save:</strong> you can decline the Play Games sign-in, or sign out of Play Games at any time.</li>
    <li><strong>Deletion:</strong> uninstall a Game to delete its local data. To delete cloud-saved data, remove the Game's
      data from your Google Play Games settings, or contact us.{delete_note}</li>
  </ul>

  <h2>6. Your rights (GDPR, UK GDPR, CCPA and similar laws)</h2>
  <p>Depending on where you live, you may have the right to access, correct or delete personal information, to object to
  or restrict its processing, and to withdraw consent. We handle requests about the data we hold ourselves (online game
  accounts and the tester list) directly; most other requests are handled by the services in section 3, and we will
  help you with any request sent to the contact address below. The legal bases for processing are your consent (personalised ads) and our legitimate interest in providing and
  improving the Games.</p>

  <h2>7. Children</h2>
  <p>The Games are not directed at children under 13 (or the minimum age in your country) and we do not knowingly collect
  personal information from them. If you believe a child has provided personal information, contact us and we will help
  remove it.</p>

  <h2>8. Data retention and security</h2>
  <p>Local data stays on your device until you delete the Game. Third-party services keep data according to their own
  policies. We use the security measures provided by these services; no method of transmission or storage is completely
  secure.</p>

  <h2>9. Changes to this policy</h2>
  <p>We may update this policy. The date at the top shows the latest version; important changes will be announced in the
  Games or on their store pages.</p>

  <h2 id="website">10. This website</h2>
  <p><strong>Analytics.</strong> This website uses Google Analytics and Microsoft Clarity to understand how it is used:
  which pages are visited, for how long, what is clicked and scrolled, which site or ad campaign brought the visitor, and
  the device, browser and approximate location (from the IP address). Clarity can replay a visit (mouse movement, clicks
  and scrolling) with text you type hidden. In the EEA, the UK and Switzerland, these cookies are only set after you
  click "Accept"; elsewhere you can turn them off with "Decline". You can change your choice at any time with
  "Cookie settings" at the bottom of every page.
  <a href="https://policies.google.com/technologies/partner-sites">How Google uses this data</a>,
  <a href="https://privacy.microsoft.com/privacystatement">Microsoft Privacy Statement</a>.</p>
  <p><strong>Tester list.</strong> If you join the tester list, we store your email address, the game you signed up
  for, the page and the ad campaign that brought you, and the date, in our Google Workspace (Google Sheets). We use it
  only to invite you to test our games on Google Play and to tell you when a game launches. To let you install test
  versions, we may add your address to our testers Google Group. We keep it until you ask us to remove it: email us and
  we will delete it and remove you from the group. The legal basis is your consent.</p>

  <h2>11. Contact</h2>
  <p>{st}, {e(s['country'])}<br>Email: <a href="mailto:{mail}">{mail}</a></p>
  </article>
"""
    return page(f"Privacy Policy · {s['studio']}", f"Privacy policy for all {s['studio']} games.", body, s, path="/privacy-policy.html")


def terms(s):
    names = ", ".join(f'<a href="/{g["slug"]}/">{e(g["name"])}</a>' for g in s["games"])
    st, mail = e(s["studio"]), e(s["support_email"])
    online = online_names(s)
    online_terms = "" if not online else (
        f" In our online games ({online}), progress is stored on our game server, and some opponents and ranking"
        " entries are computer-controlled players.")
    body = f"""  <article class="policy wrap">
  <h1>Terms of Service</h1>
  <p class="muted">{st} &middot; Last updated: {e(s.get('terms_updated', s['policy_updated']))}</p>

  <p>These terms apply to all mobile games published by <strong>{st}</strong> ("we", "us") on Google Play (each a
  "Game"), currently: {names}. By downloading or playing a Game you agree to these terms. If you do not agree, please do
  not use the Game. Our <a href="/privacy-policy.html">Privacy Policy</a> explains how information is handled.</p>

  <h2>1. Your licence</h2>
  <p>We give you a personal, non-exclusive, non-transferable, revocable licence to download and play the Games on your
  own devices for your own non-commercial entertainment. The Games, including their code, art, music, characters and
  names, belong to {st} or its licensors. You may not copy, modify, sell, rent, reverse engineer or redistribute a Game,
  except where the law expressly allows it.</p>

  <h2>2. Virtual items and currency</h2>
  <p>The Games contain virtual items such as coins, gems, boosts, passes and upgrades ("Virtual Items"), some of which can
  be bought with real money. Virtual Items are licensed to you, not sold; they have <strong>no real-world monetary
  value</strong>, cannot be exchanged for money or anything of value outside the Game, and cannot be transferred or sold
  to anyone else. We may change, rebalance or remove Virtual Items (for example in an update), and time-limited items such
  as passes expire as described in the Game.</p>

  <h2>3. Purchases and refunds</h2>
  <p>All purchases are made through Google Play and are subject to Google Play's terms and its refund policy. Purchases
  are final once the Virtual Item is delivered, except where Google Play's policy or applicable law gives you a right to
  a refund. If a purchase was charged but not delivered, contact us and we will help, or request a refund from Google
  Play. Purchases that remove ads remove the Game's ad breaks; rewards that are normally earned by watching an ad are then
  given without one. Your purchases can be restored on the same Google account with the Game's "Restore purchases"
  option.</p>

  <h2>4. Ads</h2>
  <p>Free versions of the Games show ads, including short ad breaks between rounds and optional ads you can choose to
  watch for a reward. Ads are provided by third parties; we are not responsible for the content of third-party ads or
  the sites they link to.</p>

  <h2>5. Fair play</h2>
  <p>Please do not cheat. You agree not to use hacks, modified versions, bots, exploits of bugs, or any other unauthorised
  means to gain an advantage, obtain Virtual Items or interfere with a Game. We may remove Virtual Items or progress
  obtained this way, and may suspend access to features for anyone who breaks these terms.</p>

  <h2>6. Progress, updates and availability</h2>
  <p>Progress is stored on your device, and in your Google account if you use cloud save. Uninstalling a Game without
  cloud save deletes local progress, and we cannot recover it. We may update a Game at any time, which may change
  features or gameplay, and some updates may be required to keep playing. We may stop offering or supporting a Game; if a
  Game is discontinued, Virtual Items in it may stop being usable, subject to applicable law.{online_terms}</p>

  <h2>7. Disclaimers</h2>
  <p>The Games are provided "as is" and "as available". To the fullest extent permitted by law, we make no warranties
  of any kind, including that a Game will be uninterrupted, error-free or compatible with every device.</p>

  <h2>8. Limitation of liability</h2>
  <p>To the fullest extent permitted by law, {st} is not liable for any indirect, incidental, special or consequential
  damages, or for loss of data or progress, arising from your use of the Games. Our total liability for any claim
  relating to the Games is limited to the amount you paid us for the Game or Virtual Items in the 12 months before the
  claim. Nothing in these terms limits rights you have as a consumer that cannot be limited by contract.</p>

  <h2>9. Third-party services</h2>
  <p>The Games use services provided by third parties, such as Google Play, Google Play Games, AdMob and Firebase. Your
  use of those services is also subject to their own terms.</p>

  <h2>10. Changes to these terms</h2>
  <p>We may update these terms. The date at the top shows the latest version. If you keep playing after an update, the
  new terms apply; important changes will be announced in the Games or on their store pages.</p>

  <h2>11. Governing law</h2>
  <p>These terms are governed by the laws of the State of Israel, without regard to its conflict-of-laws rules, unless
  the mandatory consumer laws of your country of residence say otherwise.</p>

  <h2>12. Contact</h2>
  <p>{st}, {e(s['country'])}<br>Email: <a href="mailto:{mail}">{mail}</a></p>
  </article>
"""
    return page(f"Terms of Service · {s['studio']}", f"Terms of service for all {s['studio']} games.", body, s, path="/terms.html")


def write(rel, text):
    path = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def main():
    with open(os.path.join(SRC, "studio.json"), encoding="utf-8") as f:
        s = json.load(f)
    write("index.html", home(s))
    write("privacy-policy.html", privacy(s))
    write("terms.html", terms(s))
    write("app-ads.txt", "".join(f"google.com, {p}, DIRECT, f08c47fec0942fa0\n" for p in s["admob_publisher_ids"]))
    write("CNAME", s["domain"] + "\n")
    for g in s["games"]:
        slug = g["slug"]
        write(f"{slug}/index.html", game_page(s, g))
        src = os.path.join(SRC, "games", slug)
        dst = os.path.join(OUT, slug)
        for name in ("icon.png", "banner.png"):
            shutil.copy2(os.path.join(src, name), os.path.join(dst, name))
        shots = os.path.join(src, "shots")
        if os.path.isdir(shots):
            shutil.rmtree(os.path.join(dst, "shots"), ignore_errors=True)
            shutil.copytree(shots, os.path.join(dst, "shots"))
    # The studio favicon: a game's icon ("favicon_game", else the first game) until the studio has its own logo.
    fav = s.get("favicon_game", s["games"][0]["slug"])
    shutil.copy2(os.path.join(SRC, "games", fav, "icon.png"), os.path.join(OUT, "favicon.png"))
    print("built:", ", ".join(["/", "/privacy-policy.html", "/terms.html", "/app-ads.txt"] + [f"/{g['slug']}/" for g in s["games"]]))


if __name__ == "__main__":
    main()
