import streamlit as st
import streamlit.components.v1 as components
import numpy as np
import requests
import itertools

APP_NAME = " $$ I☆B☆M $$  "
BRAND_HEADER = "------ $ $ $ InternetBettingMoney $ $ $ ------"
BRAND_FOOTER = "-----------------------------------------------."

DEFAULT_VIP_WEBHOOK = "https://discord.com/api/webhooks/1586157783743733912/lrNl6D5QfQb4RLSu7m9mmGt4ASayWhdOyBZcQWRw2LMayKg4BfL_R9f0xS-59rOnGYpT"
DEFAULT_FREE_WEBHOOK = ""  # Ide másold be a #free-bets csatorna webhookját!

st.set_page_config(page_title=APP_NAME.strip(), page_icon="📊", layout="wide")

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
    st.markdown("### 🔒 Belépés szükséges")
    st.caption("A visszaélések elkerülése érdekében add meg a jelszót.")
    col_l1, _ = st.columns([1, 2])
    with col_l1:
        pwd_input = st.text_input("Jelszó", type="password", placeholder="Írd be a jelszót...")
        if st.button("🔓 Belépés", type="primary", use_container_width=True):
            if pwd_input == APP_PASSWORD:
                st.session_state.authenticated = True
                st.rerun()
            else:
                st.error("❌ Hibás jelszó!")
    st.stop()

st.caption(f"{APP_NAME.strip()} | 1 000 000 Monte Carlo-szimuláció | Auto Research | Free & VIP Discord Bot")

# Session state inicializálása
for key in ["foci_result", "nba_result", "parlay_result"]:
    if key not in st.session_state:
        st.session_state[key] = None

# Oldalsáv - Külön VIP & Free Discord Webhook
with st.sidebar:
    st.header("⚙️ Beállítások & Discord")
    vip_webhook = st.text_input(
        "💰 VIP-BETS Webhook URL",
        value=get_secret("VIP_WEBHOOK", DEFAULT_VIP_WEBHOOK),
        type="password",
        help="#vip-bets csatorna -> Fogaskerék -> Integrációk -> Webhookok"
    )
    free_webhook = st.text_input(
        "💵 FREE-BETS Webhook URL",
        value=get_secret("FREE_WEBHOOK", DEFAULT_FREE_WEBHOOK),
        type="password",
        help="#free-bets csatorna -> Fogaskerék -> Integrációk -> Webhookok"
    )
    sim_count = st.select_slider(
        "Szimulációk száma",
        options=[100_000, 500_000, 1_000_000],
        value=1_000_000
    )
    if st.button("🚪 Kijelentkezés", use_container_width=True):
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
                "sport": "nba" if "nba" in sport_path else "soccer",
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

    if res := get_pair("Várható gólok (xG)", is_float=True):
        stats["home_xg"], stats["away_xg"] = res
    if res := get_pair("Szögletek"):
        stats["home_corners"], stats["away_corners"] = res
    if res := get_pair("Sárga lapok"):
        stats["home_yellow"], stats["away_yellow"] = res
    if res := get_pair("Szabálytalanságok"):
        stats["home_fouls"], stats["away_fouls"] = res
    if res := get_pair("Tizenhatoson belüli lövések"):
        stats["home_shots_box"], stats["away_shots_box"] = res
    if res := get_pair("Labdabirtoklás"):
        stats["home_poss"], stats["away_poss"] = res

    return stats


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
    return (
        f"{BRAND_HEADER}\n"
        f"{sport_emoji} {match_name} ({mode_txt}) {sport_emoji}\n"
        f":dart: Tipp: {tip_name} :dart:\n"
        f":bar_chart: Becsült esély: {prob:.1f}% | ~ Becsült odds: {odds:.2f} :bar_chart:\n"
        f"{BRAND_FOOTER}"
    )


def format_vip_msg(sport_emoji, match_name, mode_txt, tips, sim_n):
    lines = [
        BRAND_HEADER,
        f"{sport_emoji} {match_name} ({mode_txt}) | {sim_n:,} szim. {sport_emoji}",
    ]
    for name, prob in tips[:5]:
        odds = 100.0 / max(prob, 1.0)
        lines.append(f":dart: {name} | {prob:.1f}% | ~ {odds:.2f} odds :bar_chart:")
    lines.append(BRAND_FOOTER)
    return "\n".join(lines)


def send_discord(webhook_url, message, label=""):
    if not webhook_url:
        st.warning(f"Előbb add meg a(z) {label} Webhook URL-t a bal oldali menüben!")
        return
    try:
        r = requests.post(webhook_url, json={"content": message}, timeout=10)
        if r.status_code in [200, 204]:
            st.success(f"✅ Sikeresen elküldve a(z) {label} csatornára!")
        else:
            st.error(f"Hiba a küldésnél: {r.status_code} – {r.text}")
    except Exception as e:
        st.error(f"Hálózati hiba a Discord küldésnél: {e}")


tab_foci, tab_nba, tab_parlay = st.tabs([
    "⚽ Futball (Auto & Élő)",
    "🏀 NBA (Auto & Legfixebb)",
    "🎲 Parlay Kereső"
])

# ================= FUTBALL FÜL =================
with tab_foci:
    col1, col2 = st.columns([1, 1])

    with col1:
        st.subheader("1. Automatikus Research vagy Élő mód")
        league_map = {
            "Premier League": "soccer/eng.1",
            "La Liga": "soccer/esp.1",
            "Bundesliga": "soccer/ger.1",
            "Serie A": "soccer/ita.1",
            "Bajnokok Ligája": "soccer/uefa.champions",
        }
        selected_league = st.selectbox("Bajnokság (Auto Research)", list(league_map.keys()))
        soccer_matches = fetch_espn_scoreboard(league_map[selected_league])

        auto_match = None
        if soccer_matches:
            options = [m["label"] + f" ({m['status']})" for m in soccer_matches]
            chosen_idx = st.selectbox("Válassz meccset a listából:", range(len(options)), format_func=lambda i: options[i])
            auto_match = soccer_matches[chosen_idx]
            st.info(
                f"**{auto_match['home']}** mérleg: `{auto_match['home_rec'][0]}-{auto_match['home_rec'][1]}` | "
                f"**{auto_match['away']}** mérleg: `{auto_match['away_rec'][0]}-{auto_match['away_rec'][1]}`"
            )
        else:
            st.caption("Jelenleg nincs aktív meccs ebben a ligában a napi listán, használhatod kézzel is alább.")

        match_name = st.text_input("Meccs neve", value=auto_match["label"] if auto_match else "Hazai vs Vendég")
        live_mode = st.toggle("Élő mód (Eredmenyek.com stat beillesztése)")

        minute = 0
        raw_paste = ""
        parsed = None
        home_goals_now = auto_match["home_score"] if auto_match else 0
        away_goals_now = auto_match["away_score"] if auto_match else 0

        if live_mode:
            minute = st.slider("Eltelt perc", 1, 89, 45)
            raw_paste = st.text_area(
                "Másold be az Eredmenyek.com statisztikáját:",
                height=160,
                placeholder="Ctrl+C -> Ctrl+V az Eredmenyek.com-ról..."
            )
            parsed = parse_eredmenyek(raw_paste) if raw_paste else None
            c_g1, c_g2 = st.columns(2)
            home_goals_now = c_g1.number_input("Hazai gólok most", 0, 15, home_goals_now)
            away_goals_now = c_g2.number_input("Vendég gólok most", 0, 15, away_goals_now)
            if parsed:
                st.success("Eredmenyek.com adatok felismerve!")
                st.json(parsed)

        with st.expander("Finomhangolás / Bíró szorzó"):
            ref_mult = st.slider("Bíró szigorúsága (1.0 = átlagos, 1.3 = nagyon szigorú)", 0.7, 1.5, 1.0, 0.05)

    with col2:
        st.subheader("2. Szimuláció & Preview")
        if st.button("🚀 1 000 000 Szimuláció Futtatása (Futball)", type="primary", use_container_width=True):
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
                ("Hazai győzelem (1)", float(np.mean(sim_hg > sim_ag) * 100)),
                ("Döntetlen (X)", float(np.mean(sim_hg == sim_ag) * 100)),
                ("Vendég győzelem (2)", float(np.mean(sim_hg < sim_ag) * 100)),
                ("Hazai vagy Döntetlen (1X)", float(np.mean(sim_hg >= sim_ag) * 100)),
                ("Vendég vagy Döntetlen (X2)", float(np.mean(sim_hg <= sim_ag) * 100)),
                (f"Gólok {np.floor(np.mean(sim_tot_g)) + 0.5:.1f} FELETT",
                 float(np.mean(sim_tot_g > np.floor(np.mean(sim_tot_g)) + 0.5) * 100)),
                (f"Gólok {np.floor(np.mean(sim_tot_g)) + 1.5:.1f} ALATT",
                 float(np.mean(sim_tot_g < np.floor(np.mean(sim_tot_g)) + 1.5) * 100)),
                (f"Szögletek {np.floor(np.mean(sim_tot_c)) - 0.5:.1f} FELETT",
                 float(np.mean(sim_tot_c > np.floor(np.mean(sim_tot_c)) - 0.5) * 100)),
                (f"Sárga lapok {np.floor(np.mean(sim_tot_y)) - 0.5:.1f} FELETT",
                 float(np.mean(sim_tot_y > np.floor(np.mean(sim_tot_y)) - 0.5) * 100)),
            ]
            tips.sort(key=lambda x: x[1], reverse=True)

            st.session_state.foci_result = {
                "match_name": match_name,
                "mode_txt": f"{minute}. perc" if live_mode else "Pre-match Auto Research",
                "avg_hg": float(np.mean(sim_hg)),
                "avg_ag": float(np.mean(sim_ag)),
                "avg_c": float(np.mean(sim_tot_c)),
                "avg_y": float(np.mean(sim_tot_y)),
                "tips": tips,
                "sim_count": sim_count,
            }

        # Előnézet (Preview) dobozok
        foci_free_preview = ""
        foci_vip_preview = ""
        if st.session_state.foci_result:
            res = st.session_state.foci_result
            st.metric("Várható végeredmény", f"{res['avg_hg']:.2f} - {res['avg_ag']:.2f}")
            m1, m2 = st.columns(2)
            m1.metric("Várható összes szöglet", f"{res['avg_c']:.1f}")
            m2.metric("Várható sárga lapok", f"{res['avg_y']:.1f}")

            ft = pick_free_tip(res["tips"])
            if ft:
                f_name, f_prob, f_odds = ft
                foci_free_preview = format_free_msg(":soccer:", res["match_name"], res["mode_txt"], f_name, f_prob, f_odds)
            foci_vip_preview = format_vip_msg(":soccer:", res["match_name"], res["mode_txt"], res["tips"], res["sim_count"])

            st.write("#### 👀 Előnézet (Free-bets):")
            foci_free_preview = st.text_area("Free üzenet előnézet", value=foci_free_preview, height=130, key="foci_free_prev")
            st.write("#### 👀 Előnézet (VIP-bets):")
            foci_vip_preview = st.text_area("VIP üzenet előnézet", value=foci_vip_preview, height=175, key="foci_vip_prev")

        # Permanens Discord gombok
        b1, b2 = st.columns(2)
        if b1.button("🆓 Küldés #free-bets", key="foci_free_btn", use_container_width=True):
            if not foci_free_preview:
                st.warning("Előbb futtass egy futball szimulációt!")
            else:
                send_discord(free_webhook, foci_free_preview, label="free-bets")

        if b2.button("👑 Küldés #vip-bets", key="foci_vip_btn", use_container_width=True):
            if not foci_vip_preview:
                st.warning("Előbb futtass egy futball szimulációt!")
            else:
                send_discord(vip_webhook, foci_vip_preview, label="vip-bets")

# ================= NBA FÜL =================
with tab_nba:
    st.subheader("🏀 NBA Végeredmény, Hendikep & Pontszám Szimulátor")
    nba_matches = fetch_espn_scoreboard("basketball/nba")

    auto_nba = None
    default_h_proj, default_a_proj = 114.5, 111.0
    if nba_matches:
        nba_opts = [m["label"] + f" ({m['status']})" for m in nba_matches]
        nba_idx = st.selectbox("Napi NBA meccsek (Auto Research):", range(len(nba_opts)), format_func=lambda i: nba_opts[i])
        auto_nba = nba_matches[nba_idx]
        hw, hl = auto_nba["home_rec"]
        aw, al = auto_nba["away_rec"]
        h_wp = (hw + 2) / (hw + hl + 4)
        a_wp = (aw + 2) / (aw + al + 4)
        default_h_proj = round(113.0 + (h_wp - a_wp) * 14.0 + 1.5, 1)
        default_a_proj = round(113.0 + (a_wp - h_wp) * 14.0 - 1.0, 1)
        st.info(f"Automatikus forma: **{auto_nba['home']}** `{hw}-{hl}` | **{auto_nba['away']}** `{aw}-{al}`")

    nc1, nc2 = st.columns(2)
    nba_home = nc1.text_input("Hazai csapat", value=auto_nba["home"] if auto_nba else "Lakers")
    nba_away = nc2.text_input("Vendég csapat", value=auto_nba["away"] if auto_nba else "Celtics")

    col_a, col_b = st.columns(2)
    home_proj = col_a.number_input("Hazai várható pont", 80.0, 145.0, float(default_h_proj), 0.5)
    away_proj = col_b.number_input("Vendég várható pont", 80.0, 145.0, float(default_a_proj), 0.5)
    std_dev = st.slider("Meccs szórás (NBA átlag ~11.5 pont)", 8.0, 16.0, 11.5, 0.5)

    spread_line = st.number_input("Hendikep vonal (Hazai szempontból, pl. -4.5)", -25.0, 25.0, -3.5, 0.5)
    total_line = st.number_input("Összpontszám vonal (Over/Under)", 180.0, 260.0, 224.5, 0.5)

    if st.button("🚀 1 000 000 NBA Szimuláció", type="primary"):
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
            (f"{nba_home} győzelem", home_win),
            (f"{nba_away} győzelem", away_win),
            (f"{nba_home} ({spread_line:+.1f}) hendikep", cover_spread),
            (f"{nba_away} ({-spread_line:+.1f}) hendikep", away_spread),
            (f"Összpontszám {total_line} FELETT", over_prob),
            (f"Összpontszám {total_line} ALATT", under_prob),
        ]
        nba_tips.sort(key=lambda x: x[1], reverse=True)

        st.session_state.nba_result = {
            "match_name": f"{nba_home} vs {nba_away}",
            "tips": nba_tips,
            "sim_count": sim_count,
        }

    nba_free_preview = ""
    nba_vip_preview = ""
    if st.session_state.nba_result:
        res = st.session_state.nba_result
        ft = pick_free_tip(res["tips"])
        if ft:
            f_name, f_prob, f_odds = ft
            nba_free_preview = format_free_msg(":basketball:", res["match_name"], "Pre-match Auto Research", f_name, f_prob, f_odds)
        nba_vip_preview = format_vip_msg(":basketball:", res["match_name"], "Pre-match Auto Research", res["tips"], res["sim_count"])

        st.write("#### 👀 Előnézet (Free-bets):")
        nba_free_preview = st.text_area("NBA Free előnézet", value=nba_free_preview, height=130, key="nba_free_prev")
        st.write("#### 👀 Előnézet (VIP-bets):")
        nba_vip_preview = st.text_area("NBA VIP előnézet", value=nba_vip_preview, height=175, key="nba_vip_prev")

    nb1, nb2 = st.columns(2)
    if nb1.button("🆓 Küldés #free-bets", key="nba_free_btn", use_container_width=True):
        if not nba_free_preview:
            st.warning("Előbb futtass egy NBA szimulációt!")
        else:
            send_discord(free_webhook, nba_free_preview, label="free-bets")

    if nb2.button("👑 Küldés #vip-bets", key="nba_vip_btn", use_container_width=True):
        if not nba_vip_preview:
            st.warning("Előbb futtass egy NBA szimulációt!")
        else:
            send_discord(vip_webhook, nba_vip_preview, label="vip-bets")

# ================= PARLAY KERESŐ FÜL =================
with tab_parlay:
    st.subheader("🎲 Automatikus Parlay (Kötés) Kereső")
    st.caption("Megkeresi a legjobb kombinációt a megadott odds tartományban az aktuális Futball & NBA meccsek közül.")

    pc1, pc2, pc3 = st.columns(3)
    min_odds = pc1.number_input("Minimum össz-odds", 1.10, 50.0, 2.00, 0.10)
    max_odds = pc2.number_input("Maximum össz-odds", 1.20, 100.0, 4.00, 0.10)
    num_legs = pc3.slider("Hány leges (kötésű) parlay?", 2, 6, 3)

    selected_sports = st.multiselect(
        "Milyen ligákból válogasson?",
        ["Premier League", "La Liga", "Bundesliga", "Serie A", "Bajnokok Ligája", "NBA"],
        default=["Premier League", "La Liga", "NBA"]
    )

    sport_paths = {
        "Premier League": "soccer/eng.1",
        "La Liga": "soccer/esp.1",
        "Bundesliga": "soccer/ger.1",
        "Serie A": "soccer/ita.1",
        "Bajnokok Ligája": "soccer/uefa.champions",
        "NBA": "basketball/nba",
    }

    if st.button("🔍 Legjobb Parlay Keresése", type="primary", use_container_width=True):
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
                        ("Hazai vagy Döntetlen (1X)", float(np.mean(sh >= sa) * 100)),
                        ("Vendég vagy Döntetlen (X2)", float(np.mean(sh <= sa) * 100)),
                        ("Hazai győzelem (1)", float(np.mean(sh > sa) * 100)),
                        ("Gólok 1.5 FELETT", float(np.mean((sh + sa) > 1.5) * 100)),
                        ("Gólok 3.5 ALATT", float(np.mean((sh + sa) < 3.5) * 100)),
                    ]
                    emoji = ":soccer:"
                else:
                    hp = 113.0 + (h_wp - a_wp) * 14.0 + 1.5
                    ap = 113.0 + (a_wp - h_wp) * 14.0 - 1.0
                    diff = rng.normal(hp - ap, 11.5, 50_000)
                    candidates = [
                        (f"{m['home']} győzelem", float(np.mean(diff > 0) * 100)),
                        (f"{m['away']} győzelem", float(np.mean(diff < 0) * 100)),
                    ]
                    emoji = ":basketball:"

                # Meccsenként a legbiztosabb 1 tippet tesszük be a kalapba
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
            st.warning(f"Nincs elég aktív meccs ({len(pool)} db) egy {num_legs} leges parlay-hoz. Jelölj be több ligát!")
            st.session_state.parlay_result = None
        else:
            # Kombinációk keresése a megadott odds sávban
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
            else:
                st.warning("Nem találtam pontosan ilyen odds sávba eső kombinációt. Tágítsd a Min/Max odds értékeket!")
                st.session_state.parlay_result = None

    parlay_preview = ""
    if st.session_state.parlay_result:
        combo, total_odds, total_prob = st.session_state.parlay_result
        p_lines = [BRAND_HEADER]
        for leg in combo:
            p_lines.append(
                f"{leg['emoji']} {leg['match']} {leg['emoji']} | :dart: {leg['tip']} (~{leg['odds']:.2f}) :dart:"
            )
        p_lines.append(
            f":bar_chart: Össz-esély: {total_prob:.1f}% | ~ Össz-odds: {total_odds:.2f} :bar_chart:"
        )
        p_lines.append(BRAND_FOOTER)
        parlay_preview = "\n".join(p_lines)

        st.write("#### 👀 Parlay Előnézet:")
        parlay_preview = st.text_area("Parlay üzenet", value=parlay_preview, height=190, key="parlay_prev")

    pb1, pb2 = st.columns(2)
    if pb1.button("🆓 Parlay küldés #free-bets", key="parlay_free_btn", use_container_width=True):
        if not parlay_preview:
            st.warning("Előbb keress egy parlay-t!")
        else:
            send_discord(free_webhook, parlay_preview, label="free-bets")

    if pb2.button("👑 Parlay küldés #vip-bets", key="parlay_vip_btn", use_container_width=True):
        if not parlay_preview:
            st.warning("Előbb keress egy parlay-t!")
        else:
            send_discord(vip_webhook, parlay_preview, label="vip-bets")
