import os
import json
import requests

DISCORD_WEBHOOK = os.environ.get("NEWS_WEBHOOK", "")
SEEN_FILE = "seen_news.json"

FEEDS = [
    ("Premier League", "https://site.api.espn.com/apis/site/v2/sports/soccer/eng.1/news", ":soccer:"),
    ("La Liga", "https://site.api.espn.com/apis/site/v2/sports/soccer/esp.1/news", ":soccer:"),
    ("NBA", "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/news", ":basketball:"),
    ("NFL", "https://site.api.espn.com/apis/site/v2/sports/football/nfl/news", ":football:"),
]

# Kulcsszavak, amik tényleg befolyásolják egy meccs esélyeit / oddsait
KEYWORDS = [
    "injury", "injured", "out", "ruled out", "miss", "misses", "sidelined",
    "questionable", "doubtful", "suspended", "suspension", "red card",
    "lineup", "starting", "starter", "benched", "qb", "quarterback",
    "hamstring", "knee", "ankle", "concussion", "illness", "rest", "trade"
]

def load_seen():
    if os.path.exists(SEEN_FILE):
        with open(SEEN_FILE, "r", encoding="utf-8") as f:
            return set(json.load(f))
    return set()

def save_seen(seen):
    # Csak az utolsó 200 hírt tartjuk meg, hogy ne hízzon fel a fájl
    with open(SEEN_FILE, "w", encoding="utf-8") as f:
        json.dump(list(seen)[-200:], f)

def main():
    if not DISCORD_WEBHOOK:
        print("Hiányzik a NEWS_WEBHOOK secret!")
        return

    seen = load_seen()
    sent_count = 0

    for league, url, emoji in FEEDS:
        try:
            r = requests.get(url, timeout=10)
            if r.status_code != 200:
                continue
            articles = r.json().get("articles", [])
        except Exception as e:
            print(f"Hiba ({league}): {e}")
            continue

        for art in articles[:10]:
            art_id = str(art.get("dataSourceIdentifier") or art.get("links", {}).get("web", {}).get("href") or art.get("headline", ""))
            if not art_id or art_id in seen:
                continue

            headline = art.get("headline", "")
            desc = art.get("description", "")
            text = (headline + " " + desc).lower()

            if any(kw in text for kw in KEYWORDS):
                link = art.get("links", {}).get("web", {}).get("href", "")
                msg = (
                    f"{emoji} **[{league}] MECCSET BEFOLYÁSOLÓ HÍR!** {emoji}\n"
                    f"**{headline}**\n"
                    f"{desc}\n"
                    f"{link}"
                )
                resp = requests.post(DISCORD_WEBHOOK, json={"content": msg}, timeout=10)
                if resp.status_code in (200, 204):
                    seen.add(art_id)
                    sent_count += 1
                    # Óránként max 3 hírt küldünk, hogy ne spamelje szét a csatornát
                    if sent_count >= 3:
                        save_seen(seen)
                        return

    save_seen(seen)
    print(f"Kész, elküldött hírek száma: {sent_count}")

if __name__ == "__main__":
    main()
