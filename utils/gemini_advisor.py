"""
Gemini API Integration Module
Generates AI-powered health advisories for vulnerable populations.

Requires: pip install google-generativeai
Get a FREE Gemini API key at: https://aistudio.google.com
"""

import streamlit as st

# gemini-1.5-flash was retired; try current models in order of preference
PREFERRED_MODELS = [
    "gemini-2.5-flash",
    "gemini-2.0-flash",
    "gemini-2.5-flash-latest",
    "gemini-2.0-flash-lite",
    "gemini-1.5-flash-latest",
    "gemini-1.5-flash-002",
]


def _resolve_gemini_model(genai) -> str:
    """Return the first Gemini model available for this API key."""
    available = set()
    for model in genai.list_models():
        methods = getattr(model, "supported_generation_methods", []) or []
        if "generateContent" not in methods:
            continue
        name = model.name.replace("models/", "")
        available.add(name)

    for candidate in PREFERRED_MODELS:
        if candidate in available:
            return candidate

    for name in sorted(available):
        if "flash" in name.lower():
            return name

    if available:
        return sorted(available)[0]

    raise ValueError(
        "No compatible Gemini model found. Check your API key at https://aistudio.google.com"
    )


def _call_gemini(api_key: str, prompt: str) -> str:
    import google.generativeai as genai

    genai.configure(api_key=api_key)
    model_name = _resolve_gemini_model(genai)
    model = genai.GenerativeModel(model_name)
    response = model.generate_content(prompt)
    return response.text


def build_advisory_prompt(
    city: str,
    state: str,
    aqi: float,
    category: str,
    station_name: str = "",
    language: str = "English",
) -> str:
    lang_instruction = (
        "Respond in English."
        if language == "English"
        else "Respond entirely in Kannada (ಕನ್ನಡ) script only. Do not use English."
    )

    return f"""You are a public health expert specializing in air quality and environmental medicine.

Current Air Quality Data:
- Location: {station_name or city}, {city}, {state}, India
- AQI Value: {aqi} ({category})
- Date: Today (Real-time CPCB data)

{lang_instruction}

Generate a concise health advisory with EXACTLY these 5 sections:

## 👶 Children Advisory
(2–3 actionable sentences for children aged 0–14)

## 👴 Elderly Advisory
(2–3 actionable sentences for senior citizens aged 60+)

## 🫁 Asthma/Respiratory Patients Advisory
(2–3 actionable sentences for asthma, COPD, or respiratory disease patients)

## 🏥 Clinical Guidance Note
(3–4 sentences for healthcare providers / hospital administration)

## 🛡️ General Public Advisory
(1–2 sentences for the general population)

Keep each section practical, specific to AQI {aqi} ({category}), and medically accurate.
Do not use technical jargon. Use simple, clear language.
"""


def build_clinical_report_prompt(
    city: str,
    state: str,
    aqi: float,
    category: str,
    total_stations: int,
    affected_stations: int,
) -> str:
    return f"""You are a senior medical officer writing an official clinical guidance report for hospitals and health departments.

Air Quality Intelligence Report:
- Region: {city}, {state}
- Current AQI: {aqi} ({category})
- Monitoring Stations Reporting: {affected_stations}/{total_stations}
- Data Source: CPCB Real-Time AQI System

Write a formal Clinical Guidance Note with these sections:

1. SITUATION SUMMARY (2 sentences)
2. HEALTH RISK ASSESSMENT (by pollutant risk level, 3–4 sentences)
3. VULNERABLE POPULATION PROTOCOL
   - Pediatric patients (under 14 years)
   - Geriatric patients (above 60 years)
   - Respiratory/Asthma patients
4. RECOMMENDED CLINICAL ACTIONS (bullet points, 4–6 actions)
5. COMMUNITY HEALTH ADVISORY (1–2 sentences for public communication)
6. VALIDITY & MONITORING NOTE (1 sentence)

Use professional medical language. This report will be used by district hospitals.
"""


def generate_advisory(
    api_key: str,
    city: str,
    state: str,
    aqi: float,
    category: str,
    station_name: str = "",
    language: str = "English",
) -> str:
    """Generate health advisory using Gemini API."""
    try:
        prompt = build_advisory_prompt(city, state, aqi, category, station_name, language)
        return _call_gemini(api_key, prompt)
    except ImportError:
        return "⚠️ google-generativeai package not installed. Run: pip install google-generativeai"
    except Exception as e:
        err = str(e)
        if "404" in err or "not found" in err.lower():
            return (
                f"⚠️ Advisory generation failed: {err}\n\n"
                "The Gemini model name may have changed. Restart the app after updating, "
                "or verify your API key at https://aistudio.google.com"
            )
        return f"⚠️ Advisory generation failed: {err}\n\nPlease verify your Gemini API key."


def generate_clinical_report_text(
    api_key: str,
    city: str,
    state: str,
    aqi: float,
    category: str,
    total_stations: int,
    affected_stations: int,
) -> str:
    """Generate clinical report content using Gemini."""
    try:
        prompt = build_clinical_report_prompt(
            city, state, aqi, category, total_stations, affected_stations
        )
        return _call_gemini(api_key, prompt)
    except ImportError:
        return "Clinical report generation failed: google-generativeai not installed."
    except Exception as e:
        return f"Clinical report generation failed: {str(e)}"


def get_fallback_advisory(category: str, language: str = "English") -> dict:
    """Fallback advisories when API is unavailable (pre-defined per category)."""
    from utils.data_processor import HEALTH_IMPACT
    impact = HEALTH_IMPACT.get(category, HEALTH_IMPACT["Good"])

    if language == "English":
        return {
            "children": impact["children"],
            "elderly":  impact["elderly"],
            "asthma":   impact["asthma"],
            "clinical": impact["clinical"],
            "general":  impact["general"],
        }
    else:
        return {
            "children": impact.get("kannada_children", ""),
            "elderly":  impact.get("kannada_elderly",  ""),
            "asthma":   impact.get("kannada_asthma",   ""),
            "clinical": impact.get("kannada_general",  ""),
            "general":  impact.get("kannada_general",  ""),
        }
