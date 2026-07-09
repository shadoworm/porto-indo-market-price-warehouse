# Streamlit Deployment

Use Streamlit Community Cloud for a public dashboard link that recruiters can open from the portfolio website.

Official references:

- Streamlit Community Cloud deploy flow: https://streamlit.io/cloud
- Streamlit secrets management: https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/secrets-management

## Why Community Cloud

- Public URL for the portfolio case study.
- Connects directly to the Snowflake marts.
- Secrets are stored outside GitHub.
- Updates automatically after a GitHub push.

## Prerequisites

- GitHub repository containing this project.
- Snowflake warehouse already loaded and dbt marts already built.
- `requirements.txt` at the repository root.
- Streamlit app file: `dashboard/app.py`.
- A Snowflake read-only user for the dashboard. Use `sql/create_streamlit_reader.sql.template` as the starting point.

## Deploy Steps

1. Push this repo to GitHub.
2. Open Streamlit Community Cloud.
3. Sign in with GitHub.
4. Create a new app.
5. Select:

```text
Repository: <your GitHub repo>
Branch: main
Main file path: dashboard/app.py
```

6. Open app settings and add secrets.

Copy the shape from `.streamlit/secrets.toml.example` and replace values:

```toml
STREAMLIT_SOURCE = "snowflake"

SNOWFLAKE_ACCOUNT = "your_org-your_account"
SNOWFLAKE_USER = "STREAMLIT_MARKET_PRICE_APP"
SNOWFLAKE_PASSWORD = "your_password"
SNOWFLAKE_ROLE = "STREAMLIT_READER"
SNOWFLAKE_WAREHOUSE = "WH_XS_MARKET_PRICE"
SNOWFLAKE_DATABASE = "INDO_MARKET_PRICE"
SNOWFLAKE_SCHEMA = "MARTS"
```

7. Deploy the app.

## After Deploy

Open the public Streamlit URL and confirm:

- Row count shows `2,233`.
- Sources show `2`.
- Date range shows `2019-01 to 2026-01`.
- Trend and markup charts render.
- Data quality table renders.

Then update the portfolio website project entry:

```ts
links: {
  code: "https://github.com/<username>/<repo>",
  demo: "https://<your-streamlit-app>.streamlit.app",
}
```

## Security Notes

- Never commit `.env`.
- Never commit `.streamlit/secrets.toml`.
- Use Streamlit Community Cloud secrets, not hardcoded credentials.
- For a public demo, use the `STREAMLIT_READER` role instead of `ACCOUNTADMIN`.
