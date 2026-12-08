# ProChitex Lab — Web App prototype

A Streamlit research workspace for the Chitosan + Egyptian Propolis film-forming spray project.

## Local run
1. Install Python 3.10+.
2. In this folder run: `python -m pip install -r requirements.txt`
3. Run: `streamlit run app.py`
4. Open the local address shown by Streamlit.

## Persistent data
- Local use: automatically saves records in `prochitex_data.sqlite3` beside the app.
- Cloud deployment: configure Supabase for a managed database. In Supabase SQL Editor, run `supabase_setup.sql`. Add `SUPABASE_URL` and `SUPABASE_KEY` in Streamlit Cloud app Settings > Secrets using the example file format. The app will then read/write records in Supabase.
- Keep the Supabase key private. Use a project with appropriate access controls; the simple prototype does not implement individual user accounts or per-team permissions.

## Publish as a web link
This bundle is ready to deploy, but a public link requires the owner to create/authorize a GitHub repository and Streamlit Community Cloud deployment. Steps:
1. Upload the contents of this folder to a private GitHub repository.
2. Sign in to Streamlit Community Cloud and choose New app.
3. Select repository, branch and `app.py`, then deploy.
4. Configure Supabase secrets if persistent hosted data is needed.
5. Set app visibility/access controls appropriately and test from mobile.

I cannot publish it to a live public URL from this chat because that requires access/authorization to your hosting and database accounts.

## Included
Dashboard; formulation mass-balance calculator; ingredient library; prototype tracker; stability log; efficacy results log; safety/risk register; CSV/XLSX data viewer and chart; research notes; CSV exports and summary.

## Scientific limitations
This app organizes R&D records; it does not validate ingredient levels, provide microbiology protocols, establish product efficacy/safety/shelf life, or grant regulatory approval. Testing and product decisions need qualified supervisor review. The starter app has no user authentication, audit trail, or regulated quality-system controls.
