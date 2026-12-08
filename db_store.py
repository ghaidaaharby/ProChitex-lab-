import os, json, sqlite3
from pathlib import Path

CATEGORIES = ["formulations", "experiments", "ingredients", "stability", "efficacy", "safety", "research"]
DEFAULT_INGREDIENTS = [
    {"Ingredient":"Chitosan","Role":"Film-forming polymer","Notes":"Grade, molecular weight and deacetylation level to be confirmed"},
    {"Ingredient":"Egyptian Propolis Extract","Role":"Candidate active / botanical extract","Notes":"Extract type, source, composition and solvent to be characterized"},
    {"Ingredient":"Solvent system","Role":"Vehicle","Notes":"To be selected after compatibility and safety review"},
]

def _supabase():
    try:
        import streamlit as st
        url = st.secrets.get("SUPABASE_URL", os.getenv("SUPABASE_URL", ""))
        key = st.secrets.get("SUPABASE_KEY", os.getenv("SUPABASE_KEY", ""))
    except Exception:
        url, key = os.getenv("SUPABASE_URL", ""), os.getenv("SUPABASE_KEY", "")
    if url and key:
        from supabase import create_client
        return create_client(url, key)
    return None

def _local_conn():
    path = Path(os.getenv("PROCHITEX_DB_PATH", "prochitex_data.sqlite3"))
    conn = sqlite3.connect(path)
    conn.execute("CREATE TABLE IF NOT EXISTS records (id INTEGER PRIMARY KEY AUTOINCREMENT, category TEXT NOT NULL, payload TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP)")
    conn.commit()
    return conn

def load_records(category):
    client = _supabase()
    if client:
        rows = client.table("records").select("payload").eq("category", category).order("created_at").execute().data
        return [r["payload"] for r in rows]
    with _local_conn() as conn:
        rows = conn.execute("SELECT payload FROM records WHERE category=? ORDER BY id", (category,)).fetchall()
    return [json.loads(r[0]) for r in rows]

def save_record(category, payload):
    client = _supabase()
    if client:
        client.table("records").insert({"category": category, "payload": payload}).execute()
        return
    with _local_conn() as conn:
        conn.execute("INSERT INTO records(category,payload) VALUES (?,?)", (category, json.dumps(payload, ensure_ascii=False)))
        conn.commit()

def initialize_session(st):
    for category in CATEGORIES:
        if category not in st.session_state:
            st.session_state[category] = load_records(category)
    if not st.session_state.ingredients:
        for item in DEFAULT_INGREDIENTS:
            save_record("ingredients", item)
            st.session_state.ingredients.append(item)
