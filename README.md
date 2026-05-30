# AQI Report Generator

**VayuRaksha — Air Quality Health Intelligence System**

A Streamlit application that transforms CPCB real-time Air Quality Index (AQI) data into actionable health advisories for vulnerable populations. The system supports English and Kannada advisories, interactive dashboards, zone-wise bulletins, and downloadable clinical reports.

---

## Overview

Poor air quality disproportionately affects children, the elderly, and people with respiratory conditions. This application helps health officers, hospitals, and citizens understand local AQI levels and receive guidance aligned with WHO air quality standards.

**Key capabilities:**

- National and state-level AQI dashboards with interactive charts
- City-specific health advisories in **English** and **ಕನ್ನಡ (Kannada)**
- WHO guideline comparison tables
- AI-powered personalized advisories via Google Gemini (optional)
- Pre-defined WHO-based fallback advisories when no API key is provided
- Downloadable DOCX clinical guidance reports
- Color-coded zone bulletin by city and AQI category

---

## Quick Start

### Prerequisites

- Python 3.9 or later
- pip

### Installation

```bash
# Clone the repository
git clone https://github.com/BhagyashreeDY/AQI-Report-Generator.git
cd AQI-Report-Generator

# Create and activate a virtual environment (recommended)
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the application
streamlit run app.py
```

Open **http://localhost:8501** in your browser.

---

## Using the Application

### Sidebar controls

| Control | Description |
|---------|-------------|
| **Gemini API Key** | Optional. Enables AI-generated advisories |
| **Filter by State** | Narrow cities to a specific state |
| **Select City** | Choose the city for advisories and reports |

Use **☰ Menu & Filters** at the top of the dashboard to open the sidebar if it is collapsed.

### Application tabs

| Tab | Purpose |
|-----|---------|
| **Overview** | National KPIs, charts, station data table |
| **City Advisory** | English health advisories for the selected city |
| **Kannada Advisory** | Kannada health advisories with localized city names |
| **Clinical Report** | Generate and download a DOCX report for hospitals |
| **Zone Bulletin** | Color-coded city grid filterable by AQI category |

---

## Gemini API Key (Optional)

The application works fully without an API key using WHO-based fallback advisories.

To enable AI-generated personalized advisories:

1. Visit [Google AI Studio](https://aistudio.google.com)
2. Sign in with your Google account
3. Create an API key
4. Paste the key in the sidebar field (starts with `AIza...`)
5. Click **Regenerate with Gemini AI** on the City Advisory or Kannada Advisory tab

> **Note:** Keep your API key private. Do not commit it to version control.

---

## Project Structure

```
AQI-Report-Generator/
├── app.py                 # Main Streamlit application
├── requirements.txt       # Python dependencies
├── README.md
├── data/
│   └── aqi_data.xlsx      # CPCB AQI dataset
└── utils/
    ├── data_processor.py  # Data loading, AQI categorisation, WHO mapping
    ├── gemini_advisor.py  # Gemini API integration
    ├── charts.py          # Plotly visualisations
    ├── localization.py    # Kannada city and state names
    ├── report_generator.py # DOCX report generation
    └── ui_components.py   # Shared UI components
```

---

## Dataset

| Attribute | Details |
|-----------|---------|
| Source | Central Pollution Control Board (CPCB) |
| Snapshot | 30 May 2026, 15:00 IST |
| Stations | 593 monitoring stations across India |
| Coverage | 32 states, 310 cities |

---

## Technology Stack

| Component | Technology |
|-----------|------------|
| Frontend | Streamlit |
| Data processing | Pandas, OpenPyXL |
| Visualisation | Plotly |
| AI advisories | Google Gemini API |
| Reports | python-docx |

---

## Future Work

- Integrate individual pollutant data (PM2.5, PM10, NO₂, O₃) for direct WHO guideline comparison
- Connect to live CPCB API feeds for real-time AQI updates
- Add time-series forecasting and trend analysis for AQI prediction
- Expand Kannada localization to additional states and regional languages
- Enable offline-capable Gemini advisories with on-device or cached models
- Deploy as a public web application with user alerts and notifications

---

## Emergency

In a medical emergency related to air quality exposure, contact **112** or your nearest hospital.

---

## License

This project is open source. See the repository for license details.

---

## Author

**BhagyashreeDY** — [GitHub](https://github.com/BhagyashreeDY)
