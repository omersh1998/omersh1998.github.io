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
  @font-face { font-family: "Red Hat Display"; font-weight: 400 800; font-display: swap; src: url(/fonts/red-hat-display.woff2) format("woff2"); }
  @font-face { font-family: "Tilt Warp"; font-weight: 400; font-display: swap; src: url(/fonts/tilt-warp.woff2) format("woff2"); }
  :root { --bg: #fffaf5; --sky1: #fffaf4; --sky2: #ffe9da; --sky3: #ffd9c2; --card: #ffffff; --ink: #4a1610; --text: #3d2a27; --muted: #7a605b;
          --line: color-mix(in srgb, var(--ink) 14%, transparent); --accent: #e8462f; --accent-d: #a92a16; --accent2: #ff8a3d;
          --accent-ink: #fff; --accent-text: #c4321c; --sun: #ffc93c; --leaf: #8fd3f4; --leaf-hi: #c4ebff; --good: #1f9d55; --black: #1b0c0a;
          --shadow: 0 24px 50px -22px rgba(74,22,16,.45); }
  * { box-sizing: border-box; }
  html, body { overflow-x: clip; }
  html { scroll-behavior: smooth; scroll-padding-top: 90px; }
  body { margin: 0; background: var(--bg); color: var(--text); font: 17px/1.55 "Red Hat Display", system-ui, -apple-system, "Segoe UI", sans-serif;
         -webkit-font-smoothing: antialiased; }
  h1, h2, h3, .brand, .ribbon b { font-family: "Tilt Warp", "Red Hat Display", system-ui, sans-serif; font-weight: 400; color: var(--ink);
                                  letter-spacing: -.015em; line-height: 1.04; }
  a { color: var(--accent-text); }
  img { max-width: 100%; height: auto; }
  :focus-visible { outline: 3px solid var(--accent2); outline-offset: 3px; }
  .wrap { max-width: 1160px; margin: 0 auto; padding: 0 22px; }
  .muted { color: var(--muted); }
  [hidden] { display: none !important; }
  .sr { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; }
  .dots { background-image: radial-gradient(color-mix(in srgb, var(--ink) 10%, transparent) 1.3px, transparent 1.6px); background-size: 24px 24px; }

  .nav { position: sticky; top: 0; z-index: 20; background: color-mix(in srgb, var(--sky1) 78%, transparent);
         backdrop-filter: saturate(1.4) blur(14px); -webkit-backdrop-filter: saturate(1.4) blur(14px); }
  .nav .wrap { display: flex; align-items: center; justify-content: space-between; height: 76px; }
  .brand { display: flex; align-items: center; gap: 8px; white-space: nowrap; font-size: 26px; color: var(--ink); text-decoration: none; }
  .brand em { font-style: normal; color: var(--accent); }
  .logo { font-size: 30px; line-height: 1; filter: drop-shadow(0 3px 0 rgba(74,22,16,.25)); }
  .nav nav { display: flex; align-items: center; gap: 30px; }
  .nav nav a:not(.btn) { color: var(--ink); text-decoration: none; font-weight: 700; font-size: 16px; }
  .nav nav a:not(.btn):hover { color: var(--accent); }
  @media (max-width: 640px) { .nav nav a:not(.btn) { display: none; } .brand { font-size: 20px; } .logo { font-size: 24px; } .nav .wrap { height: 64px; } .nav .btn.sm { padding: 9px 12px; font-size: 12px; } }

  .btn { display: inline-flex; align-items: center; justify-content: center; gap: 10px; border: 0; cursor: pointer; font: inherit;
         font-weight: 800; color: var(--accent-ink); background: var(--accent); padding: 15px 26px; border-radius: 16px; text-decoration: none;
         white-space: nowrap; box-shadow: 0 6px 0 var(--accent-d), 0 18px 40px -12px rgba(232,70,47,.55); transition: transform .12s, box-shadow .12s; }
  .btn:hover { transform: translateY(-2px); box-shadow: 0 8px 0 var(--accent-d), 0 22px 40px -12px rgba(232,70,47,.6); }
  .btn:active { transform: translateY(5px); box-shadow: 0 1px 0 var(--accent-d); }
  .btn:disabled { opacity: .6; cursor: wait; transform: none; }
  .btn.sm { padding: 11px 18px; font-size: 13px; letter-spacing: .02em; text-transform: uppercase; border-radius: 14px;
            box-shadow: 0 4px 0 var(--accent-d); }
  .btn.sm:active { transform: translateY(3px); box-shadow: 0 1px 0 var(--accent-d); }
  .btn.ghost { background: var(--card); color: var(--ink); box-shadow: 0 0 0 2px var(--ink) inset, 0 5px 0 var(--ink); }
  .btn.ghost:active { box-shadow: 0 0 0 2px var(--ink) inset, 0 1px 0 var(--ink); }
  .btn.store { background: var(--black); box-shadow: 0 6px 0 #000, 0 18px 40px -12px rgba(74,22,16,.5); padding: 11px 24px 11px 20px;
               text-align: left; line-height: 1.1; font-size: 22px; letter-spacing: -.01em; }
  .btn.store small { display: block; font-size: 11px; font-weight: 600; letter-spacing: 0; }
  .btn.store svg { width: 26px; height: 26px; flex: none; }

  .eyebrow { display: inline-flex; align-items: center; gap: 10px; font-size: 14px; font-weight: 600; color: var(--ink); background: var(--card);
             border: 2px solid var(--ink); box-shadow: 0 4px 0 var(--ink); padding: 7px 16px; border-radius: 999px; margin-bottom: 26px; }
  .eyebrow::before { content: ""; width: 9px; height: 9px; border-radius: 50%; background: var(--accent); box-shadow: 0 0 0 4px rgba(232,70,47,.25);
                     animation: pulse 1.6s ease-in-out infinite; }
  @keyframes pulse { 50% { box-shadow: 0 0 0 7px rgba(232,70,47,0); } }
  .hl { color: var(--accent); white-space: nowrap; padding-bottom: .12em;
        background: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 200 16' preserveAspectRatio='none'%3E%3Cpath d='M3 11 Q50 3 100 8 T197 6' fill='none' stroke='%23ffc93c' stroke-width='5' stroke-linecap='round'/%3E%3C/svg%3E") bottom / 100% .28em no-repeat; }

  .hero { position: relative; isolation: isolate; overflow: hidden; padding: 56px 0 150px; margin-top: -76px; padding-top: 140px;
          background: linear-gradient(var(--sky1) 0, var(--sky2) 60%, var(--sky3) 100%); }
  .hero::before { content: ""; position: absolute; z-index: -1; width: 520px; height: 160px; right: 4%; top: 120px; border-radius: 999px; background: #fff;
                  opacity: .7; box-shadow: -180px 260px 0 -30px #fff, 120px 80px 0 -50px #fff; filter: blur(2px); }
  .hero .wrap { display: grid; grid-template-columns: 1.08fr 1fr; gap: 40px; align-items: center; }
  .hero h1 { font-size: clamp(44px, 6.2vw, 72px); margin: 0 0 22px; }
  .lead { font-size: clamp(17px, 2vw, 20px); color: var(--muted); max-width: 32em; margin: 0 0 32px; }
  .actions { display: flex; gap: 16px; flex-wrap: wrap; align-items: center; }
  .fine-line { font-size: 14px; color: var(--muted); margin: 18px 0 0; }
  @media (max-width: 520px) { .actions .btn { flex: 1 1 100%; } }
  .on-iphone { display: none; }
  .is-iphone .on-iphone { display: block; }
  .is-iphone .not-iphone, .is-android .ghead .appstore { display: none; }
  .stage { position: relative; display: grid; place-items: center; min-height: 540px; }
  .phone { width: min(270px, 70vw); background: var(--black); padding: 10px; border-radius: 44px; box-shadow: var(--shadow), 0 0 0 2px #3a2522 inset;
           position: relative; }
  .phone::before { content: ""; position: absolute; top: 20px; left: 50%; translate: -50%; width: 32%; height: 22px; border-radius: 99px; background: var(--black); z-index: 1; }
  .phone img { display: block; width: 100%; aspect-ratio: 9 / 16; object-fit: cover; border-radius: 34px; }
  .stage .phone { transform: rotate(4deg); }
  .bubble { position: absolute; z-index: 2; background: var(--card); color: var(--ink); font-weight: 700; font-size: 15px; padding: 11px 16px;
            border-radius: 18px; box-shadow: 0 0 0 2px var(--ink) inset, 0 5px 0 var(--ink); max-width: 230px; line-height: 1.3;
            animation: bob 5s ease-in-out infinite; }
  .bubble.b1 { top: 12%; left: -2%; } .bubble.b2 { bottom: 26%; right: -4%; background: var(--sun); animation-delay: -2.5s; }
  .bubble.b3 { top: 48%; left: 0; background: var(--accent); color: #fff; box-shadow: 0 5px 0 var(--accent-d); animation-delay: -1.2s; }
  .sticker { position: absolute; z-index: 2; width: 110px; border-radius: 28px; border: 5px solid #fff; box-shadow: var(--shadow);
             bottom: 2%; left: 8%; rotate: -10deg; animation: bob 4s ease-in-out infinite; }
  @keyframes bob { 50% { transform: translateY(-10px); } }
  @media (max-width: 900px) { .hero .wrap { grid-template-columns: 1fr; } .hero { padding-bottom: 130px; } .stage { min-height: 0; padding: 20px 0 30px; width: min(100%, 440px); margin: 0 auto; } }
  @media (max-width: 520px) { .bubble { font-size: 13px; max-width: 170px; padding: 8px 12px; } .bubble.b1 { left: 0; } .bubble.b2 { right: 0; }
                              .bubble.b3 { left: 0; } .sticker { width: 80px; left: 2%; } .hero { padding-top: 110px; } }

  .hill { position: relative; z-index: 3; height: 120px; margin-top: -110px; background: var(--leaf);
          border-radius: 60% 60% 0 0 / 100% 100% 0 0; box-shadow: inset 0 12px 0 var(--leaf-hi); width: 130%; margin-left: -15%; }
  .ribbon { position: relative; z-index: 4; background: var(--accent); color: #fff; transform: rotate(-2deg); margin: -64px -30px 0;
            padding: 16px 0; overflow: hidden; box-shadow: 0 6px 0 var(--accent-d); }
  .ribbon .track { display: flex; align-items: baseline; gap: 26px; width: max-content; animation: marquee 50s linear infinite; white-space: nowrap; }
  .ribbon b { color: #fff; font-size: 26px; }
  .ribbon small { font-size: 14px; opacity: .9; }
  .ribbon i { color: var(--sun); font-style: normal; font-size: 18px; }
  @keyframes marquee { to { transform: translateX(-50%); } }

  .block { padding: 90px 0; }
  .head { margin-bottom: 40px; }
  .head.center { text-align: center; max-width: 760px; margin: 0 auto 64px; }
  .head h2 { font-size: clamp(34px, 5vw, 52px); margin: 0; }
  .head p { margin: 14px 0 0; color: var(--muted); font-size: 19px; }
  .num { display: block; font-size: 13px; font-weight: 800; letter-spacing: .14em; text-transform: uppercase; color: var(--accent-text); margin-bottom: 12px; }
  .row { display: grid; grid-template-columns: 1fr 1fr; gap: 60px; align-items: center; }
  .row + .row { margin-top: 110px; }
  .row:nth-child(even) .media { order: -1; }
  .row h3 { font-size: clamp(32px, 4.2vw, 46px); margin: 0 0 14px; }
  .row p { color: var(--muted); font-size: 18px; margin: 0 0 20px; max-width: 30em; }
  .row .icon { width: 76px; height: 76px; border-radius: 22px; box-shadow: 0 5px 0 var(--line); margin-bottom: 18px; display: block; }
  .media { position: relative; display: grid; place-items: center; }
  .media .phone { transform: rotate(-3deg); }
  .row:nth-child(even) .media .phone { transform: rotate(3deg); }
  .media .blob { position: absolute; inset: 8% 10%; border-radius: 50%; background: radial-gradient(circle, var(--sky3), transparent 70%); z-index: -1; }
  .tablet { background: var(--black); padding: 10px; border-radius: 30px; box-shadow: var(--shadow); width: 100%; transform: rotate(-2deg); }
  .tablet img { display: block; width: 100%; border-radius: 22px; }
  @media (max-width: 820px) { .row { grid-template-columns: 1fr; gap: 36px; } .row:nth-child(even) .media { order: 0; } .row + .row { margin-top: 80px; } }
  .pill { display: inline-flex; align-items: center; gap: 8px; font-size: 13px; font-weight: 700; padding: 5px 12px; border-radius: 999px;
          background: var(--card); box-shadow: 0 0 0 2px var(--line) inset; color: var(--ink); margin: 0 10px 20px 0; }
  .pill::before { content: ""; width: 8px; height: 8px; border-radius: 50%; background: var(--accent2); }
  .pill.live::before { background: var(--good); }

  .join-card { position: relative; overflow: hidden; border-radius: 40px; padding: clamp(32px, 6vw, 72px); display: grid;
               grid-template-columns: 1.1fr 1fr; gap: 40px; align-items: center; color: #ffeee6;
               background: radial-gradient(50% 80% at 100% 0%, rgba(255,138,61,.5), transparent 70%), radial-gradient(40% 60% at 0% 100%, rgba(232,70,47,.55), transparent 70%), #4a1610; }
  .join-card::after { content: ""; position: absolute; inset: 0; pointer-events: none;
                      background-image: radial-gradient(rgba(255,255,255,.08) 1.3px, transparent 1.6px); background-size: 24px 24px; }
  .join-card > * { position: relative; z-index: 1; }
  .join-card h2 { font-size: clamp(32px, 4.6vw, 50px); margin: 0 0 14px; color: #fff; }
  .join-card h2 .hl { color: var(--sun); }
  .join-card p { margin: 0; opacity: .85; font-size: 18px; }
  @media (max-width: 760px) { .join-card { grid-template-columns: 1fr; border-radius: 30px; } }
  .wishlist { position: relative; }
  .wishlist .field { display: flex; gap: 6px; background: #fff; padding: 7px; border-radius: 20px; box-shadow: 0 6px 0 rgba(0,0,0,.35); }
  .wishlist .field:focus-within { outline: 3px solid var(--sun); outline-offset: 3px; }
  .wishlist input[type=email] { flex: 1; min-width: 0; border: 0; background: transparent; font: inherit; padding: 10px 12px; color: var(--black); outline: none; }
  .wishlist .btn { box-shadow: 0 4px 0 var(--accent-d); padding: 13px 22px; }
  @media (max-width: 420px) { .wishlist .field { flex-direction: column; } }
  .wishlist .fine { font-size: 13px; opacity: .75; margin: 14px 0 0; }
  .wishlist .fine a { color: inherit; }
  .wishlist .msg { min-height: 1.4em; margin: 8px 0 0; font-weight: 700; }
  .wishlist.done .field, .wishlist.done .fine { display: none; }
  .wishlist.done .msg { font-size: 18px; }
  .hp { position: absolute; left: -9999px; }

  .ghero { position: relative; isolation: isolate; margin-top: -76px; padding: 130px 0 70px;
           background: linear-gradient(var(--sky1) 0, var(--sky2) 70%, var(--bg) 100%); }
  .ghero .wrap { display: grid; grid-template-columns: 1fr 1.1fr; gap: 50px; align-items: center; }
  .gbanner { grid-column: 2; grid-row: 1; width: 100%; aspect-ratio: 1024 / 500; object-fit: cover; border-radius: 30px; display: block;
             border: 8px solid #fff; box-shadow: var(--shadow); transform: rotate(2deg); }
  .ghead { grid-column: 1; grid-row: 1; }
  .gtitle { display: flex; gap: 18px; align-items: center; }
  .gicon { width: 96px; height: 96px; border-radius: 26px; border: 4px solid #fff; box-shadow: 0 5px 0 var(--line); background: var(--card); flex: none; rotate: -4deg; }
  .gtitle h1 { font-size: clamp(38px, 5.4vw, 60px); margin: 0 0 8px; }
  .gtitle .pill { margin-bottom: 0; }
  .ghead .lead { margin: 22px 0 26px; }
  .ghead .join-card { grid-template-columns: 1fr; gap: 16px; padding: 30px; border-radius: 30px; margin-top: 30px; }
  .ghead .join-card h2 { font-size: 30px; margin: 0 0 6px; }
  .ghead .join-card p { font-size: 16px; }
  @media (max-width: 900px) { .ghero .wrap { grid-template-columns: 1fr; gap: 30px; } .gbanner, .ghead { grid-column: 1; grid-row: auto; } .gbanner { transform: none; }
                              .ghero { padding-top: 100px; } }

  .shots { display: grid; grid-auto-flow: column; grid-auto-columns: minmax(170px, 62%); gap: 22px; overflow-x: auto;
           scroll-snap-type: x mandatory; padding: 6px 4px 18px; }
  .shots figure { margin: 0; scroll-snap-align: start; }
  .shots img { width: 100%; display: block; background: var(--black); border: 9px solid var(--black); border-radius: 34px; box-shadow: var(--shadow); }
  .shots figcaption { font-size: 15px; font-weight: 700; color: var(--ink); margin-top: 12px; text-align: center; }
  @media (min-width: 760px) { .shots { grid-auto-columns: calc((100% - 66px) / 4); } }
  .shots.wide { grid-auto-columns: minmax(270px, 88%); }
  .shots.wide img { border-radius: 26px; }
  @media (min-width: 760px) { .shots.wide { grid-auto-columns: calc((100% - 22px) / 2); } }
  .features { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 240px), 1fr)); gap: 20px; padding: 0; list-style: none; margin: 0; }
  .features li { background: var(--card); border-radius: 26px; padding: 26px; box-shadow: 0 0 0 2px var(--line) inset, 0 6px 0 var(--line); }
  .features b { display: block; font-family: "Tilt Warp", sans-serif; font-weight: 400; color: var(--ink); font-size: 22px; margin-bottom: 8px; line-height: 1.15; }
  .features span { color: var(--muted); font-size: 16px; }

  .policy { max-width: 800px; padding-top: 50px; padding-bottom: 20px; }
  .policy h1 { font-size: clamp(38px, 6vw, 56px); margin: 0 0 10px; }
  .policy h2 { font-size: 26px; margin: 40px 0 10px; }
  .policy p, .policy li { overflow-wrap: anywhere; }

  .foot { margin-top: 40px; padding: 40px 0 60px; color: var(--muted); font-size: 15px; border-top: 2px solid var(--line); }
  .foot .wrap { display: flex; gap: 18px 28px; flex-wrap: wrap; align-items: center; justify-content: space-between; }
  .foot .brand { font-size: 22px; }
  .foot nav { display: flex; gap: 18px 24px; flex-wrap: wrap; align-items: center; }
  .foot nav a, .linkbtn { color: var(--ink); font-weight: 600; text-decoration: none; }
  .foot nav a:hover, .linkbtn:hover { color: var(--accent); }
  .foot .copy { flex-basis: 100%; font-size: 13px; }
  .linkbtn { background: none; border: 0; font: inherit; padding: 0; cursor: pointer; }

  .consent { position: fixed; z-index: 30; left: 16px; right: 16px; bottom: 16px; max-width: 580px; margin: 0 auto; display: flex; gap: 14px;
             align-items: center; flex-wrap: wrap; justify-content: flex-end; background: var(--card); border-radius: 22px; padding: 16px 18px;
             box-shadow: 0 0 0 2px var(--ink) inset, 0 6px 0 var(--ink); font-size: 14px; }
  .consent p { margin: 0; flex: 1 1 260px; }
  .consent div { display: flex; gap: 10px; }
  @media (prefers-reduced-motion: reduce) { html { scroll-behavior: auto; } *, *::before { transition: none !important; animation: none !important; } }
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


# Marks iPhones and Android phones on <html> before the page is drawn, so the right play button shows at once.
# iPads say they are Macs, so they get the web game.
DEVICE_SCRIPT = ('<script>(function(u,c){if(/iPhone|iPod/.test(u))c.add("is-iphone");else if(/Android/.test(u))c.add("is-android")})'
                 '(navigator.userAgent,document.documentElement.classList)</script>\n')


def page(title, desc, body, s, icon="/favicon.png", path="/", image=None, join_id="join", app_store_id=None):
    cfg = json.dumps({"ga4": s.get("ga4_id", ""), "clarity": s.get("clarity_id", ""), "wishlist": s.get("wishlist_endpoint", "")}).replace("</", "<\\/")
    mail = e(s["support_email"])
    app_banner = f'<meta name="apple-itunes-app" content="app-id={app_store_id}">\n' if app_store_id else ""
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
<link rel="preload" href="/fonts/tilt-warp.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonts/red-hat-display.woff2" as="font" type="font/woff2" crossorigin>
<style>{CSS}</style>
{DEVICE_SCRIPT}{app_banner}<script>{SCRIPT.replace("__CFG__", cfg)}</script>
</head>
<body>
<header class="nav"><div class="wrap">
  {brand(s)}
  <nav><a href="/#games">Games</a><a href="/#join">Testers</a><a href="mailto:{mail}">Contact</a><a class="btn sm" href="#join" data-track="nav: join">Join the testers</a></nav>
</div></header>
<main>
{body}
{join_section(s, join_id)}
</main>
<footer class="foot"><div class="wrap">
  {brand(s)}
  <nav>
    <a href="/privacy-policy.html">Privacy Policy</a>
    <a href="/terms.html">Terms of Service</a>
    <a href="mailto:{mail}">{mail}</a>
    <button class="linkbtn" id="cookie-settings" type="button">Cookie settings</button>
  </nav>
  <span class="copy">© 2026 {e(s['studio'])} · {e(s['country'])} · Made with love (and tomatoes) for players everywhere.</span>
</div></footer>
<div class="consent" id="consent" role="region" aria-label="Cookie choice" hidden>
  <p>We use cookies to count visits and see what gets clicked, so we can make this site better. <a href="/privacy-policy.html#website">Learn more</a></p>
  <div><button class="btn ghost sm" type="button" data-consent="denied">Decline</button><button class="btn sm" type="button" data-consent="granted">Accept</button></div>
</div>
</body>
</html>
"""


def brand(s):
    first, _, last = s["studio"].rpartition(" ")
    return f'<a class="brand" href="/"><span class="logo" aria-hidden="true">🍅</span><span>{e(first)} <em>{e(last)}</em></span></a>'


PLAY_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="#34a853" d="M3.6 1.8 13.4 12 3.6 22.2a1.6 1.6 0 0 1-.6-1.3V3.1c0-.5.2-1 .6-1.3z"/><path fill="#fbbc04" d="m16.8 8.6 3.5 2c1 .6 1 2.2 0 2.8l-3.5 2L13.4 12z"/><path fill="#ea4335" d="M13.4 12 3.6 22.2c.5.4 1.2.5 1.9.1l11.3-6.9z"/><path fill="#4285f4" d="M3.6 1.8c.5-.4 1.2-.5 1.9-.1l11.3 6.9L13.4 12z"/></svg>'


APPLE_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M17.05 12.54c-.03-2.7 2.2-4 2.3-4.06-1.25-1.83-3.2-2.08-3.9-2.11-1.65-.17-3.23.97-4.07.97-.84 0-2.13-.95-3.5-.92-1.8.03-3.47 1.05-4.4 2.66-1.88 3.26-.48 8.08 1.35 10.72.9 1.3 1.96 2.75 3.36 2.7 1.35-.05 1.86-.87 3.49-.87s2.09.87 3.51.84c1.45-.02 2.37-1.32 3.25-2.62 1.03-1.5 1.45-2.96 1.47-3.03-.03-.02-2.83-1.09-2.86-4.28zM14.37 4.6c.74-.9 1.24-2.15 1.1-3.4-1.07.05-2.36.71-3.12 1.6-.69.8-1.29 2.07-1.13 3.29 1.19.09 2.4-.6 3.15-1.49z"/></svg>'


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
    <div><h2>Play our games <span class="hl">before anyone</span> else.</h2>
      <p>Join the tester list and get invited to early versions on Google Play, plus a heads-up the day a new game launches.</p></div>
    {wishlist_form(s)}
  </div></div></section>"""


def store_badge(g):
    """Store buttons: the App Store if the game has an "app_store_id", Google Play if its status is "live"."""
    ios = ""
    if g.get("app_store_id"):
        ios = (f'<a class="btn store appstore" href="https://apps.apple.com/app/id{g["app_store_id"]}" data-track="download on the app store">'
               f'{APPLE_SVG}<span><small>Download on the</small>App Store</span></a>')
    if g.get("status") == "live":
        url = "https://play.google.com/store/apps/details?id=" + g["package"]
        return ios + f'<a class="btn store" href="{url}" data-track="get it on google play">{PLAY_SVG}<span><small>GET IT ON</small>Google Play</span></a>'
    return ios


def play_buttons(g):
    """Game page buttons. With a "web_url": iPhones get the App Store first and a small browser link, others "Play now"."""
    badge, url = store_badge(g), g.get("web_url")
    if not url:
        return f'<div class="actions">{badge}</div>' if badge else ""
    if not g.get("app_store_id"):
        return f'<div class="actions"><a class="btn" href="{url}" data-track="play in browser">Play now</a>{badge}</div>'
    return (f'<div class="actions"><a class="btn not-iphone" href="{url}" data-track="play in browser">Play now</a>{badge}</div>'
            f'<p class="fine-line on-iphone"><a href="{url}?web" data-track="play in browser (iphone)">Or play in your browser</a></p>')


def status_text(g):
    if g.get("app_store_id"):
        return "Out now" if g.get("status") == "live" else "Out now on iPhone"
    return "Out now" if g.get("status") == "live" else "In testing"


def pill(g):
    if g.get("app_store_id"):
        android = "" if g.get("status") == "live" else " · Android coming soon"
        return f'<span class="pill live">{status_text(g)}{android}</span>'
    return '<span class="pill live">Out now on Google Play</span>' if g.get("status") == "live" else '<span class="pill">In testing · coming soon</span>'


def device(g):
    """A game's first screenshot in a phone (portrait) or tablet (landscape) frame; the banner if it has none."""
    src = f"/{g['slug']}/shots/1.jpg" if g.get("screenshots") else f"/{g['slug']}/banner.png"
    kind = "tablet" if g.get("shots_wide") or not g.get("screenshots") else "phone"
    return f'<div class="{kind}"><img src="{src}" alt="{e(g["name"])} gameplay" loading="lazy"></div>'


def ios_note(g):
    """One line for a game that has another name on the App Store ("ios_name" in studio.json)."""
    return f'<p class="fine">On iPhone, this game is called <strong>{e(g["ios_name"])}</strong>.</p>' if g.get("ios_name") else ""


def policy_name(g):
    ios = f' (called "{e(g["ios_name"])}" on iPhone)' if g.get("ios_name") else ""
    return f'<a href="/{g["slug"]}/">{e(g["name"])}</a>{ios}'


def home(s):
    gs = s["games"]
    tall = next((g for g in gs if g.get("screenshots") and not g.get("shots_wide")), gs[0])
    # Everything in the hero comes from this one game, so no game's screenshot is labelled with another's features.
    chips = [t for t, _ in tall.get("features", [])][:3]
    bubbles = "".join(f'<span class="bubble b{i}">{e(c)}</span>' for i, c in enumerate(chips, 1))
    words = "".join(f"<b>{e(g['name'])}</b><small>{e(g['short'])}</small><i>✦</i>" for g in gs)
    words += "<b>Indie made</b><small>by a tiny studio</small><i>✦</i><b>Free to play</b><small>on Android</small><i>✦</i>"
    rows = "\n".join(f"""  <div class="row">
    <div>
      <img class="icon" src="/{g['slug']}/icon.png" alt="" width="512" height="512">
      <span class="num">{i:02d} · {status_text(g)}</span>
      <h3>{e(g['name'])}</h3>
      <p>{e(g['description'])}</p>{ios_note(g)}
      <div class="actions"><a class="btn" href="/{g['slug']}/">See the game</a>{store_badge(g)}</div>
    </div>
    <div class="media"><span class="blob"></span>{device(g)}</div>
  </div>""" for i, g in enumerate(gs, 1))
    first, _, last = s["headline_end"].rpartition(" ")
    body = f"""<section class="hero"><div class="wrap">
  <div>
    <span class="eyebrow">Indie mobile game studio</span>
    <h1>{e(s['headline_start'])} {e(first)} <span class="hl">{e(last)}</span></h1>
    <p class="lead">{e(s['tagline'])}</p>
    <div class="actions"><a class="btn" href="#join" data-track="hero: join">Join the testers</a><a class="btn ghost" href="#games">Explore our games</a></div>
    <p class="fine-line">Free to play · Android first · {len(gs)} games in the oven</p>
  </div>
  <div class="stage" aria-hidden="true">
    {device(tall)}{bubbles}
    <img class="sticker" src="/{tall['slug']}/icon.png" alt="" width="512" height="512">
  </div>
</div></section>
<div class="hill" aria-hidden="true"></div>
<div class="ribbon" aria-hidden="true"><div class="track">{words}{words}</div></div>
<section class="block dots" id="games"><div class="wrap">
  <div class="head center"><span class="num">Our games</span><h2>Quick, colourful games you can play <span class="hl">anywhere.</span></h2>
    <p>Made for short sessions on your phone, with something new to unlock every time.</p></div>
{rows}
</div></section>"""
    return page(f"{s['studio']} · {s['tagline'].rstrip('.')}", s["tagline"], body, s)


def game_page(s, g):
    slug = g["slug"]
    shots = "\n".join(f'    <figure><img src="/{slug}/shots/{i}.jpg" alt="{e(cap)}" loading="lazy"><figcaption>{e(cap)}</figcaption></figure>'
                      for i, cap in enumerate(g.get("screenshots", []), 1))
    feats = "\n".join(f"    <li><b>{e(t)}</b><span>{e(d)}</span></li>" for t, d in g.get("features", []))
    own_links = (f'<p class="fine-line"><a href="/{slug}/support.html">Support</a> · <a href="/{slug}/privacy.html">Privacy Policy</a></p>'
                 if g.get("own_privacy") else "")
    body = f"""<section class="ghero"><div class="wrap">
  <img class="gbanner" src="/{slug}/banner.png" alt="" width="1024" height="500">
  <div class="ghead">
      <div class="gtitle"><img class="gicon" src="/{slug}/icon.png" alt="{e(g['name'])} app icon" width="512" height="512"><div><h1>{e(g['name'])}</h1>{pill(g)}</div></div>
      <p class="lead">{e(g['description'])}</p>{ios_note(g)}
      {play_buttons(g)}{own_links}
    <div class="join-card" id="join">
      <div><h2>{"On Android? " if g.get("app_store_id") else ""}Get early access</h2><p>Be one of the first to play {e(g['name'])}{" on Android" if g.get("app_store_id") else ""}. Join the tester list and we'll send you an invite.</p></div>
      {wishlist_form(s, g)}
    </div>
  </div>
</div></section>
""" + (f"""<section class="block dots"><div class="wrap">
  <div class="head center"><span class="num">Take a look</span><h2>Screenshots</h2></div>
  <div class="shots{' wide' if g.get('shots_wide') else ''}">
{shots}
  </div>
</div></section>
""" if shots else "") + (f"""<section class="block"><div class="wrap">
  <div class="head center"><span class="num">Why you'll love it</span><h2>Features</h2></div>
  <ul class="features">
{feats}
  </ul>
""" + (f'  <p class="muted">{e(g["credit"])}</p>\n' if g.get("credit") else "") + "</div></section>" if feats else "")
    return page(f"{g['name']} · {s['studio']}", g["short"], body, s, icon=f"/{slug}/icon.png",
                path=f"/{slug}/", image=f"/{slug}/banner.png", join_id="join-more", app_store_id=g.get("app_store_id"))


def online_names(s):
    """Games with "online": true keep accounts on the studio's own game server."""
    return ", ".join(f'<a href="/{g["slug"]}/">{e(g["name"])}</a>' for g in s["games"] if g.get("online"))


def shared_policy_games(s):
    """Games covered by the studio-wide policy and terms. "own_privacy" games have their own policy."""
    return [g for g in s["games"] if not g.get("own_privacy")]


def own_policy_note(s):
    links = ", ".join(f'<a href="/{g["slug"]}/privacy.html">{e(g["name"])}</a>' for g in s["games"] if g.get("own_privacy"))
    return f'<p>Some games have their own privacy policy, which applies instead of this one: {links}.</p>' if links else ""


def extra_pages(s, g):
    """/<slug>/privacy.html and /<slug>/support.html, from the text in _src/games/<slug>/."""
    slug = g["slug"]
    for kind, label in (("privacy", "Privacy Policy"), ("support", "Support")):
        with open(os.path.join(SRC, "games", slug, kind + ".html"), encoding="utf-8") as f:
            body = f'  <article class="policy wrap">\n{f.read()}  </article>\n'
        write(f"{slug}/{kind}.html", page(f"{label} · {g['name']}", f"{label} for {g['name']}.", body, s,
                                          icon=f"/{slug}/icon.png", path=f"/{slug}/{kind}.html", image=f"/{slug}/banner.png"))


def privacy(s):
    names = ", ".join(policy_name(g) for g in shared_policy_games(s))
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

  <p>This policy applies to all mobile games published by <strong>{st}</strong> ("we", "us") on Google Play and the App Store
  (each a "Game"), currently: {names}, and to this website (section 10). It explains what information the Games
  collect, how it is used and the choices you have. {no_account}</p>
  {own_policy_note(s)}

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
    names = ", ".join(policy_name(g) for g in shared_policy_games(s))
    st, mail = e(s["studio"]), e(s["support_email"])
    online = online_names(s)
    online_terms = "" if not online else (
        f" In our online games ({online}), progress is stored on our game server, and some opponents and ranking"
        " entries are computer-controlled players.")
    body = f"""  <article class="policy wrap">
  <h1>Terms of Service</h1>
  <p class="muted">{st} &middot; Last updated: {e(s.get('terms_updated', s['policy_updated']))}</p>

  <p>These terms apply to all mobile games published by <strong>{st}</strong> ("we", "us") on Google Play and the App Store (each a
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
        if g.get("own_privacy"):
            extra_pages(s, g)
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
