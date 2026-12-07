# Marketing Trends Analyzer — modular POC

## Project structure

- `app.py` — main entry point, data loading and navigation
- `app_pages/overview.py` — year filter and monthly cards
- `app_pages/insights.py` — selected-month insights and engagement chart
- `app_pages/trends.py` — historical topic movement and recent classifications
- `utils/data_utils.py` — CSV loading and date validation
- `utils/trend_utils.py` — monthly topic counts and trend classifications
- `utils/display_utils.py` — readable month labels and shared styling
- `data/posts.csv` — place your local dataset here
- `.streamlit/config.toml` — consistent light application theme

## Setup

1. Keep your CSV on your computer and place it in the `data` folder.
2. Name the file exactly `posts.csv`.
3. Open a terminal in this project folder.
4. Install dependencies if needed:

   `python -m pip install -r requirements.txt`

5. Start the app:

   `streamlit run app.py`

## Notes

- The year dropdown is populated from the years present in the CSV and defaults to the newest year.
- Month values remain in `YYYY-MM` format internally; the interface displays month names.
- Trend classifications compare the latest three calendar months with the preceding three calendar months, independent of the month selected in Overview.
- The existing provisional threshold and minimum activity rule have been retained.
- The app does not connect to LinkedIn or any external data source.
