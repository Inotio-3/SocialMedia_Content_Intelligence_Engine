import pandas as pd

def readable_date_range(start, end):
    return f"{start.strftime('%d').lstrip('0')} {start.strftime('%B %Y')} – {end.strftime('%d').lstrip('0')} {end.strftime('%B %Y')}"

def safe_text(value, fallback="Not available"):
    if pd.isna(value) or not str(value).strip():
        return fallback
    return str(value).strip()
