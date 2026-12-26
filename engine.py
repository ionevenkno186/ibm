import os
import json
import csv
import datetime
import requests
import streamlit as st

LOG_FILE = "tippnaplo.csv"
STATS_FILE = "stats.json"

ODDS_SPORT_MAP = {
    "Premier League": "soccer_epl",
    "La Liga": "soccer_spain_la_liga",
    "Bundesliga": "soccer_germany_bundesliga",
    "Serie A": "soccer_italy_serie_a",
    "Bajnokok Ligája": "soccer_uefa_champs_league",
    "NBA": "basketball_nba",
    "NFL": "americanfootball_nfl",
}


@st.cache_data(ttl=1800)  # 30 percig cache-eli, hogy védje az ingyenes kvótát
def fetch_real_odds(api_key: str, sport_key: str, regions: str = "eu", markets: str = "h2h"):
    """Valódi irodai oddsok lekérése a The Odds API-ról."""
    if not api_key:
        return []
    url = f"https://api.the-odds-api.com/v4/sports/{sport_key}/odds/"
    params = {
        "apiKey": api_key,
        "regions": regions,
        "markets": markets,
        "oddsFormat": "decimal",
    }
    try:
        r = requests.get(url, params=params, timeout=10)
        if r.status_code != 200:
            return []
        return r.json()
    except Exception:
        return []


def remove_vig(odds_list: list[float]) -> list[float]:
    """Levágja az irodai árrést (vig/margin) és visszaadja a fair valószínűségeket (0-100%)."""
    if not odds_list or any(o <= 1.0 for o in odds_list):
        return []
    implied = [1.0 / o for o in odds_list]
    total = sum(implied)
    return [(p / total) * 100.0 for p in implied]


def calc_ev(my_prob_pct: float, bookie_odds: float) -> float:
    """
    Expected Value (%) kiszámítása.
    Pozitív szám = VALUE tipp (saját esély * odds > 1).
    """
    p = my_prob_pct / 100.0
    return (p * bookie_odds - 1.0) * 100.0


def best_bookie_odds(event: dict, market_key: str = "h2h") -> dict:
    """Kikeresi az adott meccsre a legmagasabb elérhető oddsokat a bukmékerek közül."""
    best = {}
    for bm in event.get("bookmakers", []):
        for m in bm.get("markets", []):
            if m.get("key") != market_key:
                continue
            for out in m.get("outcomes", []):
                name = out["name"]
                price = float(out["price"])
                if name not in best or price > best[name]:
                    best[name] = price
    return best


def init_log():
    if not os.path.exists(LOG_FILE):
        with open(LOG_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([
                "date", "league", "match", "pick",
                "my_prob", "odds", "ev_pct", "status", "closing_odds"
            ])


def log_pick(league: str, match: str, pick: str, my_prob: float, odds: float, ev_pct: float):
    """Elment egy tippet a CSV naplóba és frissíti a Scriptable-nek szóló stats.json-t."""
    init_log()
    today = datetime.date.today().isoformat()
    with open(LOG_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            today, league, match, pick,
            round(my_prob, 2), round(odds, 2), round(ev_pct, 2),
            "PENDING", ""
        ])
    export_stats_json()


def load_log() -> list[dict]:
    init_log()
    with open(LOG_FILE, "r", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def update_pick_status(row_index: int, new_status: str, closing_odds: str = ""):
    """Frissíti egy tipp státuszát (W / L / PUSH / PENDING) és opcionálisan a záró oddsot."""
    rows = load_log()
    if 0 <= row_index < len(rows):
        rows[row_index]["status"] = new_status
        if closing_odds:
            rows[row_index]["closing_odds"] = closing_odds
        with open(LOG_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)
        export_stats_json()


def export_stats_json():
    """Generálja a stats.json fájlt, amit a telefonos Scriptable widget beolvas."""
    rows = load_log()
    wins = sum(1 for r in rows if r["status"] == "W")
    losses = sum(1 for r in rows if r["status"] == "L")
    pending = sum(1 for r in rows if r["status"] == "PENDING")

    # Egyszerű 1 unit/tipp ROI számítás
    profit = 0.0
    settled = wins + losses
    for r in rows:
        if r["status"] == "W":
            profit += float(r["odds"]) - 1.0
        elif r["status"] == "L":
            profit -= 1.0
    roi = (profit / settled * 100.0) if settled > 0 else 0.0
    winrate = (wins / settled * 100.0) if settled > 0 else 0.0

    today = datetime.date.today().isoformat()
    todays_picks = [
        {"match": r["match"], "pick": r["pick"], "odds": float(r["odds"]), "status": r["status"]}
        for r in rows if r["date"] == today
    ][-5:]

    payload = {
        "updated_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
        "wins": wins,
        "losses": losses,
        "pending": pending,
        "winrate": round(winrate, 1),
        "roi": round(roi, 1),
        "profit_units": round(profit, 2),
        "todays_picks": todays_picks,
    }
    with open(STATS_FILE, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    return payload
