"""
Reusable UI components for the Streamlit dashboard.
"""

import streamlit as st
import streamlit.components.v1 as components

CAT_COLORS_HEX = {
    "Good": "#00c853",
    "Satisfactory": "#F9A825",
    "Moderate": "#FF6F00",
    "Poor": "#D32F2F",
    "Very Poor": "#6A1B9A",
    "Severe": "#4E0020",
    "No Data": "#888888",
}

GEMINI_FALLBACK_MSG = (
    "Gemini API Key Optional. WHO-based advisories are used when no API key is provided."
)
GEMINI_FALLBACK_MSG_KN = (
    "Gemini API Key Optional. API key ಇಲ್ಲದಿದ್ದರೆ WHO ಆಧಾರಿತ ಸಲಹೆಗಳನ್ನು ಬಳಸಲಾಗುತ್ತದೆ."
)


def inject_global_styles():
    """Inject shared CSS for dark theme, sidebar, and layout."""
    st.markdown("""
    <style>
        .stApp { background: linear-gradient(135deg, #0d1117 0%, #161b22 100%); }
        .main .block-container { padding-top: 1rem; max-width: 100%; }

        .metric-card {
            background: linear-gradient(135deg, #1e2a3a, #243447);
            border: 1px solid #30363d;
            border-radius: 12px;
            padding: 1rem 1.2rem;
            text-align: center;
            margin-bottom: 0.5rem;
        }
        .metric-label { font-size: 0.78rem; color: #8b949e; text-transform: uppercase; letter-spacing: 0.05em; }
        .metric-value { font-size: 2rem; font-weight: 700; color: #e6edf3; line-height: 1.2; }
        .metric-sub { font-size: 0.75rem; color: #8b949e; margin-top: 0.2rem; }

        .aqi-badge {
            display: inline-block;
            padding: 0.35rem 1rem;
            border-radius: 20px;
            font-weight: 700;
            font-size: 1rem;
            color: white;
            text-shadow: 0 1px 2px rgba(0,0,0,0.5);
        }

        .advisory-card {
            background: linear-gradient(135deg, #1e2a3a, #1a2332);
            border-left: 4px solid #5C6BC0;
            border-radius: 0 8px 8px 0;
            padding: 1rem 1.2rem;
            margin-bottom: 0.8rem;
            color: #e6edf3;
        }
        .advisory-card h4 { color: #7986CB; margin: 0 0 0.4rem 0; font-size: 1rem; }
        .advisory-card p { margin: 0; line-height: 1.6; font-size: 0.95rem; }

        .kannada-card {
            background: linear-gradient(135deg, #1a2f1a, #1e3a1e);
            border-left: 4px solid #4CAF50;
            border-radius: 0 8px 8px 0;
            padding: 1rem 1.2rem;
            margin-bottom: 0.8rem;
            color: #e6edf3;
        }
        .kannada-card h4 { color: #81C784; margin: 0 0 0.4rem 0; font-size: 1rem; }
        .kannada-card p { margin: 0; line-height: 1.8; font-size: 1rem; font-family: 'Noto Sans Kannada', sans-serif; }

        .section-header {
            font-size: 1.3rem;
            font-weight: 700;
            color: #7986CB;
            border-bottom: 2px solid #30363d;
            padding-bottom: 0.4rem;
            margin: 1.5rem 0 1rem 0;
        }

        .risk-card {
            background: linear-gradient(135deg, #1e2a3a, #243447);
            border: 1px solid #30363d;
            border-radius: 10px;
            padding: 0.9rem 1rem;
            margin-bottom: 0.5rem;
            min-height: 110px;
        }
        .risk-card h4 { color: #7986CB; margin: 0 0 0.35rem 0; font-size: 0.9rem; }
        .risk-card p { color: #c9d1d9; margin: 0; font-size: 0.82rem; line-height: 1.45; }

        .aqi-legend-row {
            display: flex;
            flex-wrap: wrap;
            gap: 0.35rem;
            margin-top: 0.5rem;
        }
        .aqi-legend-chip {
            flex: 1 1 auto;
            min-width: 70px;
            text-align: center;
            border-radius: 6px;
            padding: 0.25rem 0.35rem;
            font-size: 0.68rem;
            font-weight: 600;
            color: white;
        }

        [data-testid="stSidebar"] {
            background: #161b22;
            border-right: 1px solid #30363d;
        }

        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        .stDeployButton {display: none;}

        /* Keep Streamlit's native sidebar controls always visible & easy to click */
        [data-testid="stHeader"] {
            visibility: visible !important;
            display: block !important;
        }
        [data-testid="stSidebarCollapseButton"],
        [data-testid="collapsedControl"] {
            visibility: visible !important;
            display: flex !important;
            opacity: 1 !important;
            z-index: 999999 !important;
            pointer-events: auto !important;
        }
        [data-testid="collapsedControl"] {
            position: fixed !important;
            top: 0.75rem !important;
            left: 0.75rem !important;
            width: 2.75rem !important;
            height: 2.75rem !important;
            background: linear-gradient(135deg, #1e2a3a, #243447) !important;
            border: 1px solid #7986CB !important;
            border-radius: 8px !important;
            color: #e6edf3 !important;
            box-shadow: 0 2px 10px rgba(0,0,0,0.45) !important;
        }

        #aqi-sidebar-toggle {
            position: fixed;
            top: 0.75rem;
            left: 3.75rem;
            z-index: 999998;
            background: linear-gradient(135deg, #1e2a3a, #243447);
            border: 1px solid #7986CB;
            border-radius: 8px;
            color: #e6edf3;
            font-size: 0.82rem;
            font-weight: 600;
            padding: 0.45rem 0.75rem;
            cursor: pointer;
            box-shadow: 0 2px 10px rgba(0,0,0,0.45);
            font-family: system-ui, sans-serif;
        }
        #aqi-sidebar-toggle:hover {
            background: #2d3f54;
            border-color: #9fa8da;
        }

        .menu-btn-row { margin-bottom: 0.25rem; }

        .stTabs [data-baseweb="tab-list"] { background: #161b22; border-bottom: 1px solid #30363d; }
        .stTabs [data-baseweb="tab"] { color: #8b949e; }
        .stTabs [aria-selected="true"] { color: #7986CB !important; border-bottom-color: #7986CB !important; }

        [data-testid="stVerticalBlock"] { width: 100%; }
    </style>
    """, unsafe_allow_html=True)


_SIDEBAR_TOGGLE_JS = """
<script>
(function() {
    const doc = window.parent.document;

    function findToggleButton() {
        return doc.querySelector('[data-testid="collapsedControl"]')
            || doc.querySelector('[data-testid="stSidebarCollapseButton"]')
            || doc.querySelector('[data-testid="stSidebar"] button');
    }

    function forceOpenSidebar() {
        const collapsed = doc.querySelector('[data-testid="collapsedControl"]');
        if (collapsed) {
            collapsed.click();
            return true;
        }
        const sidebar = doc.querySelector('[data-testid="stSidebar"]');
        if (sidebar) {
            sidebar.style.transform = 'translateX(0px)';
            sidebar.style.visibility = 'visible';
            sidebar.style.display = 'block';
            sidebar.setAttribute('aria-expanded', 'true');
            return true;
        }
        return false;
    }

    window.aqiToggleSidebar = function() {
        const btn = findToggleButton();
        if (btn) {
            btn.click();
            return;
        }
        forceOpenSidebar();
    };

    window.aqiOpenSidebar = function() {
        const collapsed = doc.querySelector('[data-testid="collapsedControl"]');
        if (collapsed) {
            collapsed.click();
            return;
        }
        forceOpenSidebar();
    };

    let existing = doc.getElementById('aqi-sidebar-toggle');
    if (existing) existing.remove();

    const btn = doc.createElement('button');
    btn.id = 'aqi-sidebar-toggle';
    btn.type = 'button';
    btn.title = 'Open sidebar menu';
    btn.setAttribute('aria-label', 'Open sidebar menu');
    btn.textContent = '☰ Menu';
    btn.onclick = window.aqiToggleSidebar;
    doc.body.appendChild(btn);
})();
</script>
"""


def trigger_sidebar_open():
    """Run JavaScript to open the sidebar (call after a Streamlit button click)."""
    components.html("""
    <script>
    (function() {
        const doc = window.parent.document;
        const collapsed = doc.querySelector('[data-testid="collapsedControl"]');
        if (collapsed) { collapsed.click(); return; }
        if (window.aqiOpenSidebar) { window.aqiOpenSidebar(); return; }
        const sidebar = doc.querySelector('[data-testid="stSidebar"]');
        if (sidebar) {
            sidebar.style.transform = 'translateX(0px)';
            sidebar.style.visibility = 'visible';
            sidebar.setAttribute('aria-expanded', 'true');
        }
    })();
    </script>
    """, height=0)


def render_sidebar_menu_button():
    """Visible Streamlit button in main area — always works even if JS hamburger fails."""
    clicked = st.button(
        "☰ Menu & Filters",
        key="sidebar_menu_btn",
        help="Open the sidebar to change city, state, and API key",
        type="secondary",
    )
    if clicked:
        trigger_sidebar_open()
    return clicked


def render_sidebar_toggle():
    """Inject persistent floating Menu button into the page."""
    components.html(_SIDEBAR_TOGGLE_JS, height=0)


def render_metric_card(label: str, value, icon: str = ""):
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">{icon} {label}</div>
        <div class="metric-value">{value}</div>
    </div>
    """, unsafe_allow_html=True)


def render_aqi_badge(aqi: float, category: str, font_size: str = "1rem", padding: str = "0.35rem 1rem"):
    color = CAT_COLORS_HEX.get(category, "#888")
    st.markdown(
        f'<span class="aqi-badge" style="background:{color}; font-size:{font_size}; padding:{padding};">'
        f'AQI {aqi} — {category}</span>',
        unsafe_allow_html=True,
    )


def render_aqi_legend():
    """Render AQI category color legend."""
    chips = "".join(
        f'<div class="aqi-legend-chip" style="background:{color};">{cat}</div>'
        for cat, color in CAT_COLORS_HEX.items() if cat != "No Data"
    )
    st.markdown(f'<div class="aqi-legend-row">{chips}</div>', unsafe_allow_html=True)


def render_advisory_cards(fallback: dict, card_class: str = "advisory-card"):
    groups = [
        ("👶 Children (0–14 years)", fallback["children"]),
        ("👴 Elderly (60+ years)", fallback["elderly"]),
        ("🫁 Asthma / Respiratory Patients", fallback["asthma"]),
        ("🏥 Clinical Guidance", fallback["clinical"]),
        ("🛡️ General Public", fallback["general"]),
    ]
    for title, content in groups:
        st.markdown(f"""
        <div class="{card_class}">
            <h4>{title}</h4>
            <p>{content}</p>
        </div>
        """, unsafe_allow_html=True)


def render_kannada_advisory_cards(fallback: dict):
    groups = [
        ("👶 ಮಕ್ಕಳಿಗೆ (0–14 ವರ್ಷ)", fallback["children"]),
        ("👴 ವೃದ್ಧರಿಗೆ (60+ ವರ್ಷ)", fallback["elderly"]),
        ("🫁 ಆಸ್ತಮಾ / ಉಸಿರಾಟ ರೋಗಿಗಳಿಗೆ", fallback["asthma"]),
        ("🛡️ ಸಾರ್ವಜನಿಕರಿಗೆ", fallback["general"]),
    ]
    for title, content in groups:
        st.markdown(f"""
        <div class="kannada-card">
            <h4>{title}</h4>
            <p>{content}</p>
        </div>
        """, unsafe_allow_html=True)


def render_risk_summary_cards(category: str, impact: dict):
    """Risk summary cards for Clinical Report tab."""
    risk_level = {
        "Good": ("Low", "#00c853"),
        "Satisfactory": ("Moderate", "#F9A825"),
        "Moderate": ("Elevated", "#FF6F00"),
        "Poor": ("High", "#D32F2F"),
        "Very Poor": ("Very High", "#6A1B9A"),
        "Severe": ("Critical", "#4E0020"),
    }.get(category, ("Unknown", "#888"))

    cards = [
        ("👶 Children", impact["children"], risk_level[0]),
        ("👴 Elderly", impact["elderly"], risk_level[0]),
        ("🫁 Respiratory", impact["asthma"], risk_level[0]),
        ("🏥 Clinical", impact["clinical"], risk_level[0]),
    ]
    cols = st.columns(4)
    for col, (title, text, level) in zip(cols, cards):
        with col:
            st.markdown(f"""
            <div class="risk-card" style="border-top: 3px solid {risk_level[1]};">
                <h4>{title} · <span style="color:{risk_level[1]};">{level} Risk</span></h4>
                <p>{text[:120]}{'…' if len(text) > 120 else ''}</p>
            </div>
            """, unsafe_allow_html=True)


def _advisory_cache_key(prefix: str) -> str:
    return f"{prefix}_advisory_cache"


def cache_advisory(prefix: str, city: str, text: str, aqi, category, gemini: bool = True):
    """Store Gemini advisory for a city and set active session display fields."""
    cache = st.session_state.setdefault(_advisory_cache_key(prefix), {})
    cache[city] = {"text": text, "aqi": aqi, "category": category, "gemini": gemini}
    st.session_state[f"{prefix}_advisory"] = text
    st.session_state[f"{prefix}_city"] = city
    st.session_state[f"{prefix}_gemini"] = gemini
    st.session_state[f"{prefix}_aqi"] = aqi
    st.session_state[f"{prefix}_category"] = category


def load_cached_advisory(prefix: str, city: str):
    """Return cached advisory dict for a city, or None."""
    return st.session_state.get(_advisory_cache_key(prefix), {}).get(city)


def has_gemini_advisory(prefix: str) -> bool:
    adv = st.session_state.get(f"{prefix}_advisory", "__fallback__")
    return adv != "__fallback__" and bool(st.session_state.get(f"{prefix}_gemini"))


def sync_advisory_on_city_change(city: str, prefix: str) -> bool:
    """Load cached Gemini advisory or WHO fallback when the selected city changes."""
    tracker_key = f"{prefix}_tracked_city"
    if st.session_state.get(tracker_key) == city:
        return False

    st.session_state[tracker_key] = city
    st.session_state[f"{prefix}_city"] = city
    cached = load_cached_advisory(prefix, city)
    if cached and cached.get("gemini") and cached.get("text"):
        st.session_state[f"{prefix}_advisory"] = cached["text"]
        st.session_state[f"{prefix}_gemini"] = True
        st.session_state[f"{prefix}_aqi"] = cached.get("aqi")
        st.session_state[f"{prefix}_category"] = cached.get("category")
    else:
        st.session_state[f"{prefix}_advisory"] = "__fallback__"
        st.session_state[f"{prefix}_gemini"] = False
        st.session_state.pop(f"{prefix}_aqi", None)
        st.session_state.pop(f"{prefix}_category", None)
    return True


def get_city_aqi_data(df, city: str):
    """Return (valid_df, aqi, category, state) for a city."""
    city_stations = df[df["City"] == city].copy()
    valid = city_stations[city_stations["Data_Available"] & city_stations["AQI_numeric"].notna()]
    if len(valid) == 0:
        return valid, None, None, None
    aqi = round(valid["AQI_numeric"].mean(), 1)
    from utils.data_processor import get_aqi_category
    category = get_aqi_category(aqi)
    state = valid["State"].iloc[0]
    return valid, aqi, category, state


__all__ = [
    "CAT_COLORS_HEX",
    "GEMINI_FALLBACK_MSG",
    "GEMINI_FALLBACK_MSG_KN",
    "inject_global_styles",
    "render_sidebar_toggle",
    "render_sidebar_menu_button",
    "trigger_sidebar_open",
    "render_metric_card",
    "render_aqi_badge",
    "render_aqi_legend",
    "render_advisory_cards",
    "render_kannada_advisory_cards",
    "render_risk_summary_cards",
    "cache_advisory",
    "has_gemini_advisory",
    "sync_advisory_on_city_change",
    "get_city_aqi_data",
]
