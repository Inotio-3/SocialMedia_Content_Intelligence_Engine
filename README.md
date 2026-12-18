# Content Intelligence V2

A lightweight Streamlit prototype for exploring topic activity, topic movement, taxonomy explanations and evidence exports across X and LinkedIn.

## Folder structure

```text
content_intelligence_v2/
├── .streamlit/
│   └── config.toml
├── app_pages/
│   ├── __init__.py
│   ├── landing.py
│   └── dashboard.py
├── data/
│   ├── x/
│   │   ├── posts.csv
│   │   └── taxonomy_draft.csv
│   └── linkedin/
│       ├── posts.csv
│       └── taxonomy_draft.csv
├── utils/
│   ├── __init__.py
│   ├── data_utils.py
│   ├── display_utils.py
│   ├── export_utils.py
│   ├── taxonomy_utils.py
│   └── trend_utils.py
├── app.py
└── requirements.txt
```

## Add your data

Place the X files here:

- `data/x/posts.csv`
- `data/x/taxonomy_draft.csv`

The LinkedIn folder can remain empty until that dataset is available. Both platform files should follow the agreed schemas.

### Posts CSV

Expected core columns:

`post_id, posted_at, author, author_followers, text, reactions, comments, reposts, topic_id, topic, subtopic_id, subtopic`

Optional but recommended for the final data collection:

`post_url`

The prototype accepts additional columns. The `post_url` field is not present in the current known dataset, so the investigation table will indicate that links have not been supplied.

### Taxonomy draft CSV

The app uses the known fields where available, including:

`topic, topic_name, topic_description, topic_name_reason, topic_name_evidence, subtopic, subtopic_name, subtopic_description, subtopic_key_words, subtopic_name_reason, subtopic_name_evidence`

The taxonomy `topic` and `subtopic` columns are treated as numeric identifiers and matched to Posts CSV `topic_id` and `subtopic_id`. Subtopic matching uses the pair of IDs.

## Run locally

From the project folder:

```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

## Current prototype behaviour

- Platform selection is on the landing page, not in a sidebar.
- The dashboard shows dataset coverage and headline counts.
- Date filters update the topic bubbles and movement chart.
- Selecting a bubble focuses the movement chart and opens topic investigation.
- Topic investigation displays taxonomy descriptions, naming rationale/evidence and available subtopic details.
- Unmatched taxonomy records are checked internally but no unmatched-post warning is shown.
- Posts remain available for counts and trend calculations even when taxonomy details are missing.
- JSON export is opened from the dashboard.
- Bubble position is a visual arrangement only. It does not represent semantic similarity.
- Topic movement is based on post counts in the supplied dataset; missing collection periods should not be interpreted as zero activity.

## Notes

1. The prototype has not been tested against your local CSV files in this environment. Run it locally and report any errors for targeted debugging.
2. If `post_id` values are long numeric identifiers, keep the CSV column as text to avoid spreadsheet precision loss.
3. Add genuine `post_url` values to the production collection pipeline. Do not use invented URLs as if they were real source links.
4. Engagement metrics are displayed only as source data when available; reactions, comments and reposts are not proof of usefulness.
