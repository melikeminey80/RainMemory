from datetime import date, timedelta
import requests


def historical_rainfall(latitude: float, longitude: float, event_date: date):
    """Open-Meteo reanalysis estimate; not a street-level rain-gauge measurement."""
    url = "https://archive-api.open-meteo.com/v1/archive"
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "start_date": (event_date - timedelta(days=1)).isoformat(),
        "end_date": (event_date + timedelta(days=1)).isoformat(),
        "daily": "precipitation_sum",
        "timezone": "auto",
    }
    response = requests.get(url, params=params, timeout=20)
    response.raise_for_status()
    payload = response.json()
    dates = payload.get("daily", {}).get("time", [])
    values = payload.get("daily", {}).get("precipitation_sum", [])
    for day, amount in zip(dates, values):
        if day == event_date.isoformat():
            return amount
    return None
