import streamlit as st
import streamlit.components.v1 as components
import numpy as np
import requests

APP_NAME = " $$ I☆B☆M $$  "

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

# Hullámzó főcím az oldalon belül
st.markdown(
    """
    <style>
    @keyframes wave {
        0%, 100% { transform: translateY(0); }
        50% { transform: translateY(-8px); }
    }
    .wavy-title span {
        display: inline-block;
        font-size: 2.3rem;
        font-weight: 700;
        animation: wave 1.4s ease-in-out infinite;
    }
    </style>
    <div class="wavy-title">
        """ + "".join(
            f'<span style="animation-delay:{i*0.06:.2f}s">{("&nbsp;" if c == " " else c)}</span>'
            for i, c in enumerate(APP_NAME)
        ) + """
    </div>
    """,
    unsafe_allow_html=True,
)
st.caption(f"{APP_NAME.strip()} | 1 000 000 Monte Carlo-szimuláció | Auto Research | Discord Integráció")

# Oldalsáv - Discord Webhook
with st.sidebar:
    st.header("⚙️ Beállítások & Discord")
    default_webhook = st.secrets.get("DISCORD_WEBHOOK", "") if hasattr(st, "secrets") else ""
    discord_webhook = st.text_input(
        "Discord Webhook URL (opcionális)",
        value=default_webhook,
        type="password",
        help="Discord szerver -> Csatorna beállításai -> Integrációk -> Webhookok -> URL másolása"
    )
    sim_count = st.select_slider(
        "Szimulációk száma",
        options=[100_000, 500_000, 1_000_000],
        value=1_000_000
    )


# ================= AUTO RESEARCH (ESPN API) =================
@st.cache_data(ttl=600)
def fetch_espn_scoreboard(sport_path):
    """Ingyenes napi meccslista és csapat-statisztikák lekérése ESPN-ről."""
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
                        w = int(parts[0])
                        l = int(parts[-1])
                        return w, l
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
            })
        return matches
    except Exception:
        return []


def parse_eredmenyek(text):
    """Kinyeri a legfontosabb statisztikákat az Eredmenyek.com másolt szövegéből."""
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
                    if is_float:
                        return float(prev_val), float(next_val)
                    return int(float(prev_val)), int(float(next_val))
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


def send_discord(webhook_url, message):
    if not webhook_url:
        st.warning("Előbb add meg a Discord Webhook URL-t a bal oldali menüben!")
        return
    r = requests.post(webhook_url, json={"content": message})
    if r.status_code in [200, 204]:
        st.success("✅ Sikeresen elküldve a Discord szerveredre!")
    else:
        st.error(f"Hiba a küldésnél: {r.status_code}")


tab_foci, tab_nba = st.tabs(["⚽ Futball (Auto Research & Élő)", "🏀 NBA (Auto Research & Legfixebb)"])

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
        st.subheader("2. Szimuláció & Legfixebb Tippek")
        if st.button("🚀 1 000 000 Szimuláció Futtatása (Futball)", type="primary", use_container_width=True):
            rng = np.random.default_rng()

            if not live_mode or minute == 0:
                # Auto Research alapú becslés a csapatok győzelmi arányából
                if auto_match:
                    hw, hl = auto_match["home_rec"]
                    aw, al = auto_match["away_rec"]
                    h_rate = (hw + 2) / (hw + hl + 4)
                    a_rate = (aw + 2) / (aw + al + 4)
                    lam_h_g = max(1.15 + (h_rate - a_rate) * 1.4 + 0.25, 0.45)  # +0.25 hazai pálya
                    lam_a_g = max(1.05 + (a_rate - h_rate) * 1.4, 0.35)
                else:
                    lam_h_g, lam_a_g = 1.45, 1.15
                lam_c = 9.5
                lam_y = 4.2 * ref_mult
                home_goals_now, away_goals_now = 0, 0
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

            sim_hg = home_goals_now + rng.poisson(lam_h_g, sim_count)
            sim_ag = away_goals_now + rng.poisson(lam_a_g, sim_count)
            sim_tot_g = sim_hg + sim_ag

            now_c = (parsed["home_corners"] + parsed["away_corners"]) if parsed else 0
            sim_tot_c = now_c + rng.poisson(lam_c, sim_count)

            now_y = (parsed["home_yellow"] + parsed["away_yellow"]) if parsed else 0
            sim_tot_y = now_y + rng.poisson(lam_y, sim_count)

            tips = [
                ("Hazai győzelem (1)", np.mean(sim_hg > sim_ag) * 100),
                ("Döntetlen (X)", np.mean(sim_hg == sim_ag) * 100),
                ("Vendég győzelem (2)", np.mean(sim_hg < sim_ag) * 100),
                ("Hazai vagy Döntetlen (1X)", np.mean(sim_hg >= sim_ag) * 100),
                ("Vendég vagy Döntetlen (X2)", np.mean(sim_hg <= sim_ag) * 100),
                (f"Gólok {np.floor(np.mean(sim_tot_g)) + 0.5:.1f} FELETT",
                 np.mean(sim_tot_g > np.floor(np.mean(sim_tot_g)) + 0.5) * 100),
                (f"Gólok {np.floor(np.mean(sim_tot_g)) + 1.5:.1f} ALATT",
                 np.mean(sim_tot_g < np.floor(np.mean(sim_tot_g)) + 1.5) * 100),
                (f"Szögletek {np.floor(np.mean(sim_tot_c)) - 0.5:.1f} FELETT",
                 np.mean(sim_tot_c > np.floor(np.mean(sim_tot_c)) - 0.5) * 100),
                (f"Sárga lapok {np.floor(np.mean(sim_tot_y)) - 0.5:.1f} FELETT",
                 np.mean(sim_tot_y > np.floor(np.mean(sim_tot_y)) - 0.5) * 100),
            ]
            tips.sort(key=lambda x: x[1], reverse=True)

            st.metric("Várható végeredmény", f"{np.mean(sim_hg):.2f} - {np.mean(sim_ag):.2f}")
            m1, m2 = st.columns(2)
            m1.metric("Várható összes szöglet", f"{np.mean(sim_tot_c):.1f}")
            m2.metric("Várható sárga lapok", f"{np.mean(sim_tot_y):.1f}")

            st.write("### 🏆 Legfixebb tippek (becsült esély szerint):")
            mode_txt = f"{minute}. perc" if live_mode else "Pre-match Auto Research"
            report_lines = [f"**{APP_NAME.strip()} | ⚽ {match_name} ({mode_txt}) - {sim_count:,} szim.**"]
            for name, prob in tips[:5]:
                color = "🟢" if prob >= 75 else "🟡" if prob >= 60 else "⚪"
                st.write(f"{color} **{name}**: `{prob:.1f}%`")
                report_lines.append(f"{color} {name}: **{prob:.1f}%**")

            if st.button("📨 Küldés Discordra", key="send_foci"):
                send_discord(discord_webhook, "\n".join(report_lines))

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
        # Forma alapú automatikus várható pontszám + hazai pálya előny (~2.5 pont)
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

        home_win = np.mean(sim_diff > 0) * 100
        cover_spread = np.mean(sim_diff > -spread_line) * 100
        over_prob = np.mean(sim_total > total_line) * 100

        st.write("### 🏆 NBA Eredmények:")
        nba_lines = [
            f"**{APP_NAME.strip()} | 🏀 {nba_home} vs {nba_away} ({sim_count:,} szim.)**",
            f"• **{nba_home} győzelem**: `{home_win:.1f}%` | **{nba_away} győzelem**: `{100 - home_win:.1f}%`",
            f"• **{nba_home} ({spread_line:+.1f}) hendikep**: `{cover_spread:.1f}%`",
            f"• **Összpontszám {total_line} FELETT**: `{over_prob:.1f}%` | **ALATT**: `{100 - over_prob:.1f}%`"
        ]
        for line in nba_lines[1:]:
            st.write(line)

        if st.button("📨 Küldés Discordra", key="send_nba"):
            send_discord(discord_webhook, "\n".join(nba_lines))
