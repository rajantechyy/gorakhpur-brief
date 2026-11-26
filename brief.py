"""
Gorakhpur Zone Rajneeti Brief (FREE version)
--------------------------------------------
1. Google News RSS se pichle 24 ghante ki khabrein laata hai (free, bina key).
2. Google Gemini ki FREE API key se unka Hinglish brief banata hai.
   Gemini na chale ya key na ho, to seedhi headlines ki list bhej deta hai.
3. Brief Telegram channel par post karta hai aur briefs/YYYY-MM-DD.md mein save karta hai.

Environment variables:
  TELEGRAM_BOT_TOKEN  - @BotFather se (zaroori)
  TELEGRAM_CHAT_ID    - jaise @gorakhpur_rajneeti (zaroori)
  GEMINI_API_KEY      - aistudio.google.com se free key (optional, par behtar brief ke liye zaroori)
  GEMINI_MODEL        - default: gemini-2.5-flash
  DRY_RUN=1           - Telegram par na bhejkar sirf print kare
"""

import datetime as dt
import email.utils
import html
import os
import re
import sys
import time
import urllib.parse
import xml.etree.ElementTree as ET

import requests

IST = dt.timezone(dt.timedelta(hours=5, minutes=30))
TG_LIMIT = 4000
GEMINI_MODEL = os.environ.get("GEMINI_MODEL") or "gemini-2.5-flash"
UA = {"User-Agent": "Mozilla/5.0 (GorakhpurBrief/1.0)"}

# (query, language) - Google News search queries
QUERIES = [
    ("गोरखपुर राजनीति", "hi"),
    ("गोरखपुर भाजपा OR सपा OR बसपा OR कांग्रेस", "hi"),
    ("गोरखपुर सांसद OR विधायक OR मंत्री", "hi"),
    ("योगी गोरखपुर", "hi"),
    ("रवि किशन", "hi"),
    ("गोरखपुर नगर निगम", "hi"),
    ("देवरिया राजनीति OR भाजपा OR सपा OR विधायक", "hi"),
    ("कुशीनगर राजनीति OR भाजपा OR सपा OR विधायक", "hi"),
    ("महराजगंज राजनीति OR भाजपा OR सपा OR विधायक", "hi"),
    ("Gorakhpur politics", "en"),
    ("Gorakhpur BJP OR SP OR BSP OR Congress", "en"),
    ("Deoria OR Kushinagar OR Maharajganj politics", "en"),
    ("UP election 2027 Gorakhpur", "en"),
]

POLITICAL_WORDS = [
    "भाजपा", "सपा", "बसपा", "कांग्रेस", "निषाद", "सांसद", "विधायक", "मंत्री", "चुनाव",
    "योगी", "अखिलेश", "पार्टी", "नगर निगम", "महापौर", "मेयर", "प्रधान", "पंचायत", "टिकट",
    "रवि किशन", "राजनीति", "दल", "प्रत्याशी", "आयोग",
    "bjp", "samajwadi", "bsp", "congress", "nishad", "mp ", "mla", "minister", "election",
    "yogi", "akhilesh", "party", "mayor", "politic", "ravi kishan", "poll", "candidate",
]


def fetch_news(hours: int = 24) -> list[dict]:
    cutoff = dt.datetime.now(dt.timezone.utc) - dt.timedelta(hours=hours)
    seen, items, ok = set(), [], 0
    for q, lang in QUERIES:
        url = (
            "https://news.google.com/rss/search?q="
            + urllib.parse.quote(f"{q} when:1d")
            + (f"&hl=hi&gl=IN&ceid=IN:hi" if lang == "hi" else "&hl=en-IN&gl=IN&ceid=IN:en")
        )
        try:
            r = requests.get(url, headers=UA, timeout=20)
            r.raise_for_status()
            root = ET.fromstring(r.content)
        except Exception as e:  # ek query fail ho to baaki chalne do
            print(f"RSS fail [{q}]: {e}", file=sys.stderr)
            continue
        ok += 1
        for it in root.iter("item"):
            title = (it.findtext("title") or "").strip()
            link = (it.findtext("link") or "").strip()
            src = (it.findtext("source") or "").strip()
            try:
                pub = email.utils.parsedate_to_datetime(it.findtext("pubDate"))
            except Exception:
                continue
            if pub < cutoff or not title:
                continue
            # Google News title ke aakhir mein " - Source" hota hai
            clean = re.sub(rf"\s+-\s+{re.escape(src)}$", "", title) if src else title
            key = re.sub(r"\W+", "", clean.lower())[:60]
            if key in seen:
                continue
            seen.add(key)
            items.append({"title": clean, "link": link, "source": src,
                          "time": pub.astimezone(IST).strftime("%d %b %H:%M"), "_ts": pub})
        time.sleep(1)
    if ok == 0:
        raise RuntimeError("Google News ki koi bhi query nahi chali (network problem?)")
    items.sort(key=lambda x: x["_ts"], reverse=True)
    print(f"{len(items)} khabrein mili", file=sys.stderr)
    return items[:120]


PROMPT = """Aaj ki tareekh: {today} (IST). Tum ek anubhavi rajneetik patrakar ho.

Neeche Gorakhpur zone (Gorakhpur, Deoria, Kushinagar, Maharajganj - Uttar Pradesh) se judi
pichle 24 ghante ki news headlines di gayi hain (number, samay, source, title, link).

Inme se SIRF RAJNEETI wali khabrein chuno: party gatividhiyan (BJP, SP, BSP, Congress,
Nishad Party, ASP aadi), MP/MLA/mantri ke bayan aur daure, 2027 chunav tayyari, ticket aur
dal-badal, nagar nigam/panchayat rajneeti, aur rajneetik mahatva wali sarkari ghoshnaayein.
Crime, mausam aur khel chhod do jab tak seedha rajneetik angle na ho. Doosre zilon (jo in
chaar mein nahi) ki khabrein chhod do. Duplicate khabrein milao. Headline se zyada kuch
mat gadho.

OUTPUT format TELEGRAM HTML hai: sirf <b>, <i> aur <a href="LINK">text</a> use karo.
Markdown (**, #) mat use karo. Hinglish mein, chhota aur saaf likho. Link wahi use karo
jo list mein diya hai.

<b>🗳️ Gorakhpur Zone Rajneeti Brief – {today_h}</b>

<b>Top 3 khabrein</b>
1. ... (1-2 line, apne shabdon mein) <a href="LINK">source</a>

<b>District-wise</b>
<b>Gorakhpur:</b>
• ... <a href="LINK">source</a>
<b>Deoria:</b> ...
<b>Kushinagar:</b> ...
<b>Maharajganj:</b> ...
(jis zile mein khabar na ho wahan "koi khaas khabar nahi")

<b>Aaj ka trend:</b> ek line

Agar koi rajneetik khabar nahi hai to bas likho: "Aaj Gorakhpur zone mein koi badi
rajneetik khabar nahi hai." Sirf brief likho, aur kuch nahi.

HEADLINES:
{headlines}
"""


def gemini_brief(items: list[dict]) -> str:
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        raise RuntimeError("GEMINI_API_KEY nahi hai")
    now = dt.datetime.now(IST)
    headlines = "\n".join(
        f"{i+1}. [{x['time']}] ({x['source']}) {x['title']} | {x['link']}"
        for i, x in enumerate(items)
    )
    prompt = PROMPT.format(today=now.strftime("%Y-%m-%d"),
                           today_h=now.strftime("%d %b %Y"), headlines=headlines)
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent"
    body = {"contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.3}}
    for attempt in range(3):
        r = requests.post(url, json=body, headers={"x-goog-api-key": key}, timeout=120)
        if r.status_code in (429, 500, 503) and attempt < 2:
            time.sleep(30)
            continue
        r.raise_for_status()
        break
    parts = r.json()["candidates"][0]["content"]["parts"]
    text = "".join(p.get("text", "") for p in parts).strip()
    text = re.sub(r"^```\w*\n?|```$", "", text).strip()
    if not text:
        raise RuntimeError("Gemini ne khaali jawab diya")
    return text


def fallback_brief(items: list[dict]) -> str:
    """Gemini na chale to: sirf rajneetik shabdon wali headlines ki list."""
    today_h = dt.datetime.now(IST).strftime("%d %b %Y")
    pol = [x for x in items if any(w in x["title"].lower() for w in POLITICAL_WORDS)][:25]
    head = f"<b>🗳️ Gorakhpur Zone Rajneeti – {today_h}</b>\n<i>Aaj ki headlines (24 ghante)</i>\n"
    if not pol:
        return head + "\nAaj Gorakhpur zone mein koi badi rajneetik khabar nahi mili."
    lines = [f'• {html.escape(x["title"])} – <a href="{html.escape(x["link"])}">'
             f'{html.escape(x["source"] or "link")}</a>' for x in pol]
    return head + "\n" + "\n".join(lines)


def split_message(text: str, limit: int = TG_LIMIT) -> list[str]:
    parts, cur = [], ""
    for line in text.split("\n"):
        while len(line) > limit:
            if cur:
                parts.append(cur)
                cur = ""
            parts.append(line[:limit])
            line = line[limit:]
        if len(cur) + len(line) + 1 > limit:
            parts.append(cur)
            cur = line
        else:
            cur = f"{cur}\n{line}" if cur else line
    if cur:
        parts.append(cur)
    return parts


def strip_html(text: str) -> str:
    text = re.sub(r'<a href="([^"]+)">(.*?)</a>', r"\2 (\1)", text, flags=re.S)
    return html.unescape(re.sub(r"<[^>]+>", "", text))


def send_telegram(text: str) -> None:
    token = os.environ["TELEGRAM_BOT_TOKEN"]
    chat_id = os.environ["TELEGRAM_CHAT_ID"]
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    for part in split_message(text):
        payload = {"chat_id": chat_id, "text": part, "parse_mode": "HTML",
                   "disable_web_page_preview": True}
        r = requests.post(url, json=payload, timeout=30)
        if r.status_code == 400 and "parse" in r.text.lower():
            payload.pop("parse_mode")
            payload["text"] = strip_html(part)
            r = requests.post(url, json=payload, timeout=30)
        if not r.ok:
            raise RuntimeError(f"Telegram error {r.status_code}: {r.text}")
        time.sleep(1)


def save_archive(text: str) -> str:
    os.makedirs("briefs", exist_ok=True)
    path = f"briefs/{dt.datetime.now(IST):%Y-%m-%d}.md"
    with open(path, "w", encoding="utf-8") as f:
        f.write(strip_html(text) + "\n")
    return path


def main() -> int:
    items = fetch_news()
    try:
        brief = gemini_brief(items) if items else fallback_brief(items)
    except Exception as e:
        print(f"Gemini nahi chala ({e}); headlines list bhej rahe hain", file=sys.stderr)
        brief = fallback_brief(items)
    print(brief)
    print("Saved:", save_archive(brief))
    if os.environ.get("DRY_RUN") == "1":
        print("DRY_RUN: Telegram par nahi bheja")
        return 0
    send_telegram(brief)
    print("Telegram par bhej diya")
    return 0


if __name__ == "__main__":
    sys.exit(main())
