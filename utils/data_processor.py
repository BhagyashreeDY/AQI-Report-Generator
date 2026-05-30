"""
Data Processing Module
Handles CPCB AQI Excel dataset ingestion and cleaning
"""

import pandas as pd
import numpy as np


# ─── WHO / CPCB AQI Categories ────────────────────────────────────────────────
AQI_CATEGORIES = {
    "Good":        {"range": (0, 50),   "color": "#00e400", "hex": "#00e400"},
    "Satisfactory":{"range": (51, 100), "color": "#ffff00", "hex": "#ffff00"},
    "Moderate":    {"range": (101, 200),"color": "#ff7e00", "hex": "#ff7e00"},
    "Poor":        {"range": (201, 300),"color": "#ff0000", "hex": "#ff0000"},
    "Very Poor":   {"range": (301, 400),"color": "#8f3f97", "hex": "#8f3f97"},
    "Severe":      {"range": (401, 999),"color": "#7e0023", "hex": "#7e0023"},
}

# ─── WHO Threshold Reference (used for advisory text) ─────────────────────────
WHO_THRESHOLDS = {
    "PM2.5_24h": 15,   # µg/m³ WHO 2021 guideline
    "PM10_24h":  45,   # µg/m³ WHO 2021 guideline
    "NO2_24h":   25,   # µg/m³
    "O3_8h":     100,  # µg/m³
}

# ─── Health Impact Matrix ──────────────────────────────────────────────────────
HEALTH_IMPACT = {
    "Good": {
        "general":    "Air quality is satisfactory. No health risks.",
        "children":   "Safe for all outdoor activities.",
        "elderly":    "Ideal conditions. Normal activities recommended.",
        "asthma":     "Low risk. Maintain regular medication schedule.",
        "clinical":   "No clinical interventions required. Routine monitoring advised.",
        "kannada_general": "ಗಾಳಿಯ ಗುಣಮಟ್ಟ ತೃಪ್ತಿಕರವಾಗಿದೆ. ಯಾವುದೇ ಆರೋಗ್ಯ ಅಪಾಯವಿಲ್ಲ.",
        "kannada_children": "ಎಲ್ಲಾ ಹೊರಾಂಗಣ ಚಟುವಟಿಕೆಗಳಿಗೆ ಸುರಕ್ಷಿತ.",
        "kannada_elderly":  "ಸೂಕ್ತ ಪರಿಸ್ಥಿತಿಗಳು. ಸಾಮಾನ್ಯ ಚಟುವಟಿಕೆಗಳನ್ನು ಶಿಫಾರಸು ಮಾಡಲಾಗಿದೆ.",
        "kannada_asthma":   "ಕಡಿಮೆ ಅಪಾಯ. ನಿಯಮಿತ ಔಷಧ ವೇಳಾಪಟ್ಟಿಯನ್ನು ನಿರ್ವಹಿಸಿ.",
    },
    "Satisfactory": {
        "general":    "Air quality is acceptable. Sensitive individuals should be cautious.",
        "children":   "Outdoor play is generally safe. Limit vigorous activity if symptoms appear.",
        "elderly":    "Mostly safe. Limit prolonged outdoor exertion.",
        "asthma":     "Keep rescue inhaler accessible. Avoid dusty areas.",
        "clinical":   "Monitor sensitive patients. Consider baseline spirometry for asthma cohorts.",
        "kannada_general": "ಗಾಳಿಯ ಗುಣಮಟ್ಟ ಸ್ವೀಕಾರಾರ್ಹ. ಸೂಕ್ಷ್ಮ ವ್ಯಕ್ತಿಗಳು ಎಚ್ಚರಿಕೆಯಿಂದ ಇರಬೇಕು.",
        "kannada_children": "ಹೊರಾಂಗಣ ಆಟ ಸಾಮಾನ್ಯವಾಗಿ ಸುರಕ್ಷಿತ. ರೋಗಲಕ್ಷಣಗಳು ಕಾಣಿಸಿದರೆ ಚಟುವಟಿಕೆಯನ್ನು ಮಿತಿಗೊಳಿಸಿ.",
        "kannada_elderly":  "ಹೆಚ್ಚಾಗಿ ಸುರಕ್ಷಿತ. ದೀರ್ಘಕಾಲದ ಹೊರಾಂಗಣ ವ್ಯಾಯಾಮವನ್ನು ಮಿತಿಗೊಳಿಸಿ.",
        "kannada_asthma":   "ರಕ್ಷಣಾ ಇನ್ಹೇಲರ್ ಲಭ್ಯವಾಗುವಂತೆ ಇಟ್ಟುಕೊಳ್ಳಿ. ಧೂಳಿನ ಪ್ರದೇಶಗಳನ್ನು ತಪ್ಪಿಸಿ.",
    },
    "Moderate": {
        "general":    "Members of sensitive groups may experience health effects. General public is less likely to be affected.",
        "children":   "Reduce prolonged or heavy outdoor exertion. Schedule outdoor activities in morning hours.",
        "elderly":    "Avoid strenuous outdoor activity. Stay indoors during peak pollution hours (12 PM – 6 PM).",
        "asthma":     "High risk of flare-up. Carry rescue inhaler. Consider N95 mask outdoors. Monitor peak flow.",
        "clinical":   "Increase OPD watch for respiratory complaints. Advise sensitive patients to restrict outdoor activity. Initiate bronchodilator review for asthma patients.",
        "kannada_general": "ಸೂಕ್ಷ್ಮ ಗುಂಪಿನ ಸದಸ್ಯರು ಆರೋಗ್ಯ ಪರಿಣಾಮಗಳನ್ನು ಅನುಭವಿಸಬಹುದು.",
        "kannada_children": "ದೀರ್ಘ ಹೊರಾಂಗಣ ಚಟುವಟಿಕೆಯನ್ನು ಕಡಿಮೆ ಮಾಡಿ. ಬೆಳಿಗ್ಗೆ ಸಮಯದಲ್ಲಿ ಹೊರಾಂಗಣ ಚಟುವಟಿಕೆಗಳನ್ನು ನಿಗದಿಪಡಿಸಿ.",
        "kannada_elderly":  "ಕಠಿಣ ಹೊರಾಂಗಣ ಚಟುವಟಿಕೆಯನ್ನು ತಪ್ಪಿಸಿ. ಹೆಚ್ಚಿನ ಮಾಲಿನ್ಯ ಸಮಯದಲ್ಲಿ ಒಳಗಿರಿ.",
        "kannada_asthma":   "ಉಲ್ಬಣದ ಹೆಚ್ಚಿನ ಅಪಾಯ. ಇನ್ಹೇಲರ್ ಒಯ್ಯಿರಿ. N95 ಮಾಸ್ಕ್ ಬಳಸಿ.",
    },
    "Poor": {
        "general":    "Health effects increasingly likely. Everyone should reduce outdoor exertion.",
        "children":   "Avoid all outdoor activities. Keep windows closed. Use air purifier if available.",
        "elderly":    "Stay indoors. Ensure medication is handy. Watch for chest pain, shortness of breath.",
        "asthma":     "Very high risk. Avoid all outdoor exposure. Use N95/N99. Increase inhaler frequency as prescribed. Seek medical attention if symptoms worsen.",
        "clinical":   "ALERT: High AQI zone. Increase respiratory OPD capacity. Prepare nebulizer stations. Advise home oxygen for severe COPD/asthma patients. Issue community health advisory.",
        "kannada_general": "ಆರೋಗ್ಯ ಪರಿಣಾಮಗಳು ಹೆಚ್ಚಾಗಿ ಸಂಭವಿಸುತ್ತವೆ. ಪ್ರತಿಯೊಬ್ಬರೂ ಹೊರಾಂಗಣ ವ್ಯಾಯಾಮವನ್ನು ಕಡಿಮೆ ಮಾಡಬೇಕು.",
        "kannada_children": "ಎಲ್ಲಾ ಹೊರಾಂಗಣ ಚಟುವಟಿಕೆಗಳನ್ನು ತಪ್ಪಿಸಿ. ಕಿಟಕಿಗಳನ್ನು ಮುಚ್ಚಿ ಇಡಿ.",
        "kannada_elderly":  "ಒಳಗೇ ಇರಿ. ಔಷಧ ಕೈಯಲ್ಲಿ ಇರುವಂತೆ ನೋಡಿಕೊಳ್ಳಿ.",
        "kannada_asthma":   "ತುಂಬಾ ಹೆಚ್ಚಿನ ಅಪಾಯ. ಎಲ್ಲಾ ಹೊರಾಂಗಣ ಸಂಪರ್ಕ ತಪ್ಪಿಸಿ. N95 ಬಳಸಿ.",
    },
    "Very Poor": {
        "general":    "Serious health effects. Everyone should avoid outdoor activity.",
        "children":   "Do not go outside. School closures recommended. Ensure clean indoor air.",
        "elderly":    "Emergency risk. Stay strictly indoors. Have emergency contacts ready.",
        "asthma":     "Emergency risk. Maximum medication alert. Go to hospital if breathing difficulty.",
        "clinical":   "CRITICAL: Activate emergency respiratory response. Issue public health emergency notice. Prepare emergency wards for AQI-related admissions. Coordinate with district health officer.",
        "kannada_general": "ಗಂಭೀರ ಆರೋಗ್ಯ ಪರಿಣಾಮಗಳು. ಪ್ರತಿಯೊಬ್ಬರೂ ಹೊರಾಂಗಣ ಚಟುವಟಿಕೆಯನ್ನು ತಪ್ಪಿಸಬೇಕು.",
        "kannada_children": "ಹೊರಗೆ ಹೋಗಬೇಡಿ. ಶಾಲೆ ಮುಚ್ಚುವಿಕೆ ಶಿಫಾರಸು ಮಾಡಲಾಗಿದೆ.",
        "kannada_elderly":  "ತುರ್ತು ಅಪಾಯ. ಕಟ್ಟುನಿಟ್ಟಾಗಿ ಒಳಗೇ ಇರಿ.",
        "kannada_asthma":   "ತುರ್ತು ಅಪಾಯ. ಉಸಿರಾಟದ ತೊಂದರೆಯಿದ್ದರೆ ಆಸ್ಪತ್ರೆಗೆ ಹೋಗಿ.",
    },
    "Severe": {
        "general":    "HAZARDOUS. Entire population at emergency health risk.",
        "children":   "EMERGENCY. Children must stay indoors. Schools must shut immediately.",
        "elderly":    "EMERGENCY. Elderly must not go outdoors under any circumstance.",
        "asthma":     "EMERGENCY. Immediate hospitalization if breathing affected. Max medication.",
        "clinical":   "EXTREME EMERGENCY: Activate state disaster health response. Mass casualty preparedness for respiratory events. Coordinate with CM health helpline and NDMA.",
        "kannada_general": "ತೀವ್ರ ಅಪಾಯ. ಇಡೀ ಜನಸಂಖ್ಯೆಗೆ ತುರ್ತು ಆರೋಗ್ಯ ಅಪಾಯ.",
        "kannada_children": "ತುರ್ತು. ಮಕ್ಕಳು ಒಳಗೇ ಇರಬೇಕು. ಶಾಲೆಗಳು ತಕ್ಷಣ ಮುಚ್ಚಬೇಕು.",
        "kannada_elderly":  "ತುರ್ತು. ವೃದ್ಧರು ಯಾವುದೇ ಸಂದರ್ಭದಲ್ಲಿಯೂ ಹೊರಗೆ ಹೋಗಬಾರದು.",
        "kannada_asthma":   "ತುರ್ತು. ಉಸಿರಾಟದ ಸಮಸ್ಯೆ ಇದ್ದಲ್ಲಿ ತಕ್ಷಣ ಆಸ್ಪತ್ರೆಗೆ ದಾಖಲಾಗಿ.",
    },
}


def load_and_clean_data(filepath: str) -> pd.DataFrame:
    """Load the CPCB AQI Excel file and return a clean DataFrame.

    The CPCB Excel has:
      Row 0: "Central Pollution Control Board"
      Row 1: "LIST OF AQI STATIONS  Date - Time:..."
      Row 2: blank
      Row 3: Column headers (S.No., State, City, Station Name, Current AQI value)
      Row 4+: Data
    So header=3 is correct (0-indexed).
    """
    df = pd.read_excel(filepath, header=3)
    df.columns = ['SNo', 'State', 'City', 'Station_Name', 'AQI']

    # Forward fill state and city (merged cells in Excel produce NaN in subsequent rows)
    df['State'] = df['State'].ffill()
    df['City'] = df['City'].ffill()

    # Keep only rows where SNo is a digit (drops any stray blank/footer rows)
    df = df[df['SNo'].apply(lambda x: str(x).strip().isdigit())].reset_index(drop=True)

    # Identify stations that have no data
    df['Data_Available'] = ~df['AQI'].astype(str).str.contains(
        'Insufficient', na=False, case=False
    )

    # Extract numeric AQI (rows with "Insufficient..." will become NaN)
    df['AQI_numeric'] = pd.to_numeric(df['AQI'], errors='coerce')
    df.loc[~df['Data_Available'], 'AQI_numeric'] = None

    # Assign AQI category
    df['Category'] = df['AQI_numeric'].apply(get_aqi_category)
    df['Category_Color'] = df['Category'].map(
        lambda c: AQI_CATEGORIES.get(c, {}).get("color", "#cccccc")
    )

    # Clean station name (remove board suffix like " - APPCB")
    df['Station_Clean'] = df['Station_Name'].str.replace(
        r'\s*-\s*[A-Z]+$', '', regex=True
    ).str.strip()

    return df


def get_aqi_category(aqi_value) -> str:
    if aqi_value is None or pd.isna(aqi_value):
        return "No Data"
    for cat, info in AQI_CATEGORIES.items():
        lo, hi = info["range"]
        if lo <= aqi_value <= hi:
            return cat
    return "Severe" if aqi_value > 400 else "No Data"


def get_health_impact(category: str) -> dict:
    return HEALTH_IMPACT.get(category, HEALTH_IMPACT["Good"])


def get_city_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate station data to city level."""
    valid = df[df['Data_Available'] & df['AQI_numeric'].notna()].copy()
    city_df = valid.groupby(['State', 'City']).agg(
        AQI_Mean=('AQI_numeric', 'mean'),
        AQI_Max=('AQI_numeric', 'max'),
        AQI_Min=('AQI_numeric', 'min'),
        Station_Count=('Station_Name', 'count'),
    ).reset_index()
    city_df['AQI_Mean'] = city_df['AQI_Mean'].round(1)
    city_df['Category'] = city_df['AQI_Mean'].apply(get_aqi_category)
    city_df['Category_Color'] = city_df['Category'].map(
        lambda c: AQI_CATEGORIES.get(c, {}).get("color", "#cccccc")
    )
    return city_df.sort_values('AQI_Mean', ascending=False)


def get_state_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Aggregate to state level."""
    valid = df[df['Data_Available'] & df['AQI_numeric'].notna()].copy()
    state_df = valid.groupby('State').agg(
        AQI_Mean=('AQI_numeric', 'mean'),
        AQI_Max=('AQI_numeric', 'max'),
        Station_Count=('Station_Name', 'count'),
        City_Count=('City', 'nunique'),
    ).reset_index()
    state_df['AQI_Mean'] = state_df['AQI_Mean'].round(1)
    state_df['Category'] = state_df['AQI_Mean'].apply(get_aqi_category)
    return state_df.sort_values('AQI_Mean', ascending=False)


def get_summary_stats(df: pd.DataFrame) -> dict:
    valid = df[df['Data_Available'] & df['AQI_numeric'].notna()]
    cat_counts = valid['Category'].value_counts().to_dict()
    return {
        "total_stations": len(df),
        "stations_with_data": len(valid),
        "stations_no_data": len(df) - len(valid),
        "states_covered": df['State'].nunique(),
        "cities_covered": df['City'].nunique(),
        "aqi_mean": round(valid['AQI_numeric'].mean(), 1),
        "aqi_max": int(valid['AQI_numeric'].max()),
        "aqi_min": int(valid['AQI_numeric'].min()),
        "category_counts": cat_counts,
        "most_polluted_city": valid.loc[valid['AQI_numeric'].idxmax(), 'City'] if len(valid) > 0 else "N/A",
        "most_polluted_station": valid.loc[valid['AQI_numeric'].idxmax(), 'Station_Clean'] if len(valid) > 0 else "N/A",
        "cleanest_city": valid.loc[valid['AQI_numeric'].idxmin(), 'City'] if len(valid) > 0 else "N/A",
    }
