# Synthetic User Generation Platform

Generate a panel of synthetic customers, see how they rate product features, and
dig into who likes what.

## Run

```
pip install -r requirements.txt
streamlit run app.py
```

The app opens at http://localhost:8501. On Windows you can double-click `run.bat` instead.

## Using it

1. Click **New experiment** in the sidebar and set the product, number of users and (optionally) a seed.
2. **Overview** shows average ratings, how ratings were spread, and results by budget.
3. **Users** lists every synthetic user. Search, filter, sort, and click a row for the full profile.
4. **Segments** filters ratings by budget and occupation.

Results are stored in `data/` (`synthetic_users.db` and `experiment.json`).

## Files

| File | Purpose |
|------|---------|
| `app.py` | Streamlit interface |
| `engine.py` | User generation, ratings, storage, analysis |
| `.streamlit/config.toml` | Theme |
