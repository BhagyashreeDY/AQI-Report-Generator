"""
AQI Health Impact Generator
Air Quality Health Impact Report Generator
Hackathon PS-EN8 | CPCB Dataset | Gemini AI | Streamlit
"""

import streamlit as st
import os
import datetime

# ── Page config (MUST be first Streamlit call) ────────────────────────────────
st.set_page_config(
    page_title="AQI Health Impact Generator",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Local imports ─────────────────────────────────────────────────────────────
from utils.data_processor import (
    load_and_clean_data,
    get_city_summary,
    get_state_summary,
    get_summary_stats,
    get_health_impact,
)
from utils.charts import (
    aqi_gauge,
    category_distribution_pie,
    top_cities_bar,
    state_heatmap,
    aqi_histogram,
    category_count_bar,
)
from utils.gemini_advisor import generate_advisory, generate_clinical_report_text, get_fallback_advisory
from utils.report_generator import generate_docx_report
from utils.localization import to_kannada_city, to_kannada_state, to_kannada_category
from utils.ui_components import (
    inject_global_styles,
    render_sidebar_toggle,
    render_sidebar_menu_button,
    render_metric_card,
    render_aqi_badge,
    render_aqi_legend,
    render_advisory_cards,
    render_kannada_advisory_cards,
    render_risk_summary_cards,
    cache_advisory,
    has_gemini_advisory,
    sync_advisory_on_city_change,
    get_city_aqi_data,
    CAT_COLORS_HEX,
    GEMINI_FALLBACK_MSG,
    GEMINI_FALLBACK_MSG_KN,
)

inject_global_styles()
render_sidebar_toggle()


# ── Data Loading (cached) ─────────────────────────────────────────────────────
@st.cache_data
def load_data():
    data_path = os.path.join(os.path.dirname(__file__), "data", "aqi_data.xlsx")
    return load_and_clean_data(data_path)


# ── Session defaults (preserve filters across sidebar toggle) ─────────────────
if "sidebar_selected_state" not in st.session_state:
    st.session_state.sidebar_selected_state = "All States"


# ═══════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ═══════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("""
    <div style='text-align:center; padding: 0.5rem 0 1rem;'>
        <div style='font-size:2.5rem;'>🌿</div>
        <div style='font-size:1rem; font-weight:700; color:#7986CB; line-height:1.3;
             word-wrap:break-word; overflow-wrap:break-word;'>AQI Health Impact Generator</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    st.markdown("**🔑 Gemini API Key**")
    gemini_key = st.text_input(
        "Enter Gemini API Key",
        type="password",
        placeholder="AIza...",
        help="Free key from aistudio.google.com — paste here, then use Regenerate buttons in advisory tabs",
        label_visibility="collapsed",
        key="gemini_api_key",
    )
    if gemini_key:
        st.success("✅ API Key set")
    else:
        st.info(f"💡 {GEMINI_FALLBACK_MSG}")

    st.markdown("---")

    df = load_data()
    city_df = get_city_summary(df)
    state_df = get_state_summary(df)
    stats = get_summary_stats(df)

    states = sorted(df["State"].dropna().unique())
    selected_state = st.selectbox(
        "🗺️ Filter by State",
        ["All States"] + states,
        key="sidebar_selected_state",
    )

    if selected_state != "All States":
        state_df_filtered = df[df["State"] == selected_state]
        city_df_filtered = get_city_summary(state_df_filtered)
        cities = sorted(state_df_filtered["City"].dropna().unique())
    else:
        state_df_filtered = df
        city_df_filtered = city_df
        cities = sorted(df["City"].dropna().unique())

    if cities:
        if st.session_state.get("sidebar_selected_city") not in cities:
            st.session_state.sidebar_selected_city = cities[0]
        selected_city = st.selectbox(
            "🏙️ Select City for Advisory",
            cities,
            key="sidebar_selected_city",
        )
    else:
        selected_city = None
        st.warning("No cities available for the selected state.")

gemini_key = (gemini_key or st.session_state.get("gemini_api_key", "") or "").strip()


# ═══════════════════════════════════════════════════════════════════════════════
# MAIN CONTENT
# ═══════════════════════════════════════════════════════════════════════════════

render_sidebar_menu_button()

st.markdown("""
<div class="dashboard-header" style='padding: 0.5rem 0 1rem;'>
    <h1 style='color:#7986CB; margin:0; font-size:clamp(1.25rem, 2.5vw, 1.8rem);
        line-height:1.25; word-wrap:break-word; overflow-wrap:break-word;'>
        🌿 Air Quality Health Impact Report Generator
    </h1>
    <p style='color:#8b949e; margin:0.35rem 0 0; font-size:0.88rem; line-height:1.45;
        max-width:52rem; word-wrap:break-word; overflow-wrap:break-word;'>
        Converting AQI data into personalized health advisories for vulnerable populations.
    </p>
</div>
""", unsafe_allow_html=True)

c1, c2, c3, c4, c5 = st.columns(5)
for col, val, label, icon in [
    (c1, stats["total_stations"], "Total Stations", "🏭"),
    (c2, stats["stations_with_data"], "Reporting Stations", "✅"),
    (c3, stats["aqi_mean"], "National Mean AQI", "📊"),
    (c4, stats["states_covered"], "States Covered", "🗺️"),
    (c5, stats["cities_covered"], "Cities Monitored", "🏙️"),
]:
    with col:
        render_metric_card(label, val, icon)

st.markdown("---")

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🗺️ Overview",
    "🏙️ City Advisory",
    "🌐 Kannada Advisory",
    "🏥 Clinical Report",
    "📋 Zone Bulletin",
])


# ══════════════════════════════════════════
# TAB 1: Overview Dashboard
# ══════════════════════════════════════════
with tab1:
    st.markdown('<div class="section-header">National AQI Overview — 30 May 2026</div>', unsafe_allow_html=True)

    col_left, col_right = st.columns([1, 1])
    with col_left:
        st.plotly_chart(category_distribution_pie(df), use_container_width=True)
    with col_right:
        st.plotly_chart(category_count_bar(df), use_container_width=True)

    st.plotly_chart(state_heatmap(state_df), use_container_width=True)

    col_a, col_b = st.columns(2)
    with col_a:
        n_cities = min(20, len(city_df))
        st.plotly_chart(top_cities_bar(city_df, n=n_cities), use_container_width=True)
    with col_b:
        st.plotly_chart(aqi_histogram(df), use_container_width=True)

    st.markdown("---")
    ca, cb, cc = st.columns(3)
    with ca:
        st.markdown("**🔴 Most Polluted Station**")
        worst = df[df["Data_Available"] & df["AQI_numeric"].notna()].sort_values("AQI_numeric", ascending=False).iloc[0]
        cat_color = CAT_COLORS_HEX.get(worst["Category"], "#888")
        st.markdown(f"**{worst['Station_Clean']}**")
        st.markdown(f"{worst['City']}, {worst['State']}")
        st.markdown(
            f'<span class="aqi-badge" style="background:{cat_color};">'
            f'AQI {int(worst["AQI_numeric"])} — {worst["Category"]}</span>',
            unsafe_allow_html=True,
        )
    with cb:
        st.markdown("**🟢 Cleanest Station**")
        best = df[df["Data_Available"] & df["AQI_numeric"].notna()].sort_values("AQI_numeric").iloc[0]
        st.markdown(f"**{best['Station_Clean']}**")
        st.markdown(f"{best['City']}, {best['State']}")
        st.markdown(
            f'<span class="aqi-badge" style="background:#00c853;">'
            f'AQI {int(best["AQI_numeric"])} — {best["Category"]}</span>',
            unsafe_allow_html=True,
        )
    with cc:
        st.markdown("**⚠️ Data Coverage**")
        pct = round(stats["stations_with_data"] / stats["total_stations"] * 100, 1)
        st.metric("Reporting Rate", f"{pct}%", f"{stats['stations_no_data']} stations no data")

    st.markdown('<div class="section-header">Station-wise Data Table</div>', unsafe_allow_html=True)
    display_df = state_df_filtered[
        state_df_filtered["Data_Available"] & state_df_filtered["AQI_numeric"].notna()
    ].copy()
    display_df = display_df[["State", "City", "Station_Clean", "AQI_numeric", "Category"]].rename(
        columns={"Station_Clean": "Station", "AQI_numeric": "AQI"}
    ).sort_values("AQI", ascending=False).reset_index(drop=True)

    st.dataframe(
        display_df,
        use_container_width=True,
        height=300,
        column_config={
            "AQI": st.column_config.ProgressColumn("AQI", min_value=0, max_value=400, format="%d"),
        },
    )


# ══════════════════════════════════════════
# TAB 2: City Advisory (English)
# ══════════════════════════════════════════
with tab2:
    if not selected_city:
        st.info("Select a city from the sidebar to view advisories.")
    else:
        valid_city, city_aqi, city_category, city_state = get_city_aqi_data(df, selected_city)
        en_city_changed = sync_advisory_on_city_change(selected_city, "en")

        if len(valid_city) == 0:
            st.warning(f"No valid AQI data available for {selected_city}. Try another city.")
        else:
            if gemini_key and en_city_changed and not has_gemini_advisory("en"):
                with st.spinner("Generating personalized health advisory using Gemini AI..."):
                    advisory = generate_advisory(
                        api_key=gemini_key,
                        city=selected_city,
                        state=city_state,
                        aqi=city_aqi,
                        category=city_category,
                        language="English",
                    )
                cache_advisory("en", selected_city, advisory, city_aqi, city_category)

            col_h1, col_h2 = st.columns([2, 1])
            with col_h1:
                st.markdown(f"## 🏙️ {selected_city}, {city_state}")
                render_aqi_badge(city_aqi, city_category, font_size="1.3rem", padding="0.4rem 1.2rem")
                st.caption(
                    f"Based on {len(valid_city)} monitoring station(s) | "
                    f"{datetime.datetime.now().strftime('%d %b %Y, %H:%M IST')}"
                )

            with col_h2:
                st.plotly_chart(aqi_gauge(city_aqi, selected_city), use_container_width=True)
                render_aqi_legend()

            if len(valid_city) > 1:
                with st.expander(f"📍 View {len(valid_city)} Stations in {selected_city}"):
                    stn_df = valid_city[["Station_Clean", "AQI_numeric", "Category"]].rename(
                        columns={"Station_Clean": "Station", "AQI_numeric": "AQI"}
                    ).sort_values("AQI", ascending=False).reset_index(drop=True)
                    st.dataframe(stn_df, use_container_width=True)

            st.markdown("---")
            st.markdown('<div class="section-header">🤖 Health Advisories (English)</div>', unsafe_allow_html=True)

            if gemini_key:
                gen_label = (
                    "🔄 Regenerate with Gemini AI"
                    if has_gemini_advisory("en")
                    else "✨ Generate Advisory with Gemini AI"
                )
                if st.button(gen_label, type="primary", key="gen_en"):
                    with st.spinner("Generating personalized health advisory using Gemini AI..."):
                        advisory = generate_advisory(
                            api_key=gemini_key,
                            city=selected_city,
                            state=city_state,
                            aqi=city_aqi,
                            category=city_category,
                            language="English",
                        )
                    cache_advisory("en", selected_city, advisory, city_aqi, city_category)
                elif has_gemini_advisory("en"):
                    st.caption(
                        f"Showing previously generated advisory for **{selected_city}**. "
                        "Use the button above to regenerate."
                    )
            else:
                st.info(GEMINI_FALLBACK_MSG)

            adv = st.session_state.get("en_advisory", "__fallback__")
            cat = st.session_state.get("en_category", city_category)
            display_aqi = st.session_state.get("en_aqi", city_aqi)

            if adv == "__fallback__" or not st.session_state.get("en_gemini"):
                fallback = get_fallback_advisory(city_category, "English")
                render_advisory_cards(fallback)
            else:
                st.markdown(adv)

            st.markdown("---")
            st.markdown('<div class="section-header">📐 WHO Guideline Comparison</div>', unsafe_allow_html=True)
            st.markdown(f"""
            **Note:** This station reports only the composite AQI value (not individual pollutants).
            The AQI of **{display_aqi}** ({cat}) is derived from pollutant measurements (primarily PM2.5, PM10, NO₂, O₃).

            | Pollutant | WHO 2021 Guideline | Risk Level at AQI {int(display_aqi)} |
            |-----------|-------------------|----------------------------------|
            | PM2.5 | 15 µg/m³ (24-hr) | {"⚠️ Likely exceeded" if display_aqi > 100 else "✅ May be within limits"} |
            | PM10 | 45 µg/m³ (24-hr) | {"⚠️ Likely exceeded" if display_aqi > 100 else "✅ May be within limits"} |
            | NO₂ | 25 µg/m³ (24-hr) | {"⚠️ Monitor" if display_aqi > 150 else "✅ Likely acceptable"} |
            | O₃ | 100 µg/m³ (8-hr) | {"⚠️ Monitor" if display_aqi > 100 else "✅ Likely acceptable"} |
            """)


# ══════════════════════════════════════════
# TAB 3: Kannada Advisory
# ══════════════════════════════════════════
with tab3:
    if not selected_city:
        st.info("ಸಲಹೆಗಳನ್ನು ವೀಕ್ಷಿಸಲು sidebar ನಿಂದ ನಗರವನ್ನು ಆಯ್ಕೆ ಮಾಡಿ.")
    else:
        valid_city_k, city_aqi_k, city_category_k, city_state_k = get_city_aqi_data(df, selected_city)
        kn_city_changed = sync_advisory_on_city_change(selected_city, "kn")

        city_kn = to_kannada_city(selected_city)
        state_kn = to_kannada_state(city_state_k) if city_state_k else ""
        category_kn = to_kannada_category(city_category_k) if city_category_k else ""

        if len(valid_city_k) == 0:
            st.warning(f"{city_kn} ಗಾಗಿ ಯಾವುದೇ ಮಾಹಿತಿ ಲಭ್ಯವಿಲ್ಲ.")
        else:
            if gemini_key and kn_city_changed and not has_gemini_advisory("kn"):
                with st.spinner("ಕನ್ನಡದಲ್ಲಿ ಆರೋಗ್ಯ ಸಲಹೆ ರಚಿಸಲಾಗುತ್ತಿದೆ..."):
                    kn_advisory = generate_advisory(
                        api_key=gemini_key,
                        city=selected_city,
                        state=city_state_k,
                        aqi=city_aqi_k,
                        category=city_category_k,
                        language="Kannada",
                    )
                cache_advisory("kn", selected_city, kn_advisory, city_aqi_k, city_category_k)

            badge_color_k = CAT_COLORS_HEX.get(city_category_k, "#888")

            st.markdown(f"## 🏙️ {city_kn}, {state_kn} — ಕನ್ನಡ ಆರೋಗ್ಯ ಸಲಹೆ")
            st.markdown(
                f'<span class="aqi-badge" style="background:{badge_color_k}; font-size:1.2rem;">'
                f'AQI {city_aqi_k} — {category_kn}</span>',
                unsafe_allow_html=True,
            )
            st.caption(f"{len(valid_city_k)} ಮಾನಿಟರಿಂಗ್ ಕೇಂದ್ರಗಳ ಆಧಾರದ ಮೇಲೆ")

            st.markdown("---")

            if gemini_key:
                kn_label = (
                    "🔄 Gemini AI ನೊಂದಿಗೆ ಮರು-ರಚಿಸಿ"
                    if has_gemini_advisory("kn")
                    else "✨ Gemini AI ನೊಂದಿಗೆ ಸಲಹೆ ರಚಿಸಿ"
                )
                if st.button(kn_label, type="primary", key="gen_kn"):
                    with st.spinner("ಕನ್ನಡದಲ್ಲಿ ಆರೋಗ್ಯ ಸಲಹೆ ರಚಿಸಲಾಗುತ್ತಿದೆ..."):
                        kn_advisory = generate_advisory(
                            api_key=gemini_key,
                            city=selected_city,
                            state=city_state_k,
                            aqi=city_aqi_k,
                            category=city_category_k,
                            language="Kannada",
                        )
                    cache_advisory("kn", selected_city, kn_advisory, city_aqi_k, city_category_k)
                elif has_gemini_advisory("kn"):
                    st.caption(
                        f"**{city_kn}** ಗಾಗಿ ಹಿಂದೆ ರಚಿಸಿದ ಸಲಹೆಯನ್ನು ತೋರಿಸಲಾಗುತ್ತಿದೆ. "
                        "ಮರು-ರಚಿಸಲು ಮೇಲಿನ ಬಟನ್ ಒತ್ತಿರಿ."
                    )
            else:
                st.info(GEMINI_FALLBACK_MSG_KN)

            kn_adv = st.session_state.get("kn_advisory", "__fallback__")

            if kn_adv == "__fallback__" or not st.session_state.get("kn_gemini"):
                fallback_kn = get_fallback_advisory(city_category_k, "Kannada")
                render_kannada_advisory_cards(fallback_kn)
            else:
                st.markdown(f"""
                <div class="kannada-card">
                    <p>{kn_adv}</p>
                </div>
                """, unsafe_allow_html=True)

            st.markdown("---")
            st.markdown("""
            <div style='background:#1a2f1a; border:1px solid #4CAF50; border-radius:8px; padding:1rem;'>
                <b style='color:#81C784;'>ಗಮನಿಸಿ:</b>
                <p style='color:#e6edf3; margin:0.4rem 0 0; font-family: Noto Sans Kannada, sans-serif;'>
                ಈ ಸಲಹೆಗಳು CPCB ನೈಜ-ಸಮಯ AQI ಡೇಟಾ ಮತ್ತು WHO ಮಾರ್ಗಸೂಚಿಗಳ ಆಧಾರದ ಮೇಲೆ Google Gemini AI ನಿಂದ ರಚಿಸಲ್ಪಟ್ಟಿವೆ.
                ವೈದ್ಯಕೀಯ ತುರ್ತು ಪರಿಸ್ಥಿತಿಯಲ್ಲಿ 112 ಗೆ ಕರೆ ಮಾಡಿ.
                </p>
            </div>
            """, unsafe_allow_html=True)


# ══════════════════════════════════════════
# TAB 4: Clinical Report (DOCX download)
# ══════════════════════════════════════════
with tab4:
    if not selected_city:
        st.info("Select a city from the sidebar to generate a clinical report.")
    else:
        valid_city_c, city_aqi_c, city_category_c, city_state_c = get_city_aqi_data(df, selected_city)

        if len(valid_city_c) == 0:
            st.warning(f"No AQI data for {selected_city}. Please select another city.")
        else:
            st.markdown(f"## 🏥 Clinical Guidance Report — {selected_city}")
            st.markdown("*Formatted for hospital administration and district health officers.*")

            impact = get_health_impact(city_category_c)
            render_risk_summary_cards(city_category_c, impact)

            st.markdown("---")

            col_r1, col_r2 = st.columns([1, 1])
            with col_r1:
                st.info(f"""
                **City:** {selected_city}, {city_state_c}
                **Mean AQI:** {city_aqi_c} ({city_category_c})
                **Stations Reporting:** {len(valid_city_c)}
                **Data Date:** 30 May 2026
                """)

            gen_report_btn = st.button("📄 Generate Clinical Report (DOCX)", type="primary", key="gen_report")

            if gen_report_btn:
                with st.spinner("Generating clinical report..."):
                    if gemini_key:
                        advisory_text = generate_advisory(
                            api_key=gemini_key,
                            city=selected_city,
                            state=city_state_c,
                            aqi=city_aqi_c,
                            category=city_category_c,
                            language="English",
                        )
                        clinical_text = generate_clinical_report_text(
                            api_key=gemini_key,
                            city=selected_city,
                            state=city_state_c,
                            aqi=city_aqi_c,
                            category=city_category_c,
                            total_stations=stats["total_stations"],
                            affected_stations=stats["stations_with_data"],
                        )
                    else:
                        advisory_text = ""
                        clinical_text = ""

                    docx_bytes = generate_docx_report(
                        city=selected_city,
                        state=city_state_c,
                        aqi=city_aqi_c,
                        category=city_category_c,
                        advisory_text=advisory_text,
                        clinical_text=clinical_text,
                        station_name=valid_city_c["Station_Clean"].iloc[0] if len(valid_city_c) == 1 else "",
                        total_stations=stats["total_stations"],
                        valid_stations=stats["stations_with_data"],
                    )
                    st.session_state["docx_bytes"] = docx_bytes
                    st.session_state["docx_city"] = selected_city
                    st.success("✅ Report generated successfully!")

            if "docx_bytes" in st.session_state and st.session_state.get("docx_city") == selected_city:
                filename = f"AQI_Health_Report_{selected_city.replace(' ', '_')}_{datetime.date.today()}.docx"
                st.download_button(
                    label="⬇️ Download Clinical Report (DOCX)",
                    data=st.session_state["docx_bytes"],
                    file_name=filename,
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    type="primary",
                )

            st.markdown("---")
            st.markdown("**📋 Report Contents Preview:**")
            with st.expander("1. Air Quality Status Summary"):
                st.markdown(f"AQI: **{city_aqi_c}** — Category: **{city_category_c}**")
            with st.expander("2. Children Advisory"):
                st.markdown(impact["children"])
            with st.expander("3. Elderly Advisory"):
                st.markdown(impact["elderly"])
            with st.expander("4. Asthma/Respiratory Advisory"):
                st.markdown(impact["asthma"])
            with st.expander("5. Clinical Guidance Note"):
                st.markdown(impact["clinical"])
            with st.expander("6. WHO Guideline Table"):
                st.markdown("""
                | Pollutant | WHO 2021 Guideline |
                |-----------|-------------------|
                | PM2.5 | 15 µg/m³ (24-hr avg) |
                | PM10 | 45 µg/m³ (24-hr avg) |
                | NO₂ | 25 µg/m³ (24-hr avg) |
                | O₃ | 100 µg/m³ (8-hr avg) |
                """)


# ══════════════════════════════════════════
# TAB 5: Zone-wise Color Bulletin
# ══════════════════════════════════════════
with tab5:
    st.markdown("## 📋 Zone-wise Color-Coded Health Bulletin")
    st.caption(f"Date: 30 May 2026 15:00 IST  |  Source: CPCB  |  Total: {stats['total_stations']} stations")

    cat_filter = st.multiselect(
        "Filter by AQI Category",
        options=["Good", "Satisfactory", "Moderate", "Poor", "Very Poor", "Severe"],
        default=["Moderate", "Poor", "Very Poor", "Severe"],
    )

    bulletin_df = city_df_filtered if selected_state != "All States" else city_df
    if cat_filter:
        bulletin_df = bulletin_df[bulletin_df["Category"].isin(cat_filter)]

    if len(bulletin_df) == 0:
        st.info("No cities match the selected filters.")
    else:
        st.markdown("**AQI Color Scale:**")
        render_aqi_legend()

        st.markdown("---")

        for state_name, state_group in bulletin_df.groupby("State"):
            st.markdown(f"**🗺️ {state_name}**")
            cols = st.columns(4)
            for idx, (_, row) in enumerate(state_group.iterrows()):
                color = CAT_COLORS_HEX.get(row["Category"], "#888")
                station_count = int(row["Station_Count"])
                station_label = f"{station_count} station{'s' if station_count != 1 else ''} reporting"
                with cols[idx % 4]:
                    st.markdown(f"""
                    <div style="background:{color}22; border:1px solid {color}; border-radius:8px;
                         padding:0.6rem 0.8rem; margin-bottom:0.4rem;">
                        <div style="font-weight:700; color:#e6edf3; font-size:0.9rem;">{row['City']}</div>
                        <div style="color:{color}; font-weight:700; font-size:1.1rem;">AQI {int(row['AQI_Mean'])}</div>
                        <div style="color:#8b949e; font-size:0.75rem;">{row['Category']}</div>
                        <div style="color:#7986CB; font-size:0.72rem; margin-top:0.2rem;">📡 {station_label}</div>
                    </div>
                    """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("**National Category Summary:**")
    cat_counts = stats["category_counts"]
    sc1, sc2, sc3, sc4, sc5, sc6 = st.columns(6)
    for col, (cat, color) in zip([sc1, sc2, sc3, sc4, sc5, sc6], CAT_COLORS_HEX.items()):
        if cat == "No Data":
            continue
        count = cat_counts.get(cat, 0)
        with col:
            st.markdown(f"""
            <div style="background:{color}22; border:1px solid {color}; border-radius:8px;
                 padding:0.6rem; text-align:center; margin-bottom:0.3rem;">
                <div style="color:{color}; font-weight:700; font-size:1.4rem;">{count}</div>
                <div style="color:#8b949e; font-size:0.7rem;">{cat}</div>
            </div>
            """, unsafe_allow_html=True)


# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown("""
<div style='text-align:center; color:#8b949e; font-size:0.8rem; padding:0.5rem;'>
    🌿 AQI Health Impact Generator &nbsp;|&nbsp;
    Dataset: CPCB Real-Time AQI (30 May 2026) &nbsp;|&nbsp;
    Guidelines: WHO Air Quality Guidelines 2021 &nbsp;|&nbsp;
    AI: Google Gemini
</div>
""", unsafe_allow_html=True)
