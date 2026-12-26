import streamlit as st
import streamlit.components.v1 as components
import numpy as np
import pandas as pd
import requests
import itertools
import io
import os
from datetime import datetime
from scipy.optimize import minimize
from scipy.stats import poisson

APP_NAME = " $$ I☆B☆M $$  "
BRAND_HEADER = "------ $ $ $ InternetBettingMoney $ $ $ ------"
BRAND_FOOTER = "-----------------------------------------------."
LOG_FILE = "bets_log.csv"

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
        top: 0; left: 0; width: 100%; height: 4px;
        background: linear-gradient(90deg, #9d4edd, #00f5d4, #3a86ff, #ff006e, #9d4edd);
        background-size: 200% 100%;
        animation: rgbMove 3s linear infinite;
        z-index: 999999;
        box-shadow: 0 0 12px rgba(157, 78, 221, 0.9);
    }
    .stApp { background-color: #0b0914; color: #e9d8fd; }
    [data-testid="stSidebar"] {
        background-color: #120d21;
        border-right: 1px solid rgba(157, 78, 221, 0.35);
    }
    .stButton > button[kind="primary"] {
        background: linear-gradient(90deg, #7b2cbf, #9d4edd);
        border: 1px solid #c77dff; color: #ffffff;
        box-shadow: 0 0 14px rgba(157, 78, 221, 0.45);
        font-weight: 700; transition: all 0.2s ease;
    }
    .stButton > button[kind="primary"]:hover {
        background: linear-gradient(90deg, #9d4edd, #c77dff);
        box-shadow: 0 0 22px rgba(199, 125, 255, 0.8);
        transform: translateY(-1px);
    }
    .stButton > button:not([kind="primary"]) {
        background-color: #1a1230; border: 1px solid #7b2cbf; color: #e0aaff;
        transition: all 0.2s ease;
    }
    .stButton > button:not([kind="primary"]):hover {
        border-color: #c77dff; color: #ffffff;
        box-shadow: 0 0 12px rgba(157, 78, 221, 0.5);
    }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: #c77dff !important; border-bottom-color: #9d4edd !important;
    }
    @keyframes wave {
        0%, 100% { transform: translateY(0); }
        50% { transform: translateY(-8px); }
    }
    .wavy-title span {
        display: inline-block; font-size: 2.4rem; font-weight: 800;
        font-family: "Courier New", monospace; color: #e0aaff;
        text-shadow: 0 0 10px #9d4edd, 0 0 20px rgba(157, 78, 221, 0.6);
        animation: wave 1.4s ease-in-out infinite;
    }
    div[data-baseweb="slider"] div[role="slider"] {
        background-color: #9d4edd !important; border-color: #e0aaff !important;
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

st.caption(f"{APP_NAME.strip()} $ $ $ ibm $ $ $")

for key in ["foci_result", "nba_result", "nfl_result", "parlay_result", "player_special_result"]:
    if key not in st.session_state:
        st.session_state[key] = None

# ================= SIDEBAR =================
with st.sidebar:
    st.header("settings")
    odds_api_key = st.text_input(
        "The Odds API Key",
        value=get_secret("ODDS_API_KEY", ""),
        type="password",
        help="Ingyenes kulcs: https://the-odds-api.com/"
    )
    vip_webhook = st.text_input("VIP-BETS Webhook URL", value=get_secret("VIP_WEBHOOK", DEFAULT_VIP_WEBHOOK), type="password")
    free_webhook = st.text_input("FREE-BETS Webhook URL", value=get_secret("FREE_WEBHOOK", DEFAULT_FREE_WEBHOOK), type="password")
    parlay_webhook = st.text_input("PARLAY Webhook URL", value=get_secret("PARLAY_WEBHOOK", DEFAULT_PARLAY_WEBHOOK), type="password")
    nfl_webhook = st.text_input("NFL Webhook URL", value=get_secret("NFL_WEBHOOK", DEFAULT_NFL_WEBHOOK), type="password")
    sim_count = st.select_slider(
        "simulation count",
        options=[100_000, 500_000, 1_000_000],
        value=1_000_000
    )
    if st.button("logout", use_container_width=True):
        st.session_state.authenticated = False
        st.rerun()

# ================= 1. THE ODDS API & NO-VIG =================
def remove_vig(odds_list):
    """Árrés levonása (Power/Proportional módszer) a fogadóirodai oddsokból."""
    if not odds_list or any(o <= 1.0 for o in odds_list):
        return [0.0 for _ in odds_list]
    raw_probs = [1.0 / o for o in odds_list]
    total = sum(raw_probs)
    return [p / total for p in raw_probs]

@st.cache_data(ttl=600)
def fetch_real_odds(api_key, sport_key):
    """Valódi oddsok behúzása a The Odds API-ról."""
    if not api_key:
        return []
    url = f"https://api.the-odds-api.com/v4/sports/{sport_key}/odds/"
    params = {
        "apiKey": api_key,
        "regions": "eu",
        "markets": "h2h",
        "oddsFormat": "decimal"
    }
    try:
        r = requests.get(url, params=params, timeout=10)
        if r.status_code != 200:
            return []
        return r.json()
    except Exception:
        return []

def find_odds_for_match(odds_data, home_name, away_name):
    """Megkeresi az átlagos irodai oddsokat egy adott meccshez."""
    h_low, a_low = home_name.lower(), away_name.lower()
    for ev in odds_data:
        eh, ea = ev.get("home_team", "").lower(), ev.get("away_team", "").lower()
        if (h_low[:5] in eh or eh[:5] in h_low) and (a_low[:5] in ea or ea[:5] in a_low):
            h_odds, d_odds, a_odds = [], [], []
            for bm in ev.get("bookmakers", []):
                for mk in bm.get("markets", []):
                    if mk.get("key") == "h2h":
                        for out in mk.get("outcomes", []):
                            name = out["name"].lower()
                            if name == eh:
                                h_odds.append(out["price"])
                            elif name == ea:
                                a_odds.append(out["price"])
                            elif name == "draw":
                                d_odds.append(out["price"])
            if h_odds and a_odds:
                res = {"home": float(np.mean(h_odds)), "away": float(np.mean(a_odds))}
                if d_odds:
                    res["draw"] = float(np.mean(d_odds))
                return res
    return None

# ================= 2. DIXON-COLES (FOCI) & ELO (NBA/NFL) =================
FOOTBALL_DATA_URLS = {
    "Premier League": "https://www.football-data.co.uk/mmz4281/2425/E0.csv",
    "La Liga": "https://www.football-data.co.uk/mmz4281/2425/SP1.csv",
    "Bundesliga": "https://www.football-data.co.uk/mmz4281/2425/D1.csv",
    "Serie A": "https://www.football-data.co.uk/mmz4281/2425/I1.csv",
}

@st.cache_data(ttl=3600)
def fetch_football_data(league_name):
    url = FOOTBALL_DATA_URLS.get(league_name)
    if not url:
        return pd.DataFrame()
    try:
        r = requests.get(url, timeout=10)
        if r.status_code != 200:
            return pd.DataFrame()
        df = pd.read_csv(io.StringIO(r.text))
        df = df[["Date", "HomeTeam", "AwayTeam", "FTHG", "FTAG"]].dropna()
        df["Date"] = pd.to_datetime(df["Date"], dayfirst=True, errors="coerce")
        df = df.dropna(subset=["Date"]).sort_values("Date").reset_index(drop=True)
        return df
    except Exception:
        return pd.DataFrame()

def dixon_coles_tau(x, y, lambda_h, lambda_a, rho):
    if x == 0 and y == 0:
        return 1.0 - lambda_h * lambda_a * rho
    elif x == 0 and y == 1:
        return 1.0 + lambda_h * rho
    elif x == 1 and y == 0:
        return 1.0 + lambda_a * rho
    elif x == 1 and y == 1:
        return 1.0 - rho
    return 1.0

@st.cache_data(ttl=3600)
def fit_dixon_coles(df, xi=0.0045):
    """Dixon-Coles paraméterbecslés időbeli súlyozással (frissebb meccs = nagyobb súly)."""
    if df.empty or len(df) < 20:
        return None
    teams = sorted(list(set(df["HomeTeam"]).union(set(df["AwayTeam"]))))
    team_idx = {t: i for i, t in enumerate(teams)}
    n_teams = len(teams)

    h_idx = df["HomeTeam"].map(team_idx).values
    a_idx = df["AwayTeam"].map(team_idx).values
    hg = df["FTHG"].astype(int).values
    ag = df["FTAG"].astype(int).values

    max_date = df["Date"].max()
    days_ago = (max_date - df["Date"]).dt.days.values
    weights = np.exp(-xi * days_ago)

    init_params = np.concatenate([
        np.zeros(n_teams),  # attack
        np.zeros(n_teams),  # defense
        [0.25, -0.05]       # home_adv, rho
    ])

    def neg_log_lik(params):
        att = params[:n_teams]
        defn = params[n_teams:2*n_teams]
        home_adv = params[-2]
        rho = params[-1]

        lam_h = np.exp(att[h_idx] + defn[a_idx] + home_adv)
        lam_a = np.exp(att[a_idx] + defn[h_idx])

        tau = np.array([dixon_coles_tau(x, y, lh, la, rho) for x, y, lh, la in zip(hg, ag, lam_h, lam_a)])
        tau = np.clip(tau, 1e-6, 10.0)

        ll = weights * (
            np.log(tau) + poisson.logpmf(hg, lam_h) + poisson.logpmf(ag, lam_a)
        )
        # Regularizáció a konvergenciáért
        reg = 0.01 * (np.sum(att**2) + np.sum(defn**2))
        return -np.sum(ll) + reg

    cons = {"type": "eq", "fun": lambda x: np.sum(x[:n_teams])}
    res = minimize(neg_log_lik, init_params, method="SLSQP", constraints=cons, options={"maxiter": 60})
    att = res.x[:n_teams]
    defn = res.x[n_teams:2*n_teams]
    return {
        "teams": teams,
        "att": dict(zip(teams, att)),
        "def": dict(zip(teams, defn)),
        "home_adv": float(res.x[-2]),
        "rho": float(np.clip(res.x[-1], -0.2, 0.2)),
    }

def elo_expected_score(elo_h, elo_a, home_adv=65.0):
    return 1.0 / (1.0 + 10.0 ** ((elo_a - (elo_h + home_adv)) / 400.0))

def elo_to_spread(elo_h, elo_a, home_adv=65.0, sport="nba"):
    diff = (elo_h + home_adv) - elo_a
    # Kb. 28 Elo pont = 1 pont előny NBA-ben, 25 Elo = 1 pont NFL-ben
    divisor = 28.0 if sport == "nba" else 25.0
    return diff / divisor

# ================= 4. TIPPNAPLÓ (LOG & CLV) =================
def load_bet_log():
    if os.path.exists(LOG_FILE):
        return pd.read_csv(LOG_FILE)
    return pd.DataFrame(columns=[
        "Datum", "Sport", "Meccs", "Tipp", "Sajat_Esely_%", "Odds", "Zaro_Odds", "Eredmeny", "CLV_%", "Profit_1u"
    ])

def save_bet_log(df):
    df.to_csv(LOG_FILE, index=False)

def log_new_bet(sport, match_name, tip, prob, odds):
    df = load_bet_log()
    new_row = pd.DataFrame([{
        "Datum": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "Sport": sport,
        "Meccs": match_name,
        "Tipp": tip,
        "Sajat_Esely_%": round(prob, 2),
        "Odds": round(odds, 2),
        "Zaro_Odds": round(odds, 2),
        "Eredmeny": "Függőben",
        "CLV_%": 0.0,
        "Profit_1u": 0.0
    }])
    df = pd.concat([df, new_row], ignore_index=True)
    save_bet_log(df)
    st.success(f"Tipp elmentve a naplóba: {match_name} – {tip} @ {odds:.2f}")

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
                    parts = recs[0].get("summary", "0-0").split("-")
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
                "sport": "nba" if "nba" in sport_path else ("nfl" if "nfl" in sport_path else "soccer"),
            })
        return matches
    except Exception:
        return []

def parse_eredmenyek(text):
    stats = {
        "home_xg": 1.0, "away_xg": 1.0, "home_corners": 0, "away_corners": 0,
        "home_yellow": 0, "away_yellow": 0, "home_fouls": 0, "away_fouls": 0,
        "home_shots_box": 0, "away_shots_box": 0, "home_poss": 50, "away_poss": 50
    }
    lines = [l.strip() for l in text.splitlines() if l.strip()]

    def get_pair(keyword, is_float=False):
        for i, line in enumerate(lines):
            if keyword.lower() in line.lower() and 0 < i < len(lines) - 1:
                try:
                    p = lines[i - 1].replace("%", "")
                    n = lines[i + 1].replace("%", "")
                    return (float(p), float(n)) if is_float else (int(float(p)), int(float(n)))
                except ValueError:
                    continue
        return None

    for key, kw, is_f in [
        ("xg", "expected goals (xG)", True), ("corners", "corners", False),
        ("yellow", "yellows", False), ("fouls", "fouls", False),
        ("shots_box", "shots inside 16", False), ("poss", "possession", False)
    ]:
        if res := get_pair(kw, is_float=is_f):
            stats[f"home_{key}"], stats[f"away_{key}"] = res
    return stats

def pick_free_tip(tips):
    best, best_dist = None, 999.0
    for name, prob in tips:
        if prob <= 0:
            continue
        est_odds = 100.0 / prob
        dist = abs(est_odds - 1.40) - (1.0 if 1.25 <= est_odds <= 1.60 else 0.0)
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
        f"{BRAND_FOOTER}"
    )

def format_vip_msg(sport_emoji, match_name, mode_txt, tips, sim_n):
    mode_str = f" ({mode_txt})" if mode_txt else ""
    lines = [
        BRAND_HEADER,
        f"{sport_emoji} {match_name}{mode_str} | {sim_n:,} szim. {sport_emoji}",
    ]
    for name, prob in tips[:5]:
        odds = 100.0 / max(prob, 1.0)
        lines.append(f"{name} | {prob:.1f}% | \\~\\~\\~ {odds:.2f} odds \\~\\~\\~")
    lines.append(BRAND_FOOTER)
    return "\n".join(lines)

def send_discord(webhook_url, message, label=""):
    if not webhook_url:
        st.warning(f"Előbb add meg a(z) {label} Webhook URL-t a bal oldali menüben!")
        return
    try:
        r = requests.post(webhook_url, json={"content": message}, timeout=10)
        if r.status_code in [200, 204]:
            st.success(f"sucessfully sent to the {label} channel(s)!")
        else:
            st.error(f"error sending: {r.status_code} – {r.text}")
    except Exception as e:
        st.error(f"network error while sending discord rqeuest: {e}")

# ================= FÜLEK =================
tab_foci, tab_nba, tab_nfl, tab_parlay, tab_backtest, tab_log = st.tabs([
    "⚽ ball' ⚽",
    "🏀 nba ball 🏀",
    "🏈 nfl ball 🏈",
    "🎲 parlay finder",
    "📈 visszatesztelés",
    "📒 tippnapló & CLV"
])

# ================= FUTBALL FÜL =================
with tab_foci:
    col1, col2 = st.columns([1, 1])

    with col1:
        st.subheader("1. auto research / Dixon-Coles / live")
        league_map = {
            "Premier League": ("soccer/eng.1", "soccer_epl"),
            "La Liga": ("soccer/esp.1", "soccer_spain_la_liga"),
            "Bundesliga": ("soccer/ger.1", "soccer_germany_bundesliga"),
            "Serie A": ("soccer/ita.1", "soccer_italy_serie_a"),
            "Bajnokok Ligája": ("soccer/uefa.champions", "soccer_uefa_champs_league"),
        }
        selected_league = st.selectbox("championship", list(league_map.keys()))
        espn_path, odds_sport_key = league_map[selected_league]
        soccer_matches = fetch_espn_scoreboard(espn_path)
        odds_data = fetch_real_odds(odds_api_key, odds_sport_key) if odds_api_key else []

        # Dixon-Coles betöltése football-data.co.uk-ról
        dc_model = None
        if selected_league in FOOTBALL_DATA_URLS:
            with st.spinner("Dixon-Coles modell számítása (football-data.co.uk)..."):
                df_hist = fetch_football_data(selected_league)
                if not df_hist.empty:
                    dc_model = fit_dixon_coles(df_hist)

        auto_match = None
        if soccer_matches:
            options = [m["label"] + f" ({m['status']})" for m in soccer_matches]
            chosen_idx = st.selectbox("choose a match:", range(len(options)), format_func=lambda i: options[i])
            auto_match = soccer_matches[chosen_idx]
            st.info(f"**{auto_match['home']}** `{auto_match['home_rec'][0]}-{auto_match['home_rec'][1]}` | **{auto_match['away']}** `{auto_match['away_rec'][0]}-{auto_match['away_rec'][1]}`")

        match_name = st.text_input("match name", value=auto_match["label"] if auto_match else "home vs away")
        live_mode = st.toggle("live mode (Eredmenyek.com copy paste)")

        minute, parsed = 0, None
        home_goals_now = auto_match["home_score"] if auto_match else 0
        away_goals_now = auto_match["away_score"] if auto_match else 0
        if live_mode:
            minute = st.slider("minute", 1, 89, 45)
            raw_paste = st.text_area("paste eredmenyek.com stats:", height=120)
            parsed = parse_eredmenyek(raw_paste) if raw_paste else None
            c_g1, c_g2 = st.columns(2)
            home_goals_now = c_g1.number_input("home goals now:", 0, 15, home_goals_now)
            away_goals_now = c_g2.number_input("away goals now", 0, 15, away_goals_now)

# 5. HIÁNYZÓK, PIHENŐNAPOK (részletes magyarázatokkal)
        with st.expander("⚙️ Kontextus: Hiányzók, Pihenőnapok, Játékvezető"):
            st.caption(
                "Ezek a csúszkák közvetlenül módosítják a szimuláció gól- és lapátlagait. "
                "Hagyd alapértéken, ha nincs különösebb hír a meccsről."
            )
            ref_mult = st.slider(
                "Játékvezető szigorúsága (sárga lap szorzó)",
                0.7, 1.5, 1.0, 0.05,
                help=(
                    "Csak a sárga lapok várható számára hat.\n"
                    "• 0.70–0.85: Engedékeny bíró (kevés lap)\n"
                    "• 1.00: Átlagos bíró\n"
                    "• 1.15–1.50: Szigorú bíró (sokat osztogat)"
                )
            )
            h_inj = st.slider(
                "Hazai hiányzók / forma hatása (%)",
                -40, 20, 0, 5,
                help=(
                    "A hazai csapat várható góljait (xG/lambda) módosítja.\n"
                    "• -10% – -15%: 1 fontos kezdő hiányzik\n"
                    "• -20% – -30%: Fő gólvágó / kulcsember sérült\n"
                    "• 0%: Teljes keret, normál forma\n"
                    "• +5% – +15%: Extra erős forma / visszatérő sztár"
                )
            )
            a_inj = st.slider(
                "Vendég hiányzók / forma hatása (%)",
                -40, 20, 0, 5,
                help=(
                    "A vendég csapat várható góljait (xG/lambda) módosítja.\n"
                    "• -10% – -15%: 1 fontos kezdő hiányzik\n"
                    "• -20% – -30%: Fő gólvágó / kulcsember sérült\n"
                    "• 0%: Teljes keret, normál forma\n"
                    "• +5% – +15%: Extra erős forma / visszatérő sztár"
                )
            )
            c_r1, c_r2 = st.columns(2)
            h_rest = c_r1.number_input(
                "Hazai pihenőnapok",
                1, 14, 7,
                help="≤ 3 nap: fáradtság (-8% várható gól) | 4–6 nap: normál (0%) | ≥ 7 nap: friss (+3%)"
            )
            a_rest = c_r2.number_input(
                "Vendég pihenőnapok",
                1, 14, 7,
                help="≤ 3 nap: fáradtság (-8% várható gól) | 4–6 nap: normál (0%) | ≥ 7 nap: friss (+3%)"
            )
            h_rest_mult = 0.92 if h_rest <= 3 else (1.03 if h_rest >= 7 else 1.0)
            a_rest_mult = 0.92 if a_rest <= 3 else (1.03 if a_rest >= 7 else 1.0)
            st.caption(
                f"Aktív hatás — Hazai gól szorzó: `{(1.0 + h_inj/100.0)*h_rest_mult:.2f}x` | "
                f"Vendég gól szorzó: `{(1.0 + a_inj/100.0)*a_rest_mult:.2f}x`"
            )

        # Automatikus odds lekérés + No-Vig kijelzés
        real_odds = None
        if auto_match and odds_data:
            real_odds = find_odds_for_match(odds_data, auto_match["home"], auto_match["away"])
        with st.expander("💰 Irodai Oddsok (Automatikus lekérés & Value)"):
            if not odds_api_key:
                st.warning("Nincs megadva **The Odds API Key** a bal oldali menüben – jelenleg alapértelmezett oddsok látszanak.")
            elif real_odds:
                st.success("✅ Élő piaci átlagoddsok automatikusan betöltve a The Odds API-ról!")
            else:
                st.info("Nem találtam pontos egyezést az API-ban ehhez a meccshez, kézzel is átírhatod alább.")

            oc1, oc2, oc3 = st.columns(3)
            o_1 = oc1.number_input("Hazai (1)", 1.01, 50.0, float(real_odds["home"]) if real_odds else 2.10, 0.05)
            o_x = oc2.number_input("Döntetlen (X)", 1.01, 50.0, float(real_odds.get("draw", 3.40)) if real_odds else 3.40, 0.05)
            o_2 = oc3.number_input("Vendég (2)", 1.01, 50.0, float(real_odds["away"]) if real_odds else 3.50, 0.05)

            fair_probs = remove_vig([o_1, o_x, o_2])
            vig_pct = (1.0/o_1 + 1.0/o_x + 1.0/o_2 - 1.0) * 100.0
            st.caption(
                f"**Valós piaci esély (irodai haszon / {vig_pct:.1f}% vig nélkül):**  \n"
                f"1: `{fair_probs[0]*100:.1f}%` | X: `{fair_probs[1]*100:.1f}%` | 2: `{fair_probs[2]*100:.1f}%`"
            )

    with col2:
        st.subheader("2. simulator, VALUE & preview")
        if st.button("🚀 1 000 000 simulation (Dixon-Coles)", type="primary", use_container_width=True):
            rng = np.random.default_rng()
            if not live_mode or minute == 0:
                used_model = "Win-Rate"
                if dc_model and auto_match:
                    # Keresés a csapatnévben
                    h_key = next((t for t in dc_model["teams"] if t.lower()[:4] in auto_match["home"].lower()), None)
                    a_key = next((t for t in dc_model["teams"] if t.lower()[:4] in auto_match["away"].lower()), None)
                    if h_key and a_key:
                        lam_h_g = np.exp(dc_model["att"][h_key] + dc_model["def"][a_key] + dc_model["home_adv"])
                        lam_a_g = np.exp(dc_model["att"][a_key] + dc_model["def"][h_key])
                        used_model = "Dixon-Coles"
                    else:
                        hw, hl = auto_match["home_rec"]
                        aw, al = auto_match["away_rec"]
                        h_r, a_r = (hw + 2) / (hw + hl + 4), (aw + 2) / (aw + al + 4)
                        lam_h_g = max(1.15 + (h_r - a_r) * 1.4 + 0.25, 0.45)
                        lam_a_g = max(1.05 + (a_r - h_r) * 1.4, 0.35)
                else:
                    lam_h_g, lam_a_g = 1.45, 1.15

                # Kontextus alkalmazása
                lam_h_g *= (1.0 + h_inj / 100.0) * h_rest_mult
                lam_a_g *= (1.0 + a_inj / 100.0) * a_rest_mult
                lam_c, lam_y = 9.5, 4.2 * ref_mult
                hg_start, ag_start = 0, 0
            else:
                used_model = "Live-xG"
                played_ratio = max(minute / 90.0, 0.05)
                rem_ratio = (90.0 - minute) / 90.0
                if parsed:
                    lam_h_g = max((parsed["home_xg"] / played_ratio) * rem_ratio, 0.05)
                    lam_a_g = max((parsed["away_xg"] / played_ratio) * rem_ratio, 0.05)
                    lam_c = max(((parsed["home_corners"] + parsed["away_corners"]) / played_ratio) * rem_ratio, 0.5)
                    lam_y = max(((parsed["home_yellow"] + parsed["away_yellow"]) / played_ratio) * rem_ratio * ref_mult * (1.25 if minute >= 60 else 1.0), 0.5)
                else:
                    lam_h_g, lam_a_g = 1.3 * rem_ratio, 1.1 * rem_ratio
                    lam_c, lam_y = 9.5 * rem_ratio, 4.2 * rem_ratio * ref_mult
                hg_start, ag_start = home_goals_now, away_goals_now

            sim_hg = hg_start + rng.poisson(lam_h_g, sim_count)
            sim_ag = ag_start + rng.poisson(lam_a_g, sim_count)
            sim_tot_g = sim_hg + sim_ag
            sim_tot_c = ((parsed["home_corners"] + parsed["away_corners"]) if parsed else 0) + rng.poisson(lam_c, sim_count)
            sim_tot_y = ((parsed["home_yellow"] + parsed["away_yellow"]) if parsed else 0) + rng.poisson(lam_y, sim_count)

            p1 = float(np.mean(sim_hg > sim_ag) * 100)
            px = float(np.mean(sim_hg == sim_ag) * 100)
            p2 = float(np.mean(sim_hg < sim_ag) * 100)

            tips = [
                ("home W (1)", p1), ("tie (X)", px), ("away W (2)", p2),
                ("home or X (1X)", float(np.mean(sim_hg >= sim_ag) * 100)),
                ("away or X (X2)", float(np.mean(sim_hg <= sim_ag) * 100)),
                (f"goals {np.floor(np.mean(sim_tot_g)) + 0.5:.1f} OVERR", float(np.mean(sim_tot_g > np.floor(np.mean(sim_tot_g)) + 0.5) * 100)),
                (f"goals {np.floor(np.mean(sim_tot_g)) + 1.5:.1f} UNDER", float(np.mean(sim_tot_g < np.floor(np.mean(sim_tot_g)) + 1.5) * 100)),
                (f"corners {np.floor(np.mean(sim_tot_c)) - 0.5:.1f} OVER", float(np.mean(sim_tot_c > np.floor(np.mean(sim_tot_c)) - 0.5) * 100)),
                (f"yellow cards {np.floor(np.mean(sim_tot_y)) - 0.5:.1f} OVER", float(np.mean(sim_tot_y > np.floor(np.mean(sim_tot_y)) - 0.5) * 100)),
            ]
            tips.sort(key=lambda x: x[1], reverse=True)

            mode_txt = f"{minute}. perc" if live_mode else used_model
            st.session_state.foci_result = {
                "match_name": match_name, "mode_txt": mode_txt,
                "avg_hg": float(np.mean(sim_hg)), "avg_ag": float(np.mean(sim_ag)),
                "avg_c": float(np.mean(sim_tot_c)), "avg_y": float(np.mean(sim_tot_y)),
                "tips": tips, "p1": p1, "px": px, "p2": p2, "o1": o_1, "ox": o_x, "o2": o_2,
                "sim_count": sim_count,
            }
            ft = pick_free_tip(tips)
            if ft:
                st.session_state["foci_free_prev"] = format_free_msg(":soccer:", match_name, mode_txt, ft[0], ft[1], ft[2])
            st.session_state["foci_vip_prev"] = format_vip_msg(":soccer:", match_name, mode_txt, tips, sim_count)

        foci_free_preview, foci_vip_preview = "", ""
        if st.session_state.foci_result:
            res = st.session_state.foci_result
            st.metric(f"expected score ({res['mode_txt']})", f"{res['avg_hg']:.2f} - {res['avg_ag']:.2f}")
            # Value ellenőrzés
            ev_rows = []
            for label, prob, odd in [("1 (Hazai)", res["p1"], res["o1"]), ("X (Dönt.)", res["px"], res["ox"]), ("2 (Vendég)", res["p2"], res["o2"])]:
                ev = (prob / 100.0) * odd
                ev_rows.append({"Piac": label, "Saját %": f"{prob:.1f}%", "Odds": odd, "EV (Esély×Odds)": f"{ev:.3f}", "VALUE?": "✅ IGEN" if ev > 1.0 else "❌ Nem"})
            st.dataframe(pd.DataFrame(ev_rows), hide_index=True, use_container_width=True)

            # Gyors mentés a tippnaplóba
            if st.button("💾 Legjobb 1X2 tipp mentése a tippnaplóba"):
                best_1x2 = max([("1", res["p1"], res["o1"]), ("X", res["px"], res["ox"]), ("2", res["p2"], res["o2"])], key=lambda x: (x[1]/100.0)*x[2])
                log_new_bet("Foci", res["match_name"], best_1x2[0], best_1x2[1], best_1x2[2])

            foci_free_preview = st.text_area("free post preview", height=120, key="foci_free_prev")
            foci_vip_preview = st.text_area("vip post preview", height=160, key="foci_vip_prev")

        b1, b2 = st.columns(2)
        if b1.button(" SEND #free-bets", key="foci_free_btn", use_container_width=True):
            send_discord(free_webhook, foci_free_preview, "free-bets") if foci_free_preview else st.warning("Előbb futtass szimulációt!")
        if b2.button(" SEND #vip-bets", key="foci_vip_btn", use_container_width=True):
            send_discord(vip_webhook, foci_vip_preview, "vip-bets") if foci_vip_preview else st.warning("Előbb futtass szimulációt!")

    # ================= PROFI VIP MULTI-MATCH VALUE SCANNER =================
    st.markdown("---")
    st.subheader("💎 VIP Multi-Match Value Scanner (Havi 10k Ft minőség)")
    st.caption(
        "Végigpásztázza a kiválasztott ligák összes meccsét, összeveti a modelledet a valódi irodai oddsokkal, "
        "és csak a valódi +EV (Value) tippeket válogatja össze egyetlen profi VIP Discord-posztba, Kelly tétajánlással!"
    )

    vs_c1, vs_c2, vs_c3 = st.columns([2, 1, 1])
    vip_leagues = vs_c1.multiselect(
        "Ligák szkennelése:",
        list(league_map.keys()),
        default=["Premier League", "La Liga", "Bundesliga", "Serie A"],
        key="vip_scan_leagues"
    )
    min_ev = vs_c2.number_input("Minimum EV (Edge)", 1.00, 1.50, 1.02, 0.01, help="1.02 = legalább +2% matematikai előny az irodával szemben")
    max_vip_picks = vs_c3.slider("Max tipp a posztban", 2, 10, 5, key="vip_max_picks")

    def calc_kelly_units(prob_pct, odds, fraction=0.25, max_u=3.0):
        """Negyed-Kelly (0.25) alapú tétajánlás egységben (1u = alap tét)."""
        p = prob_pct / 100.0
        q = 1.0 - p
        b = odds - 1.0
        if b <= 0:
            return 0.5
        kelly = (b * p - q) / b
        if kelly <= 0:
            return 0.0
        # Felskálázva 1-3 unit közé, biztonságos bankroll kezeléssel
        units = kelly * fraction * 100.0 * 0.25
        return round(min(max(units, 0.5), max_u), 1)

    if st.button("🚀 VIP CSOMAG GENERÁLÁSA (Több meccs + Valódi Value)", type="primary", use_container_width=True):
        if not odds_api_key:
            st.error("A valódi Value Scannerhez add meg a **The Odds API Key**-t a bal oldali menüben!")
        else:
            vip_picks = []
            prog = st.progress(0)
            for l_idx, l_name in enumerate(vip_leagues):
                e_path, o_key = league_map[l_name]
                matches = fetch_espn_scoreboard(e_path)
                o_data = fetch_real_odds(odds_api_key, o_key)
                dc_m = None
                if l_name in FOOTBALL_DATA_URLS:
                    df_l = fetch_football_data(l_name)
                    if not df_l.empty:
                        dc_m = fit_dixon_coles(df_l)

                for m in matches:
                    if m["status"].lower() in ["ft", "full time", "final"]:
                        continue
                    r_odds = find_odds_for_match(o_data, m["home"], m["away"])
                    if not r_odds or "draw" not in r_odds:
                        continue

                    # Várható gólok (Dixon-Coles ha megvan, egyébként Win-Rate)
                    used_m = "WR"
                    if dc_m:
                        hk = next((t for t in dc_m["teams"] if t.lower()[:4] in m["home"].lower()), None)
                        ak = next((t for t in dc_m["teams"] if t.lower()[:4] in m["away"].lower()), None)
                        if hk and ak:
                            lh = np.exp(dc_m["att"][hk] + dc_m["def"][ak] + dc_m["home_adv"])
                            la = np.exp(dc_m["att"][ak] + dc_m["def"][hk])
                            used_m = "DC"
                        else:
                            hw, hl = m["home_rec"]
                            aw, al = m["away_rec"]
                            hr, ar = (hw + 2) / (hw + hl + 4), (aw + 2) / (aw + al + 4)
                            lh, la = max(1.15 + (hr - ar) * 1.4 + 0.25, 0.45), max(1.05 + (ar - hr) * 1.4, 0.35)
                    else:
                        hw, hl = m["home_rec"]
                        aw, al = m["away_rec"]
                        hr, ar = (hw + 2) / (hw + hl + 4), (aw + 2) / (aw + al + 4)
                        lh, la = max(1.15 + (hr - ar) * 1.4 + 0.25, 0.45), max(1.05 + (ar - hr) * 1.4, 0.35)

                    # Gyors analitikus Poisson mátrix (0-7 gól) a pontos 1X2 esélyekért
                    mat = np.outer(poisson.pmf(np.arange(8), lh), poisson.pmf(np.arange(8), la))
                    p_1 = float(np.sum(np.tril(mat, -1)) * 100)
                    p_x = float(np.sum(np.diag(mat)) * 100)
                    p_2 = float(np.sum(np.triu(mat, 1)) * 100)

                    # No-Vig piaci esélyek
                    fair_p = remove_vig([r_odds["home"], r_odds["draw"], r_odds["away"]])

                    options = [
                        ("Hazai (1)", p_1, r_odds["home"], fair_p[0] * 100),
                        ("Döntetlen (X)", p_x, r_odds["draw"], fair_p[1] * 100),
                        ("Vendég (2)", p_2, r_odds["away"], fair_p[2] * 100),
                    ]
                    # Meccsenként a legjobb +EV tippet nézzük
                    best_opt = max(options, key=lambda x: (x[1] / 100.0) * x[2])
                    opt_name, opt_prob, opt_odd, opt_novig = best_opt
                    ev = (opt_prob / 100.0) * opt_odd

                    if ev >= min_ev and 1.35 <= opt_odd <= 4.50:
                        units = calc_kelly_units(opt_prob, opt_odd)
                        edge_pct = (ev - 1.0) * 100.0
                        vip_picks.append({
                            "Liga": l_name,
                            "Meccs": m["label"],
                            "Tipp": opt_name,
                            "Odds": round(opt_odd, 2),
                            "Saját %": round(opt_prob, 1),
                            "No-Vig %": round(opt_novig, 1),
                            "Edge %": round(edge_pct, 1),
                            "Tét (Unit)": units,
                            "Modell": used_m,
                        })
                prog.progress((l_idx + 1) / max(len(vip_leagues), 1))

            if not vip_picks:
                st.warning(f"Jelenleg nincs olyan meccs, ami eléri a {min_ev:.2f}-s EV küszöböt. Próbáld 1.00-ra csökkenteni a Minimum EV-t!")
                st.session_state["vip_pack_prev"] = ""
            else:
                vip_picks.sort(key=lambda x: x["Edge %"], reverse=True)
                top_picks = vip_picks[:max_vip_picks]
                st.session_state["vip_pack_df"] = pd.DataFrame(top_picks)

                # Profi, fizetős VIP Discord üzenet formázása
                msg_lines = [
                    "💎 **I☆B☆M | VIP VALUE CSOMAG** 💎",
                    f"📅 *{datetime.now().strftime('%Y-%m-%d')} | Valós Odds & EV Elemzés*",
                    "━━━━━━━━━━━━━━━━━━━━━━",
                ]
                for idx, p in enumerate(top_picks, 1):
                    msg_lines.append(
                        f"**{idx}. [{p['Liga']}] {p['Meccs']}**\n"
                        f"🎯 Tipp: **`{p['Tipp']}`** @ **`{p['Odds']:.2f}`** | Tét: **`{p['Tét (Unit)']}u`**\n"
                        f"📊 Saját modell ({p['Modell']}): `{p['Saját %']:.1f}%` *(Piac No-Vig: `{p['No-Vig %']:.1f}%`)* | Edge: **`+{p['Edge %']:.1f}%`**"
                    )
                    msg_lines.append("┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄┄")
                msg_lines.append("⚠️ *Csak +EV (matematikai előnyös) tippek. Kövesd a tétmenedzsmentet (1u = bankroll 1-2%-a).*")
                st.session_state["vip_pack_prev"] = "\n".join(msg_lines)

    if st.session_state.get("vip_pack_prev"):
        st.write("#### 📋 Talált Value tippek:")
        if "vip_pack_df" in st.session_state:
            st.dataframe(st.session_state["vip_pack_df"], hide_index=True, use_container_width=True)
        vip_pack_text = st.text_area("VIP Csomag Discord előnézet:", height=260, key="vip_pack_prev")
        vc1, vc2 = st.columns(2)
        if vc1.button("💎 KÜLDÉS #vip-bets (PROFI CSOMAG)", type="primary", use_container_width=True):
            send_discord(vip_webhook, vip_pack_text, "vip-bets")
        if vc2.button("💾 Összes tipp mentése a tippnaplóba", use_container_width=True):
            for _, row in st.session_state["vip_pack_df"].iterrows():
                log_new_bet("Foci-VIP", row["Meccs"], row["Tipp"], row["Saját %"], row["Odds"])

    # Player special (megmaradt változatlanul)
    st.markdown("---")
    st.subheader("🔥 player special (anytime goal / SOT)")
    ps_c1, ps_c2, ps_c3 = st.columns([2, 1, 1])
    ps_player = ps_c1.text_input("player name", value="Lamine Yamal")
    ps_side = ps_c2.selectbox("team", ["home", "away"])
    ps_market = ps_c3.selectbox("market", ["anytime goal", "1+ shot on target", "2+ shots on target", "goal or assist"])
    ps_s1, ps_s2 = st.columns([2, 2])
    ps_share = ps_s1.slider("player share of team goals (%)", 10, 50, 28, 2)
    ps_news = ps_s2.slider("news / form / weak def boost", 0.7, 1.6, 1.0, 0.05)

    if st.button("⚡ generate player special", key="ps_gen_btn", use_container_width=True):
        base_xg = (st.session_state.foci_result["avg_hg"] if ps_side == "home" else st.session_state.foci_result["avg_ag"]) if st.session_state.foci_result else (1.65 if ps_side == "home" else 1.25)
        lam_pg = max(base_xg * (ps_share / 100.0) * ps_news, 0.08)
        rng = np.random.default_rng()
        mult = 1.0 if ps_market == "anytime goal" else (1.45 if ps_market == "goal or assist" else 2.6)
        thresh = 2 if ps_market == "2+ shots on target" else 1
        prob = float(np.clip(np.mean(rng.poisson(lam_pg * mult, 200_000) >= thresh) * 100, 5.0, 95.0))
        ps_msg = f"{BRAND_HEADER}\n:fire: PLAYER SPECIAL | {match_name} :fire:\n:soccer: {ps_player} - {ps_market}\n $$$ Becsült esély: {prob:.1f}% | $$$ Becsült odds: \\~\\~\\~ {100.0/prob:.2f} \\~\\~\\~\n{BRAND_FOOTER}"
        st.session_state.player_special_result = ps_msg
        st.session_state["ps_prev"] = ps_msg

    if st.session_state.player_special_result:
        ps_preview = st.text_area("player special text", height=130, key="ps_prev")
        ps_b1, ps_b2 = st.columns(2)
        if ps_b1.button("send special #free-bets", use_container_width=True):
            send_discord(free_webhook, ps_preview, "free-bets")
        if ps_b2.button("send special #vip-bets", use_container_width=True):
            send_discord(vip_webhook, ps_preview, "vip-bets")

# ================= NBA FÜL (ELO + KONTEXTUS) =================
with tab_nba:
    st.subheader("🏀 NBA Elo & Pontkülönbség-alapú szimulátor")
    nba_matches = fetch_espn_scoreboard("basketball/nba")
    auto_nba = None
    if nba_matches:
        nba_opts = [m["label"] + f" ({m['status']})" for m in nba_matches]
        auto_nba = nba_matches[st.selectbox("NBA matches:", range(len(nba_opts)), format_func=lambda i: nba_opts[i])]

    nc1, nc2 = st.columns(2)
    nba_home = nc1.text_input("home team", value=auto_nba["home"] if auto_nba else "Lakers")
    nba_away = nc2.text_input("away team", value=auto_nba["away"] if auto_nba else "Celtics")

    ec1, ec2, ec3 = st.columns(3)
    h_elo = ec1.number_input("Hazai Elo", 1200, 1900, 1540, 10)
    a_elo = ec2.number_input("Vendég Elo", 1200, 1900, 1510, 10)
    h_adv_nba = ec3.number_input("Hazai pálya előny (Elo)", 0, 150, 65, 5)

    with st.expander("⚙️ Hiányzók & Pihenőnapok (B2B)"):
        bc1, bc2 = st.columns(2)
        nba_h_inj = bc1.number_input("Hazai sztár hiányzó (-Elo)", 0, 200, 0, 10)
        nba_a_inj = bc2.number_input("Vendég sztár hiányzó (-Elo)", 0, 200, 0, 10)
        nba_h_b2b = bc1.checkbox("Hazai Back-to-Back (fáradt, -35 Elo)")
        nba_a_b2b = bc2.checkbox("Vendég Back-to-Back (fáradt, -35 Elo)")

    adj_h_elo = h_elo - nba_h_inj - (35 if nba_h_b2b else 0)
    adj_a_elo = a_elo - nba_a_inj - (35 if nba_a_b2b else 0)
    exp_margin = elo_to_spread(adj_h_elo, adj_a_elo, h_adv_nba, sport="nba")
    st.caption(f"Elo-alapú várható pontkülönbség (Hazai szemszög): **{exp_margin:+.1f} pont**")

    oc1, oc2, oc3 = st.columns(3)
    std_dev = oc1.number_input("Std dev (NBA ~11.5)", 8.0, 16.0, 11.5, 0.5)
    spread_line = oc2.number_input("Handicap line", -25.0, 25.0, -3.5, 0.5)
    total_line = oc3.number_input("Total points line", 180.0, 260.0, 224.5, 0.5)
    nba_o1 = st.number_input("Irodai odds (Hazai győzelem)", 1.01, 20.0, 1.85, 0.05, key="nba_o1")

    if st.button("🚀 1 000 000 NBA Simulation", type="primary"):
        rng = np.random.default_rng()
        sim_diff = rng.normal(exp_margin, std_dev, sim_count)
        sim_total = rng.normal(224.5, std_dev * 1.35, sim_count)
        home_win = float(np.mean(sim_diff > 0) * 100)
        cover_spread = float(np.mean(sim_diff > -spread_line) * 100)
        over_prob = float(np.mean(sim_total > total_line) * 100)

        nba_tips = [
            (f"{nba_home} win", home_win), (f"{nba_away} win", 100.0 - home_win),
            (f"{nba_home} ({spread_line:+.1f}) handicap", cover_spread), (f"{nba_away} ({-spread_line:+.1f}) handicap", 100.0 - cover_spread),
            (f"Total pts {total_line} OVERR", over_prob), (f"Total pts {total_line} UNDER", 100.0 - over_prob),
        ]
        nba_tips.sort(key=lambda x: x[1], reverse=True)
        match_str = f"{nba_home} vs {nba_away}"
        st.session_state.nba_result = {"match_name": match_str, "tips": nba_tips, "home_win": home_win, "o1": nba_o1}
        ft = pick_free_tip(nba_tips)
        if ft:
            st.session_state["nba_free_prev"] = format_free_msg(":basketball:", match_str, "Elo", ft[0], ft[1], ft[2])
        st.session_state["nba_vip_prev"] = format_vip_msg(":basketball:", match_str, "Elo", nba_tips, sim_count)

    if st.session_state.nba_result:
        nr = st.session_state.nba_result
        ev = (nr["home_win"] / 100.0) * nr["o1"]
        st.metric("Hazai EV (Esély × Odds)", f"{ev:.3f}", "VALUE!" if ev > 1.0 else "Nincs Value")
        if st.button("💾 NBA Tipp mentése a naplóba"):
            log_new_bet("NBA", nr["match_name"], f"{nba_home} win", nr["home_win"], nr["o1"])
        nba_free_preview = st.text_area("NBA Free preview", height=120, key="nba_free_prev")
        nba_vip_preview = st.text_area("NBA VIP preview", height=160, key="nba_vip_prev")
        nb1, nb2 = st.columns(2)
        if nb1.button(" send #free-bets", key="nba_free_btn", use_container_width=True):
            send_discord(free_webhook, nba_free_preview, "free-bets")
        if nb2.button("send #vip-bets", key="nba_vip_btn", use_container_width=True):
            send_discord(vip_webhook, nba_vip_preview, "vip-bets")

# ================= NFL FÜL (ELO + KEZDŐ IRÁNYÍTÓ) =================
with tab_nfl:
    st.subheader("🏈 NFL Elo & Kezdő Irányító (QB) szimulátor")
    nfl_matches = fetch_espn_scoreboard("football/nfl")
    auto_nfl = None
    if nfl_matches:
        nfl_opts = [m["label"] + f" ({m['status']})" for m in nfl_matches]
        auto_nfl = nfl_matches[st.selectbox("NFL matches:", range(len(nfl_opts)), format_func=lambda i: nfl_opts[i])]

    nfl_c1, nfl_c2 = st.columns(2)
    nfl_home = nfl_c1.text_input("home team (NFL)", value=auto_nfl["home"] if auto_nfl else "Chiefs")
    nfl_away = nfl_c2.text_input("away team (NFL)", value=auto_nfl["away"] if auto_nfl else "49ers")

    ne1, ne2, ne3 = st.columns(3)
    nfl_h_elo = ne1.number_input("Hazai Elo (NFL)", 1200, 1900, 1580, 10)
    nfl_a_elo = ne2.number_input("Vendég Elo (NFL)", 1200, 1900, 1550, 10)
    h_adv_nfl = ne3.number_input("Hazai pálya (Elo)", 0, 120, 55, 5)

    with st.expander("🏈 Kezdő irányító (QB) & Sérülések"):
        qc1, qc2 = st.columns(2)
        h_qb_out = qc1.checkbox("Hazai kezdő QB HIÁNYZIK (-105 Elo)")
        a_qb_out = qc2.checkbox("Vendég kezdő QB HIÁNYZIK (-105 Elo)")
        nfl_h_rest = qc1.number_input("Hazai pihenőnapok (NFL)", 3, 20, 7)
        nfl_a_rest = qc2.number_input("Vendég pihenőnapok (NFL)", 3, 20, 7)

    adj_nfl_h = nfl_h_elo - (105 if h_qb_out else 0) + (20 if nfl_h_rest >= 10 else 0)
    adj_nfl_a = nfl_a_elo - (105 if a_qb_out else 0) + (20 if nfl_a_rest >= 10 else 0)
    nfl_exp_margin = elo_to_spread(adj_nfl_h, adj_nfl_a, h_adv_nfl, sport="nfl")
    st.caption(f"Elo + QB várható pontkülönbség: **{nfl_exp_margin:+.1f} pont**")

    noc1, noc2, noc3 = st.columns(3)
    nfl_std = noc1.number_input("Std dev (NFL ~13.5)", 8.0, 18.0, 13.5, 0.5)
    nfl_spread = noc2.number_input("Handicap line (NFL)", -25.0, 25.0, -2.5, 0.5)
    nfl_total = noc3.number_input("Total pts line (NFL)", 25.0, 70.0, 44.5, 0.5)
    nfl_o1 = st.number_input("Irodai odds (Hazai győzelem NFL)", 1.01, 20.0, 1.80, 0.05)

    if st.button("🚀 1 000 000 NFL Simulation", type="primary"):
        rng = np.random.default_rng()
        sim_diff = rng.normal(nfl_exp_margin, nfl_std, sim_count)
        sim_total = rng.normal(nfl_total, nfl_std * 1.15, sim_count)
        home_win = float(np.mean(sim_diff > 0) * 100)
        cover_spread = float(np.mean(sim_diff > -nfl_spread) * 100)
        over_prob = float(np.mean(sim_total > nfl_total) * 100)

        nfl_tips = [
            (f"{nfl_home} win", home_win), (f"{nfl_away} win", 100.0 - home_win),
            (f"{nfl_home} ({nfl_spread:+.1f}) handicap", cover_spread), (f"{nfl_away} ({-nfl_spread:+.1f}) handicap", 100.0 - cover_spread),
            (f"Total pts {nfl_total} OVERR", over_prob), (f"Total pts {nfl_total} UNDER", 100.0 - over_prob),
        ]
        nfl_tips.sort(key=lambda x: x[1], reverse=True)
        nfl_match_str = f"{nfl_home} vs {nfl_away}"
        st.session_state.nfl_result = {"match_name": nfl_match_str, "tips": nfl_tips, "home_win": home_win, "o1": nfl_o1}
        ft = pick_free_tip(nfl_tips)
        if ft:
            st.session_state["nfl_free_prev"] = format_free_msg(":football:", nfl_match_str, "Elo+QB", ft[0], ft[1], ft[2])
        st.session_state["nfl_vip_prev"] = format_vip_msg(":football:", nfl_match_str, "Elo+QB", nfl_tips, sim_count)

    if st.session_state.nfl_result:
        nlr = st.session_state.nfl_result
        ev = (nlr["home_win"] / 100.0) * nlr["o1"]
        st.metric("Hazai EV (Esély × Odds)", f"{ev:.3f}", "VALUE!" if ev > 1.0 else "Nincs Value")
        if st.button("💾 NFL Tipp mentése a naplóba"):
            log_new_bet("NFL", nlr["match_name"], f"{nfl_home} win", nlr["home_win"], nlr["o1"])
        nfl_free_preview = st.text_area("NFL Free preview", height=120, key="nfl_free_prev")
        nfl_vip_preview = st.text_area("NFL VIP preview", height=160, key="nfl_vip_prev")
        nb1, nb2 = st.columns(2)
        if nb1.button(" send #free-bets", key="nfl_free_btn", use_container_width=True):
            send_discord(free_webhook, nfl_free_preview, "free-bets")
        if nb2.button("send #vip-bets", key="nfl_vip_btn", use_container_width=True):
            send_discord(vip_webhook, nfl_vip_preview, "vip-bets")
        if st.button("🏈 send #nfl", key="nfl_own_btn", use_container_width=True):
            send_discord(nfl_webhook, nfl_vip_preview, "nfl")

# ================= PARLAY KERESŐ FÜL =================
with tab_parlay:
    st.subheader("degen parlay finder")
    pc1, pc2, pc3 = st.columns(3)
    min_odds = pc1.number_input("minimum odds", 1.10, 50.0, 2.00, 0.10)
    max_odds = pc2.number_input("maximum odds", 1.20, 100.0, 4.00, 0.10)
    num_legs = pc3.slider("how many legs?", 2, 6, 3)
    selected_sports = st.multiselect(
        "which leagues?",
        ["Premier League", "La Liga", "Bundesliga", "Serie A", "Bajnokok Ligája", "NBA", "NFL"],
        default=["Premier League", "La Liga", "NBA"]
    )
    sport_paths = {
        "Premier League": "soccer/eng.1", "La Liga": "soccer/esp.1",
        "Bundesliga": "soccer/ger.1", "Serie A": "soccer/ita.1",
        "Bajnokok Ligája": "soccer/uefa.champions", "NBA": "basketball/nba", "NFL": "football/nfl",
    }
    if st.button(" find that parlay boy !", type="primary", use_container_width=True):
        rng = np.random.default_rng()
        pool = []
        for s_name in selected_sports:
            for m in fetch_espn_scoreboard(sport_paths[s_name]):
                hw, hl = m["home_rec"]
                aw, al = m["away_rec"]
                h_wp, a_wp = (hw + 2) / (hw + hl + 4), (aw + 2) / (aw + al + 4)
                if m["sport"] == "soccer":
                    sh = rng.poisson(max(1.15 + (h_wp - a_wp) * 1.4 + 0.25, 0.45), 50_000)
                    sa = rng.poisson(max(1.05 + (a_wp - h_wp) * 1.4, 0.35), 50_000)
                    cands = [("home or tie (1X)", float(np.mean(sh >= sa) * 100)), ("away or tie (X2)", float(np.mean(sh <= sa) * 100)), ("goals over 1.5", float(np.mean((sh + sa) > 1.5) * 100))]
                    emoji = ":soccer:"
                else:
                    diff = rng.normal((h_wp - a_wp) * (14.0 if m["sport"] == "nba" else 10.0) + 1.5, 11.5 if m["sport"] == "nba" else 13.5, 50_000)
                    cands = [(f"{m['home']} win", float(np.mean(diff > 0) * 100)), (f"{m['away']} win", float(np.mean(diff < 0) * 100))]
                    emoji = ":basketball:" if m["sport"] == "nba" else ":football:"
                cands.sort(key=lambda x: x[1], reverse=True)
                if 20.0 <= cands[0][1] <= 95.0:
                    pool.append({"match": m["label"], "tip": cands[0][0], "prob": cands[0][1], "odds": 100.0 / cands[0][1], "emoji": emoji})

        if len(pool) < num_legs:
            st.warning(f"Nincs elég aktív meccs ({len(pool)}) egy {num_legs}-as szelvényhez.")
        else:
            best_combo, best_p = None, -1.0
            for combo in itertools.combinations(pool[:16], num_legs):
                t_o = np.prod([l["odds"] for l in combo])
                t_p = np.prod([l["prob"] / 100.0 for l in combo])
                if min_odds <= t_o <= max_odds and t_p > best_p:
                    best_p, best_combo = t_p, (combo, float(t_o), float(t_p * 100.0))
            if best_combo:
                st.session_state.parlay_result = best_combo
                combo, t_o, t_p = best_combo
                p_lines = [BRAND_HEADER] + [f"{l['emoji']} {l['match']} | :dart: {l['tip']} (~{l['odds']:.2f})" for l in combo] + [f"all-probability: {t_p:.1f}% | ~ all-odds: {t_o:.2f}", BRAND_FOOTER]
                st.session_state["parlay_prev"] = "\n".join(p_lines)

    if st.session_state.parlay_result:
        parlay_preview = st.text_area("parlay text", height=180, key="parlay_prev")
        if st.button("parlay send #parlay", use_container_width=True):
            send_discord(parlay_webhook, parlay_preview, "parlay")

# ================= 3. VISSZATESZTELÉS FÜL =================
with tab_backtest:
    st.subheader("📈 Dixon-Coles Visszatesztelés (Brier-score & Kalibráció)")
    st.caption("Csak az adott meccs előtti múltbeli adatokat látja (nincs jövőbelátás).")
    bt_league = st.selectbox("Válassz bajnokságot:", list(FOOTBALL_DATA_URLS.keys()), key="bt_league")
    bt_test_n = st.slider("Hány legutóbbi meccset teszteljünk?", 10, 60, 25, 5)

    if st.button("▶️ Visszatesztelés futtatása", type="primary"):
        df_all = fetch_football_data(bt_league)
        if len(df_all) < bt_test_n + 40:
            st.error("Nincs elég historikus adat a visszateszteléshez.")
        else:
            split_idx = len(df_all) - bt_test_n
            preds, actuals = [], []
            prog = st.progress(0)
            for i in range(bt_test_n):
                train_df = df_all.iloc[:split_idx + i]
                test_row = df_all.iloc[split_idx + i]
                model = fit_dixon_coles(train_df)
                if model and test_row["HomeTeam"] in model["att"] and test_row["AwayTeam"] in model["att"]:
                    lh = np.exp(model["att"][test_row["HomeTeam"]] + model["def"][test_row["AwayTeam"]] + model["home_adv"])
                    la = np.exp(model["att"][test_row["AwayTeam"]] + model["def"][test_row["HomeTeam"]])
                    # Gyors analitikus mátrix a hazai győzelem esélyéhez
                    mat = np.outer(poisson.pmf(np.arange(8), lh), poisson.pmf(np.arange(8), la))
                    p_home = float(np.sum(np.tril(mat, -1)))
                    y_home = 1.0 if test_row["FTHG"] > test_row["FTAG"] else 0.0
                    preds.append(p_home)
                    actuals.append(y_home)
                prog.progress((i + 1) / bt_test_n)

            if preds:
                preds_arr, act_arr = np.array(preds), np.array(actuals)
                brier = float(np.mean((preds_arr - act_arr) ** 2))
                st.metric("Brier-score (kisebb = jobb, 0.25 = pénzfeldobás)", f"{brier:.4f}")

                # Kalibrációs tábla
                cal_df = pd.DataFrame({"Pred": preds_arr, "Actual": act_arr})
                cal_df["Sáv"] = pd.cut(cal_df["Pred"], bins=[0, 0.3, 0.5, 0.7, 1.0], labels=["0-30%", "30-50%", "50-70%", "70-100%"])
                summary = cal_df.groupby("Sáv", observed=False).agg(
                    Meccsek=("Actual", "count"),
                    Átlag_jóslat=("Pred", lambda x: f"{x.mean()*100:.1f}%" if len(x) else "-"),
                    Valós_találat=("Actual", lambda x: f"{x.mean()*100:.1f}%" if len(x) else "-")
                ).reset_index()
                st.write("#### Kalibráció (a 70%-ra mondott tippek valóban ~70%-ban jönnek-e be?)")
                st.dataframe(summary, hide_index=True, use_container_width=True)

# ================= 4. TIPPNAPLÓ & CLV FÜL =================
with tab_log:
    st.subheader("📒 Tippnapló & Closing Line Value (CLV)")
    df_log = load_bet_log()
    if df_log.empty:
        st.info("Még nincs elmentett tipp. A Foci / NBA / NFL fülön a 'Tipp mentése' gombbal tudsz naplózni.")
    else:
        edited = st.data_editor(
            df_log,
            num_rows="dynamic",
            use_container_width=True,
            column_config={
                "Eredmeny": st.column_config.SelectboxColumn("Eredmény", options=["Függőben", "Nyert", "Vesztett", "Void"])
            }
        )
        if st.button("💾 Változások mentése & CLV/Profit újraszámolása", type="primary"):
            for idx, row in edited.iterrows():
                o = float(row["Odds"]) if pd.notna(row["Odds"]) else 1.0
                z = float(row["Zaro_Odds"]) if pd.notna(row["Zaro_Odds"]) and float(row["Zaro_Odds"]) > 0 else o
                edited.at[idx, "CLV_%"] = round(((o / z) - 1.0) * 100.0, 2)
                if row["Eredmeny"] == "Nyert":
                    edited.at[idx, "Profit_1u"] = round(o - 1.0, 2)
                elif row["Eredmeny"] == "Vesztett":
                    edited.at[idx, "Profit_1u"] = -1.0
                else:
                    edited.at[idx, "Profit_1u"] = 0.0
            save_bet_log(edited)
            st.success("Napló frissítve!")
            st.rerun()

        settled = edited[edited["Eredmeny"].isin(["Nyert", "Vesztett"])]
        c1, c2, c3 = st.columns(3)
        c1.metric("Átlagos CLV (%)", f"{edited['CLV_%'].mean():+.2f}%")
        c2.metric("Összesített Profit (egység)", f"{settled['Profit_1u'].sum():+.2f} u")
        roi = (settled["Profit_1u"].sum() / len(settled) * 100.0) if len(settled) > 0 else 0.0
        c3.metric("ROI (%)", f"{roi:+.2f}%")
