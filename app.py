import streamlit as st
import streamlit.components.v1 as components
import numpy as np
import re
import requests

st.set_page_config(page_title="$$$IBM$$$", page_icon="📊", layout="wide")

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
            for i, c in enumerate(" $$ I☆B☆M $$  ")
        ) + """
    </div>
    """,
    unsafe_allow_html=True,
)
st.caption("1 000 000 Monte Carlo-szimuláció | Eredmenyek.com Parser | Discord Integráció")

# Oldalsáv - Discord Webhook
with st.sidebar:
    st.header("⚙️ Beállítások & Discord")
    discord_webhook = st.text_input(
        "Discord Webhook URL (opcionális)",
        type="password",
        help="Discord szerver -> Csatorna beállításai -> Integrációk -> Webhookok -> URL másolása"
    )
    sim_count = st.select_slider(
        "Szimulációk száma",
        options=[100_000, 500_000, 1_000_000],
        value=1_000_000
    )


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


tab_foci, tab_nba = st.tabs(["⚽ Futball (Pre-match & Élő)", "🏀 NBA (Legfixebb tippek)"])

# ================= FUTBALL FÜL =================
with tab_foci:
    col1, col2 = st.columns([1, 1])

    with col1:
        st.subheader("1. Meccs adatok & Eredmenyek.com beillesztés")
        match_name = st.text_input("Meccs neve", value="Hazai vs Vendég")
        minute = st.slider("Eltelt perc (0 = Meccs előtti / Pre-match)", 0, 89, 45)

        raw_paste = st.text_area(
            "Másold be az Eredmenyek.com statisztikáját (ha élőben nézed):",
            height=180,
            placeholder="Jelöld ki a statisztikákat az Eredmenyek.com-on (Ctrl+C) és illeszd be ide (Ctrl+V)..."
        )

        parsed = parse_eredmenyek(raw_paste) if raw_paste else None

        c_g1, c_g2 = st.columns(2)
        home_goals_now = c_g1.number_input("Hazai gólok most", 0, 15, 0)
        away_goals_now = c_g2.number_input("Vendég gólok most", 0, 15, 0)

        if parsed:
            st.success("Eredmenyek.com adatok felismerve!")
            st.json(parsed)

        with st.expander("Finomhangolás / Bíró szorzó"):
            ref_mult = st.slider("Bíró szigorúsága (1.0 = átlagos, 1.3 = nagyon szigorú)", 0.7, 1.5, 1.0, 0.05)

    with col2:
        st.subheader("2. Szimuláció & Legfixebb Tippek")
        if st.button("🚀 1 000 000 Szimuláció Futtatása (Futball)", type="primary", use_container_width=True):
            rng = np.random.default_rng()

            # Hátralévő idő aránya
            if minute == 0:
                rem_ratio = 1.0
                lam_h_g, lam_a_g = 1.45, 1.15
                lam_c = 9.5
                lam_y = 4.2 * ref_mult
            else:
                played_ratio = max(minute / 90.0, 0.05)
                rem_ratio = (90.0 - minute) / 90.0
                if parsed:
                    # xG + tizenhatoson belüli nyomás (FIFA-szerű Attack rating)
                    lam_h_g = max((parsed["home_xg"] / played_ratio) * rem_ratio, 0.05)
                    lam_a_g = max((parsed["away_xg"] / played_ratio) * rem_ratio, 0.05)
                    lam_c = max(((parsed["home_corners"] + parsed["away_corners"]) / played_ratio) * rem_ratio, 0.5)
                    # Későbbi percekben feszültebb a meccs -> több lap
                    late_boost = 1.25 if minute >= 60 else 1.0
                    current_y = parsed["home_yellow"] + parsed["away_yellow"]
                    lam_y = max((current_y / played_ratio) * rem_ratio * ref_mult * late_boost, 0.5)
                else:
                    lam_h_g, lam_a_g = 1.3 * rem_ratio, 1.1 * rem_ratio
                    lam_c, lam_y = 9.5 * rem_ratio, 4.2 * rem_ratio * ref_mult

            # Monte Carlo futtatás
            sim_hg = home_goals_now + rng.poisson(lam_h_g, sim_count)
            sim_ag = away_goals_now + rng.poisson(lam_a_g, sim_count)
            sim_tot_g = sim_hg + sim_ag

            now_c = (parsed["home_corners"] + parsed["away_corners"]) if parsed else 0
            sim_tot_c = now_c + rng.poisson(lam_c, sim_count)

            now_y = (parsed["home_yellow"] + parsed["away_yellow"]) if parsed else 0
            sim_tot_y = now_y + rng.poisson(lam_y, sim_count)

            # Tippek gyűjtése és rendezése winrate alapján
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

            st.metric("Várható végeredmény (xG alapján)", f"{np.mean(sim_hg):.2f} - {np.mean(sim_ag):.2f}")
            m1, m2 = st.columns(2)
            m1.metric("Várható összes szöglet", f"{np.mean(sim_tot_c):.1f}")
            m2.metric("Várható sárga lapok", f"{np.mean(sim_tot_y):.1f}")

            st.write("### 🏆 Legfixebb tippek (becsült esély szerint):")
            report_lines = [f"**⚽ {match_name} ({minute}. perc) - {sim_count:,} szimuláció**"]
            for name, prob in tips[:5]:
                color = "🟢" if prob >= 75 else "🟡" if prob >= 60 else "⚪"
                st.write(f"{color} **{name}**: `{prob:.1f}%`")
                report_lines.append(f"{color} {name}: **{prob:.1f}%**")

            if st.button("📨 Küldés Discordra"):
                send_discord(discord_webhook, "\n".join(report_lines))

# ================= NBA FÜL =================
with tab_nba:
    st.subheader("🏀 NBA Végeredmény, Hendikep & Pontszám Szimulátor")
    nc1, nc2 = st.columns(2)
    nba_home = nc1.text_input("Hazai csapat", value="Lakers")
    nba_away = nc2.text_input("Vendég csapat", value="Celtics")

    col_a, col_b = st.columns(2)
    home_proj = col_a.number_input("Hazai várható pont (pl. Offensive/Defensive Rating alapján)", 80.0, 140.0, 114.5,
                                   0.5)
    away_proj = col_b.number_input("Vendég várható pont", 80.0, 140.0, 111.0, 0.5)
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
        st.write(f"• **{nba_home} győzelem**: `{home_win:.1f}%` | **{nba_away} győzelem**: `{100 - home_win:.1f}%`")
        st.write(f"• **{nba_home} ({spread_line:+.1f}) hendikep**: `{cover_spread:.1f}%`")
        st.write(f"• **Összpontszám {total_line} FELETT**: `{over_prob:.1f}%` | **ALATT**: `{100 - over_prob:.1f}%`")