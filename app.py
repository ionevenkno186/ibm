import streamlit as st
import streamlit.components.v1 as components
import numpy as np
import requests
import itertools
import datetime
import os
import re
import pandas as pd

APP_NAME = " $$ I☆B☆M $$  " 
BRAND_HEADER = "------ $ $ $InternetBettingMoney$ $ $ ------"
BRAND_FOOTER = "-----------------------------------------------."

DEFAULT_NFL_WEBHOOK = "https://discord.com/api/webhooks/1586180481077219462/9oqHxmcJaDLgULEjgspJI_A6OPXztxC0ynfU7K58M-ROgNyt-JjuufsLIrhO-GeI8qms"
DEFAULT_VIP_WEBHOOK = "https://discord.com/api/webhooks/1586157783743733912/lrNl6D5QfQb4RLSu7m9mmGt4ASayWhdOyBZcQWRw2LMayKg4BfL_R9f0xS-59rOnGYpT"
DEFAULT_FREE_WEBHOOK = "https://discord.com/api/webhooks/1586171632320512113/nAnFxuF-hM3BVdDEewoic5_4bn1fgo8fPOPe75FVkG8ZY1Qn4CXezKcwtLsQP3T6zj75"
DEFAULT_PARLAY_WEBHOOK = "https://discord.com/api/webhooks/1586179096008855733/tjDUSlxGB4bNu_Spf0r1pP6SsBOjtSYdniS2vxE4bjiCWJ5GQXHSfdffID9R2FsM2wvP"
st.set_page_config(page_title=APP_NAME.strip(), layout="wide")

# Hullámzó böngészőfül (tab) cím
components.html(
    """
    <script>
    const baseText = " $$ I☆B☆M $$  ";
    let step = 0;
    setInterval(() => {
        let wavy = "";
        for (let i = 0; i < baseText.length; i++) {
            const char = baseText[i];
            if (char === " ") {
                wavy += " ";
            } else {
                const wave = Math.sin((i + step) * 0.6);
                wavy += (wave > 0.6) ? char.toUpperCase() : char.toLowerCase();
            }
        }
        window.parent.document.title = " " + wavy;
        step++;
    }, 180);
    </script>
    """,
    height=0,
    width=0,
)

# ================= HACKER / RGB / LILA TÉMA =================
st.markdown(
    """
    <style>
    @keyframes rgbMove {
        0% { background-position: 0% 50%; }
        100% { background-position: 200% 50%; }
    }
    .rgb-bar {
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 4px;
        background: linear-gradient(90deg, #9d4edd, #00f5d4, #3a86ff, #ff006e, #9d4edd);
        background-size: 200% 100%;
        animation: rgbMove 3s linear infinite;
        z-index: 999999;
        box-shadow: 0 0 12px rgba(157, 78, 221, 0.9);
    }
    .stApp {
        background-color: #0b0914;
        color: #e9d8fd;
    }
    [data-testid="stSidebar"] {
        background-color: #120d21;
        border-right: 1px solid rgba(157, 78, 221, 0.35);
    }
    .stButton > button[kind="primary"] {
        background: linear-gradient(90deg, #7b2cbf, #9d4edd);
        border: 1px solid #c77dff;
        color: #ffffff;
        box-shadow: 0 0 14px rgba(157, 78, 221, 0.45);
        font-weight: 700;
        transition: all 0.2s ease;
    }
    .stButton > button[kind="primary"]:hover {
        background: linear-gradient(90deg, #9d4edd, #c77dff);
        box-shadow: 0 0 22px rgba(199, 125, 255, 0.8);
        transform: translateY(-1px);
    }
    .stButton > button:not([kind="primary"]) {
        background-color: #1a1230;
        border: 1px solid #7b2cbf;
        color: #e0aaff;
        transition: all 0.2s ease;
    }
    .stButton > button:not([kind="primary"]):hover {
        border-color: #c77dff;
        color: #ffffff;
        box-shadow: 0 0 12px rgba(157, 78, 221, 0.5);
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: #c77dff !important;
        border-bottom-color: #9d4edd !important;
    }
    @keyframes wave {
        0%, 100% { transform: translateY(0); }
        50% { transform: translateY(-8px); }
    }
    .wavy-title span {
        display: inline-block;
        font-size: 2.4rem;
        font-weight: 800;
        font-family: "Courier New", monospace;
        color: #e0aaff;
        text-shadow: 0 0 10px #9d4edd, 0 0 20px rgba(157, 78, 221, 0.6);
        animation: wave 1.4s ease-in-out infinite;
    }
    div[data-baseweb="slider"] div[role="slider"] {
        background-color: #9d4edd !important;
        border-color: #e0aaff !important;
        box-shadow: 0 0 8px #9d4edd;
    }
    </style>
    <div class="rgb-bar"></div>
    <div class="wavy-title">
        """ + "".join(
            f'<span style="animation-delay:{i*0.06:.2f}s">{("&nbsp;" if c == " " else c)}</span>'
            for i, c in enumerate(APP_NAME)
        ) + """
    </div>
    """,
    unsafe_allow_html=True,
)

# ================= LOGIN PANEL =================
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

def get_secret(key, fallback=""):
    try:
        return st.secrets.get(key, fallback)
    except Exception:
        return fallback

APP_PASSWORD = get_secret("APP_PASSWORD", "Lofasz123")

if not st.session_state.authenticated:
    st.markdown("### login fn :D $$x3")
    st.caption("$$$$$$$$$$$$$$$$$$$$$$$")
    col_l1, _ = st.columns([1, 2])
    with col_l1:
        pwd_input = st.text_input("Jelszó", type="password", placeholder="password...")
        if st.button("login", type="primary", use_container_width=True):
            if pwd_input == APP_PASSWORD:
                st.session_state.authenticated = True
                st.rerun()
            else:
                st.error("wrong pw dummys :|!")
    st.stop()

st.caption(f"{APP_NAME.strip()} $ $ $ibm$ $ $")

# Session state inicializálása
for key in [
    "foci_result", "nba_result", "nfl_result",
    "parlay_result", "player_special_result", "vip_scanner_result"
]:
    if key not in st.session_state:
        st.session_state[key] = None

# Oldalsáv - Külön VIP, Free, Parlay & NFL Discord Webhook
with st.sidebar:
    st.header("settings")
    vip_webhook = st.text_input(
        "VIP-BETS Webhook URL",
        value=get_secret("VIP_WEBHOOK", DEFAULT_VIP_WEBHOOK),
        type="password",
        help="discord webhook url for #vip-bets channel"
    )
    free_webhook = st.text_input(
        "FREE-BETS Webhook URL",
        value=get_secret("FREE_WEBHOOK", DEFAULT_FREE_WEBHOOK),
        type="password",
        help="discord webhook url for #free-bets channel"
    )
    parlay_webhook = st.text_input(
        "PARLAY Webhook URL",
        value=get_secret("PARLAY_WEBHOOK", DEFAULT_PARLAY_WEBHOOK),
        type="password",
        help="discord webhook url for #parlay channel"
    )
    nfl_webhook = st.text_input(
        "NFL Webhook URL",
        value=get_secret("NFL_WEBHOOK", DEFAULT_NFL_WEBHOOK),
        type="password",
        help="discord webhook url for #nfl channel"
    )
    sim_count = st.select_slider(
        "simulation count",
        options=[100_000, 500_000, 1_000_000],
        value=1_000_000,
        help="how many times the bot sims the game. 1M = most accurate, 100k = faster if ur pc/phone lagging"
    )
    if st.button("logout", use_container_width=True):
        st.session_state.authenticated = False
        st.rerun()


# ================= AUTO RESEARCH (ESPN API) =================
@st.cache_data(ttl=600)
def fetch_espn_scoreboard(sport_path):
    url = f"https://site.api.espn.com/apis/site/v2/sports/{sport_path}/scoreboard"
    try:
        r = requests.get(url, timeout=8)
        if r.status_code != 200:
            return []
        data = r.json()
        matches = []
        for ev in data.get("events", []):
            comp = ev.get("competitions", [{}])[0]
            competitors = comp.get("competitors", [])
            if len(competitors) < 2:
                continue
            home = next((c for c in competitors if c.get("homeAway") == "home"), competitors[0])
            away = next((c for c in competitors if c.get("homeAway") == "away"), competitors[1])

            def parse_record(team_obj):
                recs = team_obj.get("records", [])
                if recs:
                    summary = recs[0].get("summary", "0-0")
                    parts = summary.split("-")
                    try:
                        return int(parts[0]), int(parts[-1])
                    except Exception:
                        pass
                return 0, 0

            hw, hl = parse_record(home)
            aw, al = parse_record(away)

            matches.append({
                "label": f"{home['team'].get('displayName', 'Hazai')} vs {away['team'].get('displayName', 'Vendég')}",
                "home": home["team"].get("displayName", "Hazai"),
                "away": away["team"].get("displayName", "Vendég"),
                "home_score": int(home.get("score", 0) or 0),
                "away_score": int(away.get("score", 0) or 0),
                "home_rec": (hw, hl),
                "away_rec": (aw, al),
                "status": ev.get("status", {}).get("type", {}).get("shortDetail", ""),
                "state": ev.get("status", {}).get("type", {}).get("state", ""),
                "sport": "nba" if "nba" in sport_path else ("nfl" if "nfl" in sport_path else "soccer"),
            })
        return matches
    except Exception:
        return []


def parse_eredmenyek(text):
    stats = {
        "home_xg": 1.0, "away_xg": 1.0,
        "home_corners": 0, "away_corners": 0,
        "home_yellow": 0, "away_yellow": 0,
        "home_fouls": 0, "away_fouls": 0,
        "home_shots_box": 0, "away_shots_box": 0,
        "home_poss": 50, "away_poss": 50
    }
    lines = [l.strip() for l in text.splitlines() if l.strip()]

    def get_pair(keyword, is_float=False):
        for i, line in enumerate(lines):
            if keyword.lower() in line.lower() and i > 0 and i < len(lines) - 1:
                try:
                    prev_val = lines[i - 1].replace("%", "")
                    next_val = lines[i + 1].replace("%", "")
                    return (float(prev_val), float(next_val)) if is_float else (int(float(prev_val)), int(float(next_val)))
                except ValueError:
                    continue
        return None

    if res := get_pair("expected goals (xG)", is_float=True):
        stats["home_xg"], stats["away_xg"] = res
    if res := get_pair("corners"):
        stats["home_corners"], stats["away_corners"] = res
    if res := get_pair("yellows"):
        stats["home_yellow"], stats["away_yellow"] = res
    if res := get_pair("fouls"):
        stats["home_fouls"], stats["away_fouls"] = res
    if res := get_pair("shots inside 16"):
        stats["home_shots_box"], stats["away_shots_box"] = res
    if res := get_pair("possession"):
        stats["home_poss"], stats["away_poss"] = res

    return stats


def confidence_tag(prob):
    if prob >= 72:
        return "lock:"
    elif prob >= 60:
        return " sOLID (stabil $$)"
    elif prob >= 50:
        return "⚡ DECENT (jo value)"
    else:
        return "degen"


def pick_free_tip(tips):
    """Kiválaszt egy tippet, aminek a becsült oddsa legközelebb van az 1.30–1.50 sávhoz."""
    best = None
    best_dist = 999.0
    for name, prob in tips:
        if prob <= 0:
            continue
        est_odds = 100.0 / prob
        dist = abs(est_odds - 1.40)
        if 1.25 <= est_odds <= 1.60:
            dist -= 1.0
        if dist < best_dist:
            best_dist = dist
            best = (name, prob, est_odds)
    return best


def format_free_msg(sport_emoji, match_name, mode_txt, tip_name, prob, odds):
    mode_str = f" ({mode_txt})" if mode_txt else ""
    return (
        f"{BRAND_HEADER}\n"
        f"{sport_emoji} {match_name}{mode_str} {sport_emoji}\n"
        f":dart: Tipp: {tip_name} :dart:\n"
        f" $$$ Becsült esély: {prob:.1f}% | $$$ Becsült odds: {odds:.2f}\n"
        f" {confidence_tag(prob)}\n"
        f"{BRAND_FOOTER}"
    )


@st.cache_data(ttl=600)
def global_parlays(exclude, low=2.0, high=2.2, count=3):
    """Max 3 db 2-3 lábas parlay a még el nem kezdődött meccsekből, meccs nem ismétlődik."""
    rng = np.random.default_rng(0)  # fix mag: küldés előtt ne változzon a szelvény
    pool = []
    for path in ["soccer/eng.1", "soccer/esp.1", "soccer/ger.1", "soccer/ita.1",
                 "soccer/uefa.champions", "basketball/nba", "football/nfl"]:
        for m in fetch_espn_scoreboard(path):
            if m["state"] != "pre" or m["label"] == exclude:
                continue
            (hw, hl), (aw, al) = m["home_rec"], m["away_rec"]
            d = (hw + 2) / (hw + hl + 4) - (aw + 2) / (aw + al + 4)
            if m["sport"] == "soccer":
                sh = rng.poisson(max(1.4 + d * 1.4, 0.45), 60_000)
                sa = rng.poisson(max(1.05 - d * 1.4, 0.35), 60_000)
                cands = [("home or tie (1X)", sh >= sa), ("away or tie (X2)", sh <= sa),
                         ("home win (1)", sh > sa), ("goals over 1.5", sh + sa > 1.5),
                         ("goals under 3.5", sh + sa < 3.5)]
                emoji = ":soccer:"
            else:
                nfl = m["sport"] == "nfl"
                diff = rng.normal(d * (20.0 if nfl else 28.0) + 2.5, 13.5 if nfl else 11.5, 60_000)
                cands = [(f"{m['home']} win", diff > 0), (f"{m['away']} win", diff < 0)]
                emoji = ":football:" if nfl else ":basketball:"
            for tip, hits in cands:
                p = float(np.mean(hits))
                if 0.55 <= p <= 0.85:
                    pool.append((p, m["label"], tip, emoji))
    pool = sorted(pool, reverse=True)[:60]
    combos = []
    for n in (2, 3):
        for c in itertools.combinations(pool, n):
            prob = float(np.prod([x[0] for x in c]))
            if len({x[1] for x in c}) == n and low <= 1 / prob <= high:
                combos.append((prob, c))
    chosen, used = [], set()
    for prob, c in sorted(combos, reverse=True):
        matches = {x[1] for x in c}
        if not matches & used:
            chosen.append((prob, c))
            used |= matches
        if len(chosen) == count:
            break
    return chosen


def format_top_msg(sport_emoji, match_name, mode_txt, tips, sim_n):
    mode_str = f" ({mode_txt})" if mode_txt else ""
    name, prob = tips[0]
    lines = [
        BRAND_HEADER,
        f"{sport_emoji} TOP VIP | {match_name}{mode_str} | {sim_n:,} szim. {sport_emoji}",
        f"{name} | {prob:.1f}% | ~~~ {100.0 / max(prob, 1.0):.2f} odds ~~~ | {confidence_tag(prob)}",
    ]
    for n, (p, legs) in enumerate(global_parlays(match_name), 1):
        lines.append(f"\n:fire: PARLAY {n} | össz odds {1 / p:.2f} | esély {p * 100:.1f}%")
        lines += [f"{e} {m} -> {tip} (~{1 / q:.2f})" for q, m, tip, e in legs]
    lines.append(BRAND_FOOTER)
    return "\n".join(lines)


def format_vip_msg(sport_emoji, match_name, mode_txt, tips, sim_n, style="Top 5 Safe"):
    if style == "TOP (1 tipp + parlay)":
        return format_top_msg(sport_emoji, match_name, mode_txt, tips, sim_n)
    mode_str = f" ({mode_txt})" if mode_txt else ""
    if style == "Value / High Odds":
        chosen = [t for t in tips if (100.0 / max(t[1], 1.0)) >= 1.55]
        if len(chosen) < 3:
            chosen = sorted(tips, key=lambda x: x[1])[:5]
        title_tag = "VALUE VIP"
    elif style == "Mixed (All-in-One)":
        chosen = tips[:3] + tips[-2:] if len(tips) >= 5 else tips
        title_tag = "MIXED VIP"
    elif style == "Full List (All Tips)":
        chosen = tips
        title_tag = "FULL VIP MENU"
    else:
        chosen = tips[:5]
        title_tag = "TOP SAFE VIP"

    lines = [
        BRAND_HEADER,
        f"{sport_emoji} {title_tag} | {match_name}{mode_str} | {sim_n:,} szim. {sport_emoji}",
    ]
    for name, prob in chosen:
        odds = 100.0 / max(prob, 1.0)
        lines.append(f"{name} | {prob:.1f}% | ~~~ {odds:.2f} odds ~~~ | {confidence_tag(prob)}")
    lines.append(BRAND_FOOTER)
    return "\n".join(lines)


# ================= AUTOMATIKUS TIPPNAPLÓ =================
LOG_FILE = "tippnaplo.csv"
LOG_COLS = ["datum", "csatorna", "meccs", "tipp", "odds", "eredmeny"]


def read_log():
    if not os.path.exists(LOG_FILE):
        return pd.DataFrame(columns=LOG_COLS)
    return pd.read_csv(LOG_FILE, dtype={"eredmeny": str, "datum": str}).fillna({"eredmeny": ""})


def parse_post(msg):
    """(meccs, tipp, odds) hármasok a Discord üzenetből."""
    lines = msg.splitlines()
    if ":fire: PARLAY 1 |" in msg:
        head, *blocks = msg.split(":fire: PARLAY ")
        out = parse_post(head)
        for block in blocks:
            legs = re.findall(r"^:\w+: (.+?) -> (.+) \(~([\d.]+)\)$", block, re.M)
            total = float(re.search(r"odds ([\d.]+)", block)[1])
            out.append((" && ".join(x[0] for x in legs), " && ".join(x[1] for x in legs), total))
        return out
    legs = []
    for line in lines:
        m = re.match(r":\w+: (.+?) :\w+: \| :dart: (.+) \(~([\d.]+)\) :dart:", line)
        if m:
            legs.append(m.groups())
    if legs:  # parlay: egy szelvény = egy sor
        total = float(np.prod([float(o) for _, _, o in legs]))
        return [(" && ".join(x[0] for x in legs), " && ".join(x[1] for x in legs), round(total, 2))]
    picks = []
    for line in lines:
        m = re.match(r":\w+: \[.+?\] (.+?) -> :dart: (.+?) \| [\d.]+% \(~([\d.]+)\)", line)
        if m:
            picks.append((m[1], m[2], float(m[3])))
    if picks or len(lines) < 3:
        return picks
    head = lines[1]
    odds = re.search(r"odds: (?:~~~ )?([\d.]+)", msg)
    if "PLAYER SPECIAL" in head and odds:
        match = head.split("| ", 1)[1].rsplit(" :fire:", 1)[0]
        return [(match, lines[2].split(" ", 1)[1], float(odds[1]))]
    vip = re.match(r":\w+: .+? \| (.+?) \| [\d,]+ szim", head)
    if vip:
        match = re.sub(r" \(\d+\. perc\)$", "", vip[1])
        rows = [re.match(r"(.+?) \| [\d.]+% \| ~~~ ([\d.]+) odds", x) for x in lines[2:]]
        return [(match, r[1], float(r[2])) for r in rows if r]
    free = re.match(r":\w+: (.+) :\w+:$", head)
    tip = re.search(r"Tipp: (.+?) :dart:", msg)
    if free and tip and odds:
        return [(re.sub(r" \(\d+\. perc\)$", "", free[1]), tip[1], float(odds[1]))]
    return []


def record_post(msg, channel):
    log = read_log()
    today = datetime.date.today().isoformat()
    seen = set(zip(log["datum"], log["meccs"], log["tipp"]))
    rows = [dict(zip(LOG_COLS, [today, channel, m, t, o, ""]))
            for m, t, o in parse_post(msg) if (today, m, t) not in seen]
    if rows:
        new = pd.DataFrame(rows)
        (new if log.empty else pd.concat([log, new], ignore_index=True)).to_csv(LOG_FILE, index=False)


def grade_tip(tip, home, away, hs, as_):
    """W / L / V (visszajár), vagy "" ha végeredményből nem dönthető el."""
    t = tip.lower()
    wl = lambda ok: "W" if ok else "L"
    if "(1x)" in t:
        return wl(hs >= as_)
    if "(x2)" in t:
        return wl(as_ >= hs)
    if t in ("home w (1)", "home win (1)"):
        return wl(hs > as_)
    if t == "away w (2)":
        return wl(as_ > hs)
    if t == "tie (x)":
        return wl(hs == as_)
    m = re.match(r"(?:goals|total pts) (?:(over|under) )?([\d.]+)(?: (overr?|under))?$", t)
    if m:
        total, line = hs + as_, float(m[2])
        if total == line:
            return "V"
        return wl((total > line) == (m[1] or m[3]).startswith("over"))
    for team, margin in ((home, hs - as_), (away, as_ - hs)):
        h = re.match(re.escape(team.lower()) + r" \(([+-][\d.]+)\) handicap$", t)
        if h:
            d = margin + float(h[1])
            return "V" if d == 0 else wl(d > 0)
        if t == f"{team.lower()} win":
            return "V" if margin == 0 else wl(margin > 0)
    return ""


@st.cache_data(ttl=600)
def fetch_games(day):
    """Meccsek a tipp napjától 10 napig, időrendben."""
    start = datetime.date.fromisoformat(day)
    span = f"{start:%Y%m%d}-{start + datetime.timedelta(days=10):%Y%m%d}"
    games = []
    for path in ["soccer/eng.1", "soccer/esp.1", "soccer/ger.1", "soccer/ita.1",
                 "soccer/uefa.champions", "basketball/nba", "football/nfl"]:
        try:
            data = requests.get(f"https://site.api.espn.com/apis/site/v2/sports/{path}/scoreboard",
                                params={"dates": span, "limit": 500}, timeout=8).json()
            for ev in data.get("events", []):
                c = {x["homeAway"]: x for x in ev["competitions"][0]["competitors"]}
                h, a = c["home"]["team"]["displayName"], c["away"]["team"]["displayName"]
                games.append((ev["date"], f"{h} vs {a}", h, a, int(c["home"].get("score") or 0),
                              int(c["away"].get("score") or 0), ev["status"]["type"]["completed"]))
        except Exception:
            continue
    return sorted(games)


def grade_log():
    log = read_log()
    done = 0
    for i, row in log[log["eredmeny"] == ""].iterrows():
        results = []
        for match, tip in zip(row["meccs"].split(" && "), row["tipp"].split(" && ")):
            g = next((g for g in fetch_games(row["datum"]) if g[1] == match), None)
            results.append(grade_tip(tip, *g[2:6]) if g and g[6] else "")
        if "L" in results:
            res = "L"
        elif all(r == "W" for r in results):
            res = "W"
        elif results == ["V"]:
            res = "V"
        else:
            continue
        log.loc[i, "eredmeny"] = res
        done += 1
    if done:
        log.to_csv(LOG_FILE, index=False)
    return done


def send_discord(webhook_url, message, label=""):
    if not webhook_url:
        st.warning(f"Előbb add meg a(z) {label} Webhook URL-t a bal oldali menüben!")
        return
    try:
        r = requests.post(webhook_url, json={"content": message}, timeout=10)
        if r.status_code in [200, 204]:
            st.success(f"sucessfully sent to the {label} channel(s)!")
            record_post(message, label)
        else:
            st.error(f"error sending: {r.status_code} – {r.text}")
    except Exception as e:
        st.error(f"network error while sending discord rqeuest: {e}")


tab_foci, tab_nba, tab_nfl, tab_parlay, tab_vip_scan, tab_log = st.tabs([
    "⚽ ball' ⚽",
    "🏀 nigga ball:D 🏀",
    "🏈 nfl ball :D 🏈",
    "🎲 parlay finder ? i guess :c dont do ts bruuuh 🤦‍♂️🤦‍♂️",
    "👑 VIP TOP PICKS (multi-match)",
    "📒 napló"
])

# ================= FUTBALL FÜL =================
with tab_foci:
    col1, col2 = st.columns([1, 1])

    with col1:
        st.subheader("1. auto research or live mode")
        league_map = {
            "Premier League": "soccer/eng.1",
            "La Liga": "soccer/esp.1",
            "Bundesliga": "soccer/ger.1",
            "Serie A": "soccer/ita.1",
            "Bajnokok Ligája": "soccer/uefa.champions",
        }
        selected_league = st.selectbox(
            "championship",
            list(league_map.keys()),
            help="pick a league to pull live & upcoming matches from espn"
        )
        soccer_matches = fetch_espn_scoreboard(league_map[selected_league])

        auto_match = None
        if soccer_matches:
            options = [m["label"] + f" ({m['status']})" for m in soccer_matches]
            chosen_idx = st.selectbox(
                "choose a match from the list:",
                range(len(options)),
                format_func=lambda i: options[i],
                help="auto loads team names, live score and win-loss record"
            )
            auto_match = soccer_matches[chosen_idx]
            st.info(
                f"**{auto_match['home']}** w-l: `{auto_match['home_rec'][0]}-{auto_match['home_rec'][1]}` | "
                f"**{auto_match['away']}** w-l: `{auto_match['away_rec'][0]}-{auto_match['away_rec'][1]}`"
            )
        else:
            st.caption("no active match in this league today, use it manually.")

        match_name = st.text_input("match name", value=auto_match["label"] if auto_match else "home vs away")
        live_mode = st.toggle(
            "live mode (Eredmenyek.com copy paste)",
            help="turn on if the game is live rn and u wanna paste stats from eredmenyek.com"
        )

        minute = 0
        raw_paste = ""
        parsed = None
        home_goals_now = auto_match["home_score"] if auto_match else 0
        away_goals_now = auto_match["away_score"] if auto_match else 0

        if live_mode:
            minute = st.slider("minute", 1, 89, 45, help="current game minute so the bot knows how much time is left")
            raw_paste = st.text_area(
                "paste eredmenyek.com stats:",
                height=160,
                placeholder="Ctrl+C -> Ctrl+V from Eredmenyek.com... (tutorial in discord!!)",
                help="copy the whole stats tab from eredmenyek.com and paste it here"
            )
            parsed = parse_eredmenyek(raw_paste) if raw_paste else None
            c_g1, c_g2 = st.columns(2)
            home_goals_now = c_g1.number_input("home goals now:", 0, 15, home_goals_now)
            away_goals_now = c_g2.number_input("away goals now", 0, 15, away_goals_now)
            if parsed:
                st.success("Eredmenyek.com data read!")
                st.json(parsed)

        with st.expander("Fine-tuning / Referee Multiplier"):
            ref_mult = st.slider(
                "Referee strictness (1.0 = average, 1.3 = very strict)",
                0.7, 1.5, 1.0, 0.05,
                help="1.0 = chill ref, 1.3+ = dude hands out yellows like candy"
            )

    with col2:
        st.subheader("2. simulator & preview")
        if st.button("🚀 1 000 000 simulation (footballlll)", type="primary", use_container_width=True):
            rng = np.random.default_rng()

            if not live_mode or minute == 0:
                if auto_match:
                    hw, hl = auto_match["home_rec"]
                    aw, al = auto_match["away_rec"]
                    h_rate = (hw + 2) / (hw + hl + 4)
                    a_rate = (aw + 2) / (aw + al + 4)
                    lam_h_g = max(1.15 + (h_rate - a_rate) * 1.4 + 0.25, 0.45)
                    lam_a_g = max(1.05 + (a_rate - h_rate) * 1.4, 0.35)
                else:
                    lam_h_g, lam_a_g = 1.45, 1.15
                lam_c = 9.5
                lam_y = 4.2 * ref_mult
                hg_start, ag_start = 0, 0
            else:
                played_ratio = max(minute / 90.0, 0.05)
                rem_ratio = (90.0 - minute) / 90.0
                if parsed:
                    lam_h_g = max((parsed["home_xg"] / played_ratio) * rem_ratio, 0.05)
                    lam_a_g = max((parsed["away_xg"] / played_ratio) * rem_ratio, 0.05)
                    lam_c = max(((parsed["home_corners"] + parsed["away_corners"]) / played_ratio) * rem_ratio, 0.5)
                    late_boost = 1.25 if minute >= 60 else 1.0
                    current_y = parsed["home_yellow"] + parsed["away_yellow"]
                    lam_y = max((current_y / played_ratio) * rem_ratio * ref_mult * late_boost, 0.5)
                else:
                    lam_h_g, lam_a_g = 1.3 * rem_ratio, 1.1 * rem_ratio
                    lam_c, lam_y = 9.5 * rem_ratio, 4.2 * rem_ratio * ref_mult
                hg_start, ag_start = home_goals_now, away_goals_now

            sim_hg = hg_start + rng.poisson(lam_h_g, sim_count)
            sim_ag = ag_start + rng.poisson(lam_a_g, sim_count)
            sim_tot_g = sim_hg + sim_ag

            now_c = (parsed["home_corners"] + parsed["away_corners"]) if parsed else 0
            sim_tot_c = now_c + rng.poisson(lam_c, sim_count)

            now_y = (parsed["home_yellow"] + parsed["away_yellow"]) if parsed else 0
            sim_tot_y = now_y + rng.poisson(lam_y, sim_count)

            tips = [
                ("home W (1)", float(np.mean(sim_hg > sim_ag) * 100)),
                ("tie (X)", float(np.mean(sim_hg == sim_ag) * 100)),
                ("away W (2)", float(np.mean(sim_hg < sim_ag) * 100)),
                ("home or X (1X)", float(np.mean(sim_hg >= sim_ag) * 100)),
                ("away or X (X2)", float(np.mean(sim_hg <= sim_ag) * 100)),
                (f"goals {np.floor(np.mean(sim_tot_g)) + 0.5:.1f} OVERR",
                 float(np.mean(sim_tot_g > np.floor(np.mean(sim_tot_g)) + 0.5) * 100)),
                (f"goals {np.floor(np.mean(sim_tot_g)) + 1.5:.1f} UNDER",
                 float(np.mean(sim_tot_g < np.floor(np.mean(sim_tot_g)) + 1.5) * 100)),
                (f"corners {np.floor(np.mean(sim_tot_c)) - 0.5:.1f} OVER",
                 float(np.mean(sim_tot_c > np.floor(np.mean(sim_tot_c)) - 0.5) * 100)),
                (f"yellow cards {np.floor(np.mean(sim_tot_y)) - 0.5:.1f} OVER",
                 float(np.mean(sim_tot_y > np.floor(np.mean(sim_tot_y)) - 0.5) * 100)),
            ]
            tips.sort(key=lambda x: x[1], reverse=True)

            mode_txt = f"{minute}. perc" if live_mode else ""
            st.session_state.foci_result = {
                "match_name": match_name,
                "mode_txt": mode_txt,
                "avg_hg": float(np.mean(sim_hg)),
                "avg_ag": float(np.mean(sim_ag)),
                "avg_c": float(np.mean(sim_tot_c)),
                "avg_y": float(np.mean(sim_tot_y)),
                "tips": tips,
                "sim_count": sim_count,
            }
            ft = pick_free_tip(tips)
            if ft:
                f_name, f_prob, f_odds = ft
                st.session_state["foci_free_prev"] = format_free_msg(":soccer:", match_name, mode_txt, f_name, f_prob, f_odds)

        foci_free_preview = ""
        foci_vip_preview = ""
        if st.session_state.foci_result:
            res = st.session_state.foci_result
            st.metric("expected score", f"{res['avg_hg']:.2f} - {res['avg_ag']:.2f}")
            m1, m2 = st.columns(2)
            m1.metric("expected corners", f"{res['avg_c']:.1f}")
            m2.metric("expected yellows", f"{res['avg_y']:.1f}")

            st.write("#### freebet post preview:")
            foci_free_preview = st.text_area("free post preview", height=130, key="foci_free_prev")

            vip_style_foci = st.selectbox(
                "vip post style (foci):",
                ["TOP (1 tipp + parlay)", "Top 5 Safe", "Mixed (All-in-One)", "Value / High Odds", "Full List (All Tips)"],
                key="vip_style_foci"
            )
            vip_msg_foci = format_vip_msg(":soccer:", res["match_name"], res["mode_txt"], res["tips"], res["sim_count"], style=vip_style_foci)
            st.session_state["foci_vip_prev"] = vip_msg_foci

            st.write("#### vipbet post preview:")
            foci_vip_preview = st.text_area("vip post preview", height=200, key="foci_vip_prev")

        b1, b2 = st.columns(2)
        if b1.button(" SEND #free-bets", key="foci_free_btn", use_container_width=True):
            if not foci_free_preview:
                st.warning("you have to run a simulation first!!")
            else:
                send_discord(free_webhook, foci_free_preview, label="free-bets")

        if b2.button(" SEND #vip-bets", key="foci_vip_btn", use_container_width=True):
            if not foci_vip_preview:
                st.warning("you have to run a simulation first!!!")
            else:
                send_discord(vip_webhook, foci_vip_preview, label="vip-bets")

    st.markdown("---")
    st.subheader("🔥 player special (anytime goal / SOT)")

    ps_c1, ps_c2, ps_c3 = st.columns([2, 1, 1])
    ps_player = ps_c1.text_input(
        "player name",
        value="Lamine Yamal",
        placeholder="e.g. Yamal, Mbappe, Haaland...",
        help="type the player u wanna sim"
    )
    ps_side = ps_c2.selectbox(
        "team",
        ["home", "away"],
        help="is the player on the home or away side?"
    )
    ps_market = ps_c3.selectbox(
        "market",
        ["anytime goal", "1+ shot on target", "2+ shots on target", "goal or assist"],
        help="pick what u wanna bet on"
    )

    ps_s1, ps_s2 = st.columns([2, 2])
    ps_share = ps_s1.slider(
        "player share of team goals (%)",
        10, 50, 28, 2,
        help="how much of the team's attack goes through him (15% = mid, 25-30% = winger/yamal, 40%+ = main striker/haaland)"
    )
    ps_news = ps_s2.slider(
        "news / form / weak def boost",
        0.7, 1.6, 1.0, 0.05,
        help="1.0 = normal. bump to 1.2-1.4 if he's on fire, just rested, or playing a trash defense"
    )

    if st.button("⚡ generate player special", key="ps_gen_btn", use_container_width=True):
        if st.session_state.foci_result:
            base_team_xg = st.session_state.foci_result["avg_hg"] if ps_side == "home" else st.session_state.foci_result["avg_ag"]
            ps_match = st.session_state.foci_result["match_name"]
        else:
            base_team_xg = 1.65 if ps_side == "home" else 1.25
            ps_match = match_name

        lam_player_g = max(base_team_xg * (ps_share / 100.0) * ps_news, 0.08)

        rng = np.random.default_rng()
        if ps_market == "anytime goal":
            sim_p = rng.poisson(lam_player_g, 200_000)
            prob = float(np.mean(sim_p >= 1) * 100)
        elif ps_market == "goal or assist":
            sim_p = rng.poisson(lam_player_g * 1.45, 200_000)
            prob = float(np.mean(sim_p >= 1) * 100)
        elif ps_market == "1+ shot on target":
            sim_p = rng.poisson(lam_player_g * 2.6, 200_000)
            prob = float(np.mean(sim_p >= 1) * 100)
        else:
            sim_p = rng.poisson(lam_player_g * 2.6, 200_000)
            prob = float(np.mean(sim_p >= 2) * 100)

        prob = min(max(prob, 5.0), 95.0)
        est_odds = 100.0 / prob

        ps_msg = (
            f"{BRAND_HEADER}\n"
            f":fire: PLAYER SPECIAL | {ps_match} :fire:\n"
            f":soccer: {ps_player} - {ps_market}\n"
            f" $$$ Becsült esély: {prob:.1f}% | $$$ Becsült odds: ~~~ {est_odds:.2f} ~~~\n"
            f" {confidence_tag(prob)}\n"
            f"{BRAND_FOOTER}"
        )
        st.session_state.player_special_result = ps_msg
        st.session_state["ps_prev"] = ps_msg

    ps_preview = ""
    if st.session_state.player_special_result:
        st.write("#### player special preview:")
        ps_preview = st.text_area("player special text", height=150, key="ps_prev")

    ps_b1, ps_b2 = st.columns(2)
    if ps_b1.button("send special #free-bets", key="ps_free_btn", use_container_width=True):
        if not ps_preview:
            st.warning("generate a player special first!")
        else:
            send_discord(free_webhook, ps_preview, label="free-bets")

    if ps_b2.button("send special #vip-bets", key="ps_vip_btn", use_container_width=True):
        if not ps_preview:
            st.warning("generate a player special first!")
        else:
            send_discord(vip_webhook, ps_preview, label="vip-bets")

# ================= NBA FÜL =================
with tab_nba:
    st.subheader(" NBA expected score, handicap & score simulator ;-; :3 3")
    nba_matches = fetch_espn_scoreboard("basketball/nba")

    auto_nba = None
    default_h_proj, default_a_proj = 114.5, 111.0
    if nba_matches:
        nba_opts = [m["label"] + f" ({m['status']})" for m in nba_matches]
        nba_idx = st.selectbox(
            " NBA matches (auto research):",
            range(len(nba_opts)),
            format_func=lambda i: nba_opts[i],
            help="pulls today's nba games & w-l records from espn"
        )
        auto_nba = nba_matches[nba_idx]
        hw, hl = auto_nba["home_rec"]
        aw, al = auto_nba["away_rec"]
        h_wp = (hw + 2) / (hw + hl + 4)
        a_wp = (aw + 2) / (aw + al + 4)
        default_h_proj = round(113.0 + (h_wp - a_wp) * 14.0 + 1.5, 1)
        default_a_proj = round(113.0 + (a_wp - h_wp) * 14.0 - 1.0, 1)
        st.info(f"automatic form: **{auto_nba['home']}** `{hw}-{hl}` | **{auto_nba['away']}** `{aw}-{al}`")

    nc1, nc2 = st.columns(2)
    nba_home = nc1.text_input("home team", value=auto_nba["home"] if auto_nba else "Lakers")
    nba_away = nc2.text_input("away team", value=auto_nba["away"] if auto_nba else "Celtics")

    col_a, col_b = st.columns(2)
    home_proj = col_a.number_input(
        "home expected scores", 80.0, 145.0, float(default_h_proj), 0.5,
        help="auto calc from w-l record + home court edge. change it if a star player is out"
    )
    away_proj = col_b.number_input(
        "away expected scores", 80.0, 145.0, float(default_a_proj), 0.5,
        help="auto calc from w-l record. tweak it if u know better bro"
    )

    nba_sc1, nba_sc2 = st.columns([3, 1])
    with nba_sc1:
        nba_std_slider = st.slider(
            "game spread / std dev (NBA avg ~11.5 pts)",
            8.0, 16.0, 11.5, 0.5,
            key="nba_std_slider",
            help="how random the score diff is. low = tight game, 11.5 = normal nba, high = blowout or garbage time madness"
        )
    with nba_sc2:
        std_dev = st.number_input(
            "type exact",
            8.0, 16.0, float(nba_std_slider), 0.5,
            key="nba_std_input",
            help="type the exact std dev number here if u hate sliders"
        )

    spread_line = st.number_input(
        "handicap line (home pov, e.g. -4.5)", -25.0, 25.0, -3.5, 0.5,
        help="bookie spread for the home team. -4.5 means home gotta win by 5+ pts"
    )
    total_line = st.number_input(
        "total points line (Over/Under)", 180.0, 260.0, 224.5, 0.5,
        help="combined points line from ur bookie. over hits if both teams score more than this"
    )

    if st.button("🚀 1 000 000 NBA Simulationn", type="primary"):
        rng = np.random.default_rng()
        sim_diff = rng.normal(home_proj - away_proj, std_dev, sim_count)
        sim_total = rng.normal(home_proj + away_proj, std_dev * 1.35, sim_count)

        home_win = float(np.mean(sim_diff > 0) * 100)
        away_win = 100.0 - home_win
        cover_spread = float(np.mean(sim_diff > -spread_line) * 100)
        away_spread = 100.0 - cover_spread
        over_prob = float(np.mean(sim_total > total_line) * 100)
        under_prob = 100.0 - over_prob

        nba_tips = [
            (f"{nba_home} win", home_win),
            (f"{nba_away} win", away_win),
            (f"{nba_home} ({spread_line:+.1f}) handicap", cover_spread),
            (f"{nba_away} ({-spread_line:+.1f}) handicap", away_spread),
            (f"Total pts {total_line} OVERR", over_prob),
            (f"Total pts {total_line} UNDER", under_prob),
        ]
        nba_tips.sort(key=lambda x: x[1], reverse=True)

        match_str = f"{nba_home} vs {nba_away}"
        st.session_state.nba_result = {
            "match_name": match_str,
            "tips": nba_tips,
            "sim_count": sim_count,
        }
        ft = pick_free_tip(nba_tips)
        if ft:
            f_name, f_prob, f_odds = ft
            st.session_state["nba_free_prev"] = format_free_msg(":basketball:", match_str, "", f_name, f_prob, f_odds)

    nba_free_preview = ""
    nba_vip_preview = ""
    if st.session_state.nba_result:
        res = st.session_state.nba_result
        st.write("#### preview (Free-bets):")
        nba_free_preview = st.text_area("NBA Free preview", height=130, key="nba_free_prev")

        vip_style_nba = st.selectbox(
            "vip post style (NBA):",
            ["TOP (1 tipp + parlay)", "Top 5 Safe", "Mixed (All-in-One)", "Value / High Odds", "Full List (All Tips)"],
            key="vip_style_nba"
        )
        st.session_state["nba_vip_prev"] = format_vip_msg(":basketball:", res["match_name"], "", res["tips"], res["sim_count"], style=vip_style_nba)

        st.write("#### preview (VIP-bets):")
        nba_vip_preview = st.text_area("NBA VIP preview", height=200, key="nba_vip_prev")

    nb1, nb2 = st.columns(2)
    if nb1.button(" send #free-bets", key="nba_free_btn", use_container_width=True):
        if not nba_free_preview:
            st.warning("you have to run a simulation first!")
        else:
            send_discord(free_webhook, nba_free_preview, label="free-bets")

    if nb2.button("send #vip-bets", key="nba_vip_btn", use_container_width=True):
        if not nba_vip_preview:
            st.warning("you have to run a simulation first!")
        else:
            send_discord(vip_webhook, nba_vip_preview, label="vip-bets")

# ================= NFL FÜL =================
with tab_nfl:
    st.subheader("🏈 NFL expected score, handicap & total pts simulator ;-; :3 3")
    nfl_matches = fetch_espn_scoreboard("football/nfl")

    auto_nfl = None
    default_nfl_h, default_nfl_a = 23.5, 20.5
    if nfl_matches:
        nfl_opts = [m["label"] + f" ({m['status']})" for m in nfl_matches]
        nfl_idx = st.selectbox(
            " NFL matches (auto research):",
            range(len(nfl_opts)),
            format_func=lambda i: nfl_opts[i],
            help="pulls current nfl games & w-l records from espn"
        )
        auto_nfl = nfl_matches[nfl_idx]
        hw, hl = auto_nfl["home_rec"]
        aw, al = auto_nfl["away_rec"]
        h_wp = (hw + 2) / (hw + hl + 4)
        a_wp = (aw + 2) / (aw + al + 4)
        default_nfl_h = round(22.5 + (h_wp - a_wp) * 10.0 + 1.5, 1)
        default_nfl_a = round(22.5 + (a_wp - h_wp) * 10.0 - 1.0, 1)
        st.info(f"automatic form: **{auto_nfl['home']}** `{hw}-{hl}` | **{auto_nfl['away']}** `{aw}-{al}`")

    nfl_c1, nfl_c2 = st.columns(2)
    nfl_home = nfl_c1.text_input("home team (NFL)", value=auto_nfl["home"] if auto_nfl else "Chiefs")
    nfl_away = nfl_c2.text_input("away team (NFL)", value=auto_nfl["away"] if auto_nfl else "49ers")

    nfl_a, nfl_b = st.columns(2)
    nfl_h_proj = nfl_a.number_input(
        "home expected score", 7.0, 50.0, float(default_nfl_h), 0.5,
        help="auto calculated from w-l record + home field advantage. u can change it manually if u know better bro"
    )
    nfl_a_proj = nfl_b.number_input(
        "away expected score", 7.0, 50.0, float(default_nfl_a), 0.5,
        help="auto calculated from w-l record. tweak it if a star qb is injured or sum"
    )

    sc1, sc2 = st.columns([3, 1])
    with sc1:
        nfl_std_slider = st.slider(
            "game spread / std dev (NFL avg ~13.5 pts)",
            8.0, 18.0, 13.5, 0.5,
            key="nfl_std_slider",
            help="how crazy/random the game is. low (8-10) = tight boring game, avg (13.5) = normal nfl, high (16+) = blowout or shootout chaos"
        )
    with sc2:
        nfl_std = st.number_input(
            "type exact",
            8.0, 18.0, float(nfl_std_slider), 0.5,
            key="nfl_std_input",
            help="type the exact std dev number here if u hate sliders"
        )

    nfl_spread = st.number_input(
        "handicap line (home pov, e.g. -3.5)", -25.0, 25.0, -2.5, 0.5,
        help="the bookie spread for the home team. -3.5 means home gotta win by 4+ pts, +3.5 means they can lose by 3 and still cash"
    )
    nfl_total = st.number_input(
        "total points line (Over/Under)", 25.0, 70.0, 44.5, 0.5,
        help="combined points line from ur bookie. over hits if both teams score more than this together"
    )

    if st.button("🚀 1 000 000 NFL Simulationn", type="primary"):
        rng = np.random.default_rng()
        sim_diff = rng.normal(nfl_h_proj - nfl_a_proj, nfl_std, sim_count)
        sim_total = rng.normal(nfl_h_proj + nfl_a_proj, nfl_std * 1.15, sim_count)

        home_win = float(np.mean(sim_diff > 0) * 100)
        away_win = 100.0 - home_win
        cover_spread = float(np.mean(sim_diff > -nfl_spread) * 100)
        away_spread = 100.0 - cover_spread
        over_prob = float(np.mean(sim_total > nfl_total) * 100)
        under_prob = 100.0 - over_prob

        nfl_tips = [
            (f"{nfl_home} win", home_win),
            (f"{nfl_away} win", away_win),
            (f"{nfl_home} ({nfl_spread:+.1f}) handicap", cover_spread),
            (f"{nfl_away} ({-nfl_spread:+.1f}) handicap", away_spread),
            (f"Total pts {nfl_total} OVERR", over_prob),
            (f"Total pts {nfl_total} UNDER", under_prob),
        ]
        nfl_tips.sort(key=lambda x: x[1], reverse=True)

        nfl_match_str = f"{nfl_home} vs {nfl_away}"
        st.session_state.nfl_result = {
            "match_name": nfl_match_str,
            "tips": nfl_tips,
            "sim_count": sim_count,
        }
        ft = pick_free_tip(nfl_tips)
        if ft:
            f_name, f_prob, f_odds = ft
            st.session_state["nfl_free_prev"] = format_free_msg(":football:", nfl_match_str, "", f_name, f_prob, f_odds)

    nfl_free_preview = ""
    nfl_vip_preview = ""
    if st.session_state.nfl_result:
        res = st.session_state.nfl_result
        st.write("#### preview (Free-bets):")
        nfl_free_preview = st.text_area("NFL Free preview", height=130, key="nfl_free_prev")

        vip_style_nfl = st.selectbox(
            "vip post style (NFL):",
            ["TOP (1 tipp + parlay)", "Top 5 Safe", "Mixed (All-in-One)", "Value / High Odds", "Full List (All Tips)"],
            key="vip_style_nfl"
        )
        st.session_state["nfl_vip_prev"] = format_vip_msg(":football:", res["match_name"], "", res["tips"], res["sim_count"], style=vip_style_nfl)

        st.write("#### preview (VIP-bets):")
        nfl_vip_preview = st.text_area("NFL VIP preview", height=200, key="nfl_vip_prev")

    nfl_b1, nfl_b2 = st.columns(2)
    if nfl_b1.button(" send #free-bets", key="nfl_free_btn", use_container_width=True):
        if not nfl_free_preview:
            st.warning("you have to run a simulation first!")
        else:
            send_discord(free_webhook, nfl_free_preview, label="free-bets")

    if nfl_b2.button("send #vip-bets", key="nfl_vip_btn", use_container_width=True):
        if not nfl_vip_preview:
            st.warning("you have to run a simulation first!")
        else:
            send_discord(vip_webhook, nfl_vip_preview, label="vip-bets")

    if st.button("🏈 send #nfl", key="nfl_own_btn", use_container_width=True):
        if not nfl_vip_preview:
            st.warning("you have to run a simulation first!")
        else:
            send_discord(nfl_webhook, nfl_vip_preview, label="nfl")

# ================= PARLAY KERESŐ FÜL =================
with tab_parlay:
    st.subheader(" degen parlay finder")
    st.caption("xd --------$$$$$$$$$$$$$$$$$$$$$$$$$$1~~-112-2$$$$$###########")

    pc1, pc2, pc3 = st.columns(3)
    min_odds = pc1.number_input(
        "minimum odds", 1.10, 50.0, 2.00, 0.10,
        help="lowest total odds u want for the parlay"
    )
    max_odds = pc2.number_input(
        "maximum odds", 1.20, 100.0, 4.00, 0.10,
        help="highest total odds u want. bigger range = way more combos found"
    )
    num_legs = pc3.slider(
        "how many legs?", 2, 6, 3,
        help="how many games u wanna stack together. more legs = bigger payout but higher chance to sell the slip"
    )

    selected_sports = st.multiselect(
        "which leagues?",
        ["Premier League", "La Liga", "Bundesliga", "Serie A", "Bajnokok Ligája", "NBA", "NFL"],
        default=["Premier League", "La Liga", "NBA"],
        help="pick which leagues the bot should grab games from"
    )

    sport_paths = {
        "Premier League": "soccer/eng.1",
        "La Liga": "soccer/esp.1",
        "Bundesliga": "soccer/ger.1",
        "Serie A": "soccer/ita.1",
        "Bajnokok Ligája": "soccer/uefa.champions",
        "NBA": "basketball/nba",
        "NFL": "football/nfl",
    }

    if st.button(" find that parlay boy !", type="primary", use_container_width=True):
        rng = np.random.default_rng()
        pool = []

        for s_name in selected_sports:
            for m in fetch_espn_scoreboard(sport_paths[s_name]):
                hw, hl = m["home_rec"]
                aw, al = m["away_rec"]
                h_wp = (hw + 2) / (hw + hl + 4)
                a_wp = (aw + 2) / (aw + al + 4)

                if m["sport"] == "soccer":
                    lam_h = max(1.15 + (h_wp - a_wp) * 1.4 + 0.25, 0.45)
                    lam_a = max(1.05 + (a_wp - h_wp) * 1.4, 0.35)
                    sh = rng.poisson(lam_h, 50_000)
                    sa = rng.poisson(lam_a, 50_000)
                    candidates = [
                        ("home or tie (1X)", float(np.mean(sh >= sa) * 100)),
                        ("away or tie (X2)", float(np.mean(sh <= sa) * 100)),
                        ("home win (1)", float(np.mean(sh > sa) * 100)),
                        ("goals over 1.5", float(np.mean((sh + sa) > 1.5) * 100)),
                        ("goals under 3.5", float(np.mean((sh + sa) < 3.5) * 100)),
                    ]
                    emoji = ":soccer:"
                elif m["sport"] == "nfl":
                    hp = 22.5 + (h_wp - a_wp) * 10.0 + 1.5
                    ap = 22.5 + (a_wp - h_wp) * 10.0 - 1.0
                    diff = rng.normal(hp - ap, 13.5, 50_000)
                    candidates = [
                        (f"{m['home']} win", float(np.mean(diff > 0) * 100)),
                        (f"{m['away']} win", float(np.mean(diff < 0) * 100)),
                    ]
                    emoji = ":football:"
                else:
                    hp = 113.0 + (h_wp - a_wp) * 14.0 + 1.5
                    ap = 113.0 + (a_wp - h_wp) * 14.0 - 1.0
                    diff = rng.normal(hp - ap, 11.5, 50_000)
                    candidates = [
                        (f"{m['home']} win", float(np.mean(diff > 0) * 100)),
                        (f"{m['away']} win", float(np.mean(diff < 0) * 100)),
                    ]
                    emoji = ":basketball:"

                candidates.sort(key=lambda x: x[1], reverse=True)
                best_tip, best_prob = candidates[0]
                if 20.0 <= best_prob <= 95.0:
                    pool.append({
                        "match": m["label"],
                        "tip": best_tip,
                        "prob": best_prob,
                        "odds": 100.0 / best_prob,
                        "emoji": emoji,
                    })

        if len(pool) < num_legs:
            st.warning(f"not enough active matches for a  ({len(pool)} )  {num_legs} leg parlay. select more leagues!!")
            st.session_state.parlay_result = None
        else:
            best_combo = None
            best_combo_prob = -1.0
            for combo in itertools.combinations(pool[:16], num_legs):
                total_odds = 1.0
                total_prob = 1.0
                for leg in combo:
                    total_odds *= leg["odds"]
                    total_prob *= (leg["prob"] / 100.0)
                if min_odds <= total_odds <= max_odds and total_prob > best_combo_prob:
                    best_combo_prob = total_prob
                    best_combo = (combo, total_odds, total_prob * 100.0)

            if best_combo:
                st.session_state.parlay_result = best_combo
                combo, total_odds, total_prob = best_combo
                p_lines = [BRAND_HEADER]
                for leg in combo:
                    p_lines.append(
                        f"{leg['emoji']} {leg['match']} {leg['emoji']} | :dart: {leg['tip']} (~{leg['odds']:.2f}) :dart:"
                    )
                p_lines.append(
                    f" ---.-. all-probability: {total_prob:.1f}% | ~ all-odds $$: {total_odds:.2f} :2222"
                )
                p_lines.append(f" {confidence_tag(total_prob)}")
                p_lines.append(BRAND_FOOTER)
                st.session_state["parlay_prev"] = "\n".join(p_lines)
            else:
                st.warning("no parlay in this odds :(. make the range bigger!!")
                st.session_state.parlay_result = None

    parlay_preview = ""
    if st.session_state.parlay_result:
        st.write("#### parlay preview:")
        parlay_preview = st.text_area("parlay text", height=200, key="parlay_prev")

    pb1, pb2 = st.columns(2)
    if pb1.button("parlay send #free-bets", key="parlay_free_btn", use_container_width=True):
        if not parlay_preview:
            st.warning("you gotta make a parlay first")
        else:
            send_discord(free_webhook, parlay_preview, label="free-bets")

    if pb2.button("parlay send #vip-bets", key="parlay_vip_btn", use_container_width=True):
        if not parlay_preview:
            st.warning("you gotta make a parlay first!")
        else:
            send_discord(vip_webhook, parlay_preview, label="vip-bets")

    if st.button("parlay send #parlay", key="parlay_own_btn", use_container_width=True):
        if not parlay_preview:
            st.warning("you gotta make a parlay first!")
        else:
            send_discord(parlay_webhook, parlay_preview, label="parlay")

# ================= VIP TOP PICKS (MULTI-MATCH SCANNER) =================
with tab_vip_scan:
    st.subheader("👑 VIP TOP PICKS – legstabilabb aktualis meccsek")
    st.caption("atnezi az osszes kivalasztott ligat, megnezi melyikrol van a legtobb W-L adat + legnagyobb esely, es osszeallit egy fullos VIP postot $$$")

    vc1, vc2 = st.columns(2)
    vip_leagues = vc1.multiselect(
        "leagues to scan:",
        ["Premier League", "La Liga", "Bundesliga", "Serie A", "Bajnokok Ligája", "NBA", "NFL"],
        default=["Premier League", "La Liga", "Bundesliga", "Serie A", "Bajnokok Ligája", "NBA", "NFL"],
        key="vip_scan_leagues"
    )
    vip_top_n = vc2.slider("how many top picks in the post?", 3, 12, 6, key="vip_scan_n")

    if st.button("👑 SCAN & BUILD VIP SLIP", type="primary", use_container_width=True):
        rng = np.random.default_rng()
        all_picks = []

        for s_name in vip_leagues:
            for m in fetch_espn_scoreboard(sport_paths[s_name]):
                hw, hl = m["home_rec"]
                aw, al = m["away_rec"]
                games_info = (hw + hl) + (aw + al)  # minel tobb meccs, annal stabilabb adat
                h_wp = (hw + 2) / (hw + hl + 4)
                a_wp = (aw + 2) / (aw + al + 4)

                if m["sport"] == "soccer":
                    lam_h = max(1.15 + (h_wp - a_wp) * 1.4 + 0.25, 0.45)
                    lam_a = max(1.05 + (a_wp - h_wp) * 1.4, 0.35)
                    sh = rng.poisson(lam_h, 60_000)
                    sa = rng.poisson(lam_a, 60_000)
                    candidates = [
                        ("home or tie (1X)", float(np.mean(sh >= sa) * 100)),
                        ("away or tie (X2)", float(np.mean(sh <= sa) * 100)),
                        ("home win (1)", float(np.mean(sh > sa) * 100)),
                        ("goals over 1.5", float(np.mean((sh + sa) > 1.5) * 100)),
                        ("goals under 3.5", float(np.mean((sh + sa) < 3.5) * 100)),
                    ]
                    emoji = ":soccer:"
                elif m["sport"] == "nfl":
                    hp = 22.5 + (h_wp - a_wp) * 10.0 + 1.5
                    ap = 22.5 + (a_wp - h_wp) * 10.0 - 1.0
                    diff = rng.normal(hp - ap, 13.5, 60_000)
                    candidates = [
                        (f"{m['home']} win", float(np.mean(diff > 0) * 100)),
                        (f"{m['away']} win", float(np.mean(diff < 0) * 100)),
                    ]
                    emoji = ":football:"
                else:
                    hp = 113.0 + (h_wp - a_wp) * 14.0 + 1.5
                    ap = 113.0 + (a_wp - h_wp) * 14.0 - 1.0
                    diff = rng.normal(hp - ap, 11.5, 60_000)
                    candidates = [
                        (f"{m['home']} win", float(np.mean(diff > 0) * 100)),
                        (f"{m['away']} win", float(np.mean(diff < 0) * 100)),
                    ]
                    emoji = ":basketball:"

                candidates.sort(key=lambda x: x[1], reverse=True)
                best_tip, best_prob = candidates[0]
                # Stabilitasi pont: valoszinuseg + adatmennyiseg bonusz
                stability_score = best_prob + min(games_info * 0.15, 10.0)
                all_picks.append({
                    "league": s_name,
                    "match": m["label"],
                    "tip": best_tip,
                    "prob": best_prob,
                    "odds": 100.0 / max(best_prob, 1.0),
                    "emoji": emoji,
                    "games_info": games_info,
                    "score": stability_score,
                })

        if not all_picks:
            st.warning("no active games found right now in the selected leagues :(")
            st.session_state.vip_scanner_result = None
        else:
            all_picks.sort(key=lambda x: x["score"], reverse=True)
            top_picks = all_picks[:vip_top_n]
            lines = [
                BRAND_HEADER,
                f":crown: VIP MULTI-LEAGUE TOP {len(top_picks)} | MOST STABLE INFO :crown:",
            ]
            for p in top_picks:
                lines.append(
                    f"{p['emoji']} [{p['league']}] {p['match']} -> :dart: {p['tip']} | "
                    f"{p['prob']:.1f}% (~{p['odds']:.2f}) | {confidence_tag(p['prob'])}"
                )
            lines.append(BRAND_FOOTER)
            msg = "\n".join(lines)
            st.session_state.vip_scanner_result = msg
            st.session_state["vip_scan_prev"] = msg

    vip_scan_preview = ""
    if st.session_state.vip_scanner_result:
        st.write("#### VIP Top Picks preview:")
        vip_scan_preview = st.text_area("VIP scan text", height=260, key="vip_scan_prev")

    vs1, vs2, vs3 = st.columns(3)
    if vs1.button("send #vip-bets", key="vs_vip_btn", use_container_width=True):
        if not vip_scan_preview:
            st.warning("run the scan first!")
        else:
            send_discord(vip_webhook, vip_scan_preview, label="vip-bets")
    if vs2.button("send #free-bets", key="vs_free_btn", use_container_width=True):
        if not vip_scan_preview:
            st.warning("run the scan first!")
        else:
            send_discord(free_webhook, vip_scan_preview, label="free-bets")
    if vs3.button("send #parlay", key="vs_parlay_btn", use_container_width=True):
        if not vip_scan_preview:
            st.warning("run the scan first!")
        else:
            send_discord(parlay_webhook, vip_scan_preview, label="parlay")

# ================= TIPPNAPLÓ FÜL =================
with tab_log:
    st.subheader("📒 elküldött tippek")
    found = grade_log()
    if found:
        st.success(f"{found} tipp eredménye beírva.")
    log = read_log()
    upload = st.file_uploader("korábbi napló visszatöltése (csv)", type="csv", key="log_up")
    if upload and st.button("visszatöltés (felülírja a mostanit)", key="log_restore"):
        pd.read_csv(upload)[LOG_COLS].to_csv(LOG_FILE, index=False)
        st.rerun()
    if log.empty:
        st.info("még üres. amit elküldesz discordra, ide kerül magától.")
    else:
        edited = st.data_editor(
            log, hide_index=True, key="log_editor", disabled=["datum", "csatorna", "meccs", "tipp"],
            column_config={"eredmeny": st.column_config.SelectboxColumn(options=["", "W", "L", "V"])},
        )
        if st.button("módosítások mentése", key="log_update"):
            edited.fillna({"eredmeny": ""}).to_csv(LOG_FILE, index=False)
            st.rerun()
        stake = st.number_input("tét tippenként (Ft)", 100, 1_000_000, 1000, 100, key="log_stake")
        won, lost = log[log["eredmeny"] == "W"], log[log["eredmeny"] == "L"]
        profit = stake * ((won["odds"] - 1).sum() - len(lost))
        m1, m2, m3 = st.columns(3)
        m1.metric("W / L", f"{len(won)} / {len(lost)}")
        m2.metric("profit (Ft)", f"{profit:+,.0f}")
        m3.metric("még nyitott", int((log["eredmeny"] == "").sum()))
        st.download_button("napló letöltése (csv)", log.to_csv(index=False).encode("utf-8-sig"),
                           "tippnaplo.csv", "text/csv", key="log_dl")
