import io
import os
import pandas as pd
import streamlit as st
import pathlib

# If you keep your helpers in functions.py (as you pasted), import them:
#   - deterministic_subsample
#   - df_to_sql_insert_statements
#   - df_to_sql_create_table (optional, if you want CREATE TABLE)
from functions import (
    deterministic_subsample,
    df_to_sql_insert_statements,
    df_to_sql_create_table,
)

st.set_page_config(page_title="Deterministic Orders Sampler", page_icon="📦", layout="wide")
st.title("📦 Deterministic Orders Sampler")

st.markdown(
    "Enter a **student_id** and sampling settings. "
    "Using a stable SHA-256 seed ensures the **same subset** for the same inputs."
)

# --- Data source section ---
st.subheader("1) Data source")
col_left, col_right = st.columns([2, 1])


Path = pathlib.Path
data_dir = Path(__file__).parent / "data"
default_csv = data_dir / "orders.csv"

with col_left:
    uploaded = st.file_uploader("Upload orders CSV (optional)", type=["csv"], help="If not provided, the app will try to load 'orders_pl.csv' from the working directory.")
    default_path = st.text_input("Or path to CSV (optional)", value=os.getenv("ORDERS_CSV", default_csv))

with col_right:
    parse_dates = st.checkbox("Parse order_date as datetime", value=True, help="Recommended for stable sorting before sampling.")

@st.cache_data(show_spinner=False)
def load_orders(file_bytes: bytes | None, path: str, parse_dates: bool) -> pd.DataFrame:
    if file_bytes is not None:
        df = pd.read_csv(io.BytesIO(file_bytes))
    else:
        if not os.path.exists(path):
            raise FileNotFoundError(f"No CSV provided and default path not found: {path}")
        df = pd.read_csv(path)

    # Ensure stable base order
    if parse_dates and "order_date" in df.columns:
        df["order_date"] = pd.to_datetime(df["order_date"])
    df = df.sort_values(["user_id", "order_date", "id"]).reset_index(drop=True)
    return df

try:
    orders_df = load_orders(uploaded.read() if uploaded else None, default_path, parse_dates)
    st.success(f"Loaded {len(orders_df):,} orders.")
    with st.expander("Preview full dataset (first 200 rows)"):
        st.dataframe(orders_df.head(200), use_container_width=True)
except Exception as e:
    st.error(str(e))
    st.stop()

# --- Form for parameters ---
st.subheader("2) Sampling parameters")
with st.form("sampling_form"):
    c1, c2, c3 = st.columns([1, 1, 1.2])

    with c1:
        student_id = st.number_input("student_id (int)", min_value=0, step=1, value=12345, help="Used as deterministic seed.")
    with c2:
        mode = st.radio("Sample by", options=["n (count)", "frac (fraction)"], horizontal=True)
    with c3:
        default_n = 100
        default_frac = 0.10

        n = None
        frac = None
        if mode == "n (count)":
            n = st.number_input("n (rows)", min_value=1, step=1, value=default_n)
        else:
            frac = st.slider("frac (0–1]", min_value=0.01, max_value=1.0, value=default_frac, step=0.01)

    st.markdown("---")
    c4, c5 = st.columns([1.2, 1])
    with c4:
        out_fmt = st.radio("Output", options=["Preview table", "Download CSV", "Download SQL INSERTs"], horizontal=False)
    with c5:
        table_name = st.text_input("SQL table name", value="orders_subset", help="Used for INSERT (and optional CREATE TABLE).")

    include_create = st.checkbox("Include CREATE TABLE statement in SQL file", value=False)

    submitted = st.form_submit_button("Generate subset", type="primary")

if submitted:
    # Deterministic sample
    try:
        subset = deterministic_subsample(orders_df, int(student_id), n=int(n) if n else None, frac=float(frac) if frac else None)
    except Exception as e:
        st.error(f"Sampling error: {e}")
        st.stop()

    st.success(f"Subset size: {len(subset):,} rows")

    if out_fmt == "Preview table":
        st.dataframe(subset, use_container_width=True)

    elif out_fmt == "Download CSV":
        csv_buf = io.StringIO()
        # Ensure ISO strings for dates so CSV is portable
        sub_for_csv = subset.copy()
        if "order_date" in sub_for_csv.columns and pd.api.types.is_datetime64_any_dtype(sub_for_csv["order_date"]):
            sub_for_csv["order_date"] = sub_for_csv["order_date"].dt.date.astype(str)
        sub_for_csv.to_csv(csv_buf, index=False)
        st.download_button(
            "Download CSV",
            data=csv_buf.getvalue(),
            file_name=f"orders_subset_{student_id}.csv",
            mime="text/csv",
        )

    else:  # Download SQL INSERTs
        parts = []
        if include_create:
            parts.append(df_to_sql_create_table(subset, table_name))
            parts.append("")  # spacer line

        # Convert datetimes to string for SQL
        sub_for_sql = subset.copy()
        for col in sub_for_sql.columns:
            if pd.api.types.is_datetime64_any_dtype(sub_for_sql[col]):
                sub_for_sql[col] = sub_for_sql[col].dt.strftime("%Y-%m-%d")

        stmts = df_to_sql_insert_statements(sub_for_sql, table_name)
        parts.extend(stmts)

        sql_text = "\n".join(parts)
        st.code(sql_text[:5000] + ("\n... [truncated]" if len(sql_text) > 5000 else ""), language="sql")

        st.download_button(
            "Download SQL (.sql)",
            data=sql_text.encode("utf-8"),
            file_name=f"orders_subset_{student_id}.sql",
            mime="application/sql",
        )

st.caption("Determinism is guaranteed by a stable base sort + SHA-256 seed derived from the integer student_id.")
