"""
Kannada localization for Karnataka cities, states, and AQI categories.
"""

STATE_KANNADA = {
    "Karnataka": "\u0C95\u0CB0\u0CCD\u0CA8\u0CBE\u0C9F\u0C95",
}

CITY_KANNADA = {
    "Bagalkot": "\u0CAC\u0CBE\u0C97\u0CB2\u0C95\u0CCB\u0C9F\u0CC6",
    "Belgaum": "\u0CAC\u0CC6\u0CB3\u0C97\u0CBE\u0CB5\u0CBF",
    "Bengaluru": "\u0CAC\u0CC6\u0C82\u0C97\u0CB3\u0CC2\u0CB0\u0CC1",
    "Bidar": "\u0CAC\u0CC0\u0CA6\u0CB0\u0CCD",
    "Chamarajanagar": "\u0C9A\u0CBE\u0CAE\u0CB0\u0CBE\u0C9C\u0CA8\u0C97\u0CB0",
    "Chikkaballapur": "\u0C9A\u0CBF\u0C95\u0CCD\u0C95\u0CAC\u0CB3\u0CCD\u0CB3\u0CBE\u0CAA\u0CC1\u0CB0",
    "Chikkamagaluru": "\u0C9A\u0CBF\u0C95\u0CCD\u0C95\u0CAE\u0C97\u0CB3\u0CC2\u0CB0\u0CC1",
    "Davanagere": "\u0CA6\u0CBE\u0CB5\u0CA3\u0C97\u0CC6\u0CB0\u0CC6",
    "Dharwad": "\u0CA7\u0CBE\u0CB0\u0CB5\u0CBE\u0CA1",
    "Gadag": "\u0C97\u0CA6\u0C97",
    "Hassan": "\u0CB9\u0CB8\u0CA8",
    "Haveri": "\u0CB9\u0CB5\u0CC7\u0CB0\u0CBF",
    "Hubballi": "\u0CB9\u0CC1\u0CAC\u0CCD\u0CAC\u0CB3\u0CCD\u0CB3\u0CBF",
    "Kalaburagi": "\u0C95\u0CB2\u0CAC\u0CC1\u0CB0\u0C97\u0CBF",
    "Karwar": "\u0C95\u0CB0\u0CB5\u0CBE\u0CA1",
    "Kolar": "\u0C95\u0CCB\u0CB2\u0CBE\u0CB0",
    "Koppal": "\u0C95\u0CCB\u0CAA\u0CCD\u0CAA\u0CB3",
    "Madikeri": "\u0CAE\u0CA1\u0CBF\u0C95\u0CC7\u0CB0\u0CBF",
    "Mangalore": "\u0CAE\u0C82\u0C97\u0CB3\u0CC2\u0CB0\u0CC1",
    "Mysuru": "\u0CAE\u0CC8\u0CB8\u0CC2\u0CB0\u0CC1",
    "Raichur": "\u0CB0\u0CBE\u0CAF\u0C9A\u0CC2\u0CB0\u0CC1",
    "Ramanagara": "\u0CB0\u0CAE\u0CA8\u0C97\u0CB0",
    "Shivamogga": "\u0CB6\u0CBF\u0CB5\u0CAE\u0CCB\u0C97\u0CCD\u0C97",
    "Tumakuru": "\u0CA4\u0CC1\u0CAE\u0C95\u0CC1\u0CB0\u0CC1",
    "Udupi": "\u0C89\u0CA1\u0CC1\u0CAA\u0CBF",
    "Vijayapura": "\u0CB5\u0CBF\u0C9C\u0CAF\u0CAA\u0CC1\u0CB0",
    "Yadgir": "\u0CAF\u0CA6\u0C97\u0CBF\u0CB0\u0CCD",
}

CATEGORY_KANNADA = {
    "Good": "\u0C92\u0CB3\u0CCD\u0CB3\u0CC6\u0CAF\u0CA6\u0CC1",
    "Satisfactory": "\u0CA4\u0CC3\u0CAA\u0CCD\u0CA4\u0CBF\u0C95\u0CB0",
    "Moderate": "\u0CAE\u0CA7\u0CCD\u0CAF\u0CAE",
    "Poor": "\u0C95\u0CB3\u0CAA\u0CC6",
    "Very Poor": "\u0C85\u0CA4\u0CBF \u0C95\u0CB3\u0CAA\u0CC6",
    "Severe": "\u0C85\u0CA4\u0CCD\u0CAF\u0C82\u0CA4 \u0C97\u0C82\u0CAD\u0CC0\u0CB0",
    "No Data": "\u0CAE\u0CBE\u0CB9\u0CBF\u0CA4\u0CBF \u0C87\u0CB2\u0CCD\u0CB2",
}


def to_kannada_city(city: str) -> str:
    """Return Kannada name for a Karnataka city, falling back to English."""
    return CITY_KANNADA.get(city, city)


def to_kannada_state(state: str) -> str:
    """Return Kannada name for a state, falling back to English."""
    return STATE_KANNADA.get(state, state)


def to_kannada_category(category: str) -> str:
    """Return Kannada label for an AQI category."""
    return CATEGORY_KANNADA.get(category, category)
