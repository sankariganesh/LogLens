
from __future__ import annotations
import sys
from pathlib import Path
import logging
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
import pandas as pd
import plotly.express as px
import streamlit as st
from app.parser import parse_text
from app.analyzer import (
    records_to_dataframe,
    summarize,
    find_top_keywords
)
from app.database import (
    initialize_database,
    save_analysis,
    get_history
)
from app.utils import configure_logging
st.set_page_config(
    page_title="LogLens | Smart Log Analyzer",
    page_icon="🔎",
    layout="wide",
    initial_sidebar_state="expanded"
)
logger = configure_logging()
initialize_database()
st.markdown("""
<style>
.block-container {
    padding-top: 1.6rem;
    padding-bottom: 2rem;
}
[data-testid="stMetric"] {
    background: #111827;
    border: 1px solid #263449;
    padding: 15px;
    border-radius: 12px;
}
div[data-testid="stDataFrame"] {
    border: 1px solid #263449;
    border-radius: 10px;
}
.small-muted {
    color: #9CA3AF;
    font-size: 0.9rem;
}
</style>
""", unsafe_allow_html=True)
st.title("🔎 LogLens")
st.caption(
    "Smart Log Analyzer · Turn raw application logs into useful insights"
)
with st.sidebar:
    st.header("📂 Analyze logs")

    uploaded = st.file_uploader(
        "Upload a log file",
        type=["log", "txt"]
    )
    st.markdown("---")
    st.markdown("**Supported levels**")
    st.caption("DEBUG · INFO · WARNING · ERROR · CRITICAL")

    st.markdown("---")
    st.caption(
        "Tip: Upload a UTF-8 .log or .txt file. "
        "Each line is analyzed independently."
    )
SAMPLE = """2026-12-04 09:00:01 - api - INFO - Server started on port 8000
2026-12-04 09:01:12 - auth - INFO - User login successful
2026-12-04 09:02:03 - database - WARNING - Database response time is high
2026-12-04 09:03:18 - payment - ERROR - Payment gateway connection timeout
2026-12-04 09:04:22 - api - INFO - GET /health returned 200
2026-12-04 09:05:31 - database - CRITICAL - Database connection pool exhausted
2026-12-04 09:06:05 - auth - WARNING - Multiple failed login attempts
2026-12-04 09:07:44 - payment - ERROR - Transaction failed for order 1042
2026-12-04 09:08:10 - worker - DEBUG - Retry queue checked
2026-12-04 09:09:00 - api - INFO - Request completed in 120ms
Unstructured legacy log entry: worker restarted
"""
if "records" not in st.session_state:
    st.session_state.records = []
    st.session_state.filename = ""
col_a, col_b = st.columns([1, 1])
with col_a:
    if st.button(
        "✨ Load demo log",
        use_container_width=True
    ):
        st.session_state.records = parse_text(SAMPLE)
        st.session_state.filename = "demo_application.log"

        logger.info("Loaded demo log file")
with col_b:
    st.download_button(
        "⬇️ Download sample log",
        SAMPLE,
        file_name="sample_application.log",
        mime="text/plain",
        use_container_width=True
    )
if uploaded is not None:
    try:
        if uploaded.size > 5 * 1024 * 1024:
            st.error(
                "File is larger than 5 MB. "
                "Please upload a smaller log file."
            )
        else:
            content = uploaded.getvalue().decode("utf-8-sig")
            new_records = parse_text(content)
            if (
                st.session_state.filename != uploaded.name
                or st.session_state.records == []
            ):
                st.session_state.records = new_records
                st.session_state.filename = uploaded.name
                logger.info(
                    "Uploaded and parsed %s (%d lines)",
                    uploaded.name,
                    len(new_records)
                )
    except UnicodeDecodeError:
        st.error(
            "Could not read this file as UTF-8. "
            "Save it as UTF-8 and upload again."
        )
        logger.exception(
            "Invalid text encoding during upload"
        )
    except Exception as exc:
        st.error(f"Unable to process this file: {exc}")
        logger.exception(
            "Unexpected upload processing error"
        )
records = st.session_state.records
if not records:
    st.info(
        "Upload a .log or .txt file, "
        "or load the demo log to explore LogLens."
    )
    st.markdown("### What LogLens can do")
    c1, c2, c3 = st.columns(3)
    c1.markdown(
        "**📊 Analyze**\n\nCount log levels and spot errors."
    )
    c2.markdown(
        "**🔍 Investigate**\n\nSearch and filter individual entries."
    )
    c3.markdown(
        "**💾 Preserve**\n\nSave analysis summaries in SQLite."
    )

    st.stop()
df = records_to_dataframe(records)
summary = summarize(df)
level_counts = df["level"].value_counts().to_dict()
st.markdown(
    f"#### Current file: `{st.session_state.filename}`"
)
m1, m2, m3, m4, m5 = st.columns(5)
m1.metric("Total lines", f"{summary['total']:,}")
m2.metric("Errors", f"{summary['errors']:,}")
m3.metric("Critical", f"{summary['critical']:,}")
m4.metric("Warnings", f"{summary['warnings']:,}")
m5.metric("Unparsed", f"{summary['unparsed']:,}")
tab_overview, tab_logs, tab_history = st.tabs(
    [
        "📈 Overview",
        "📄 Log Explorer",
        "🗂️ Analysis History"
    ]
)
with tab_overview:
    left, right = st.columns(2)
    with left:
        st.subheader("Log level distribution")
        chart_df = pd.DataFrame({
            "Level": list(level_counts.keys()),
            "Count": list(level_counts.values())
        })
        if not chart_df.empty:
            fig = px.pie(
                chart_df,
                names="Level",
                values="Count",
                hole=0.55,
                color="Level",
                color_discrete_map={
                    "CRITICAL": "#991B1B",
                    "ERROR": "#EF4444",
                    "WARNING": "#F59E0B",
                    "INFO": "#3B82F6",
                    "DEBUG": "#8B5CF6",
                    "UNPARSED": "#6B7280"
                }
            )
            fig.update_layout(
                margin=dict(t=15, b=15, l=10, r=10),
                legend_title_text=""
            )
            st.plotly_chart(
                fig,
                use_container_width=True
            )
    with right:
        st.subheader("Entries over time")
        timed = df.dropna(
            subset=["timestamp"]
        ).copy()
        if not timed.empty:
            timed["Minute"] = (
                timed["timestamp"].dt.floor("min")
            )
            timeline = (
                timed.groupby(["Minute", "level"])
                .size()
                .reset_index(name="Count")
            )
            fig = px.line(
                timeline,
                x="Minute",
                y="Count",
                color="level",
                markers=True
            )
            fig.update_layout(
                margin=dict(t=15, b=15, l=10, r=10),
                legend_title_text=""
            )
            st.plotly_chart(
                fig,
                use_container_width=True
            )
        else:

            st.info(
                "No recognized timestamps found in this file."
            )
    st.subheader(
        "Frequent terms in warnings and failures"
    )
    keywords = find_top_keywords(df)
    if keywords:
        st.dataframe(
            pd.DataFrame(
                keywords,
                columns=["Keyword", "Occurrences"]
            ),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.caption(
            "No frequent terms found in warning/error messages."
        )
    st.caption(
        f"Successfully parsed: "
        f"{summary['parsed']} of {summary['total']} lines."
    )
with tab_logs:
    st.subheader("Search and filter logs")
    f1, f2, f3 = st.columns([1, 1, 2])
    with f1:
        levels = sorted(
            df["level"].dropna().unique().tolist()
        )
        selected_levels = st.multiselect(
            "Log level",
            levels,
            default=levels
        )
    with f2:
        only_unparsed = st.checkbox(
            "Show only unparsed lines"
        )
    with f3:
        keyword = st.text_input(
            "Search message or raw line",
            placeholder="e.g. timeout"
        )
    if only_unparsed:
        filtered = df[
            df["parsed"].eq(False)
        ].copy()

    else:
        filtered = df[
            df["level"].isin(selected_levels)
        ].copy()
    if keyword.strip():
        mask = (
            filtered["raw"].str.contains(
                keyword,
                case=False,
                na=False,
                regex=False
            )
            |
            filtered["message"].str.contains(
                keyword,
                case=False,
                na=False,
                regex=False
            )
        )
        filtered = filtered[mask]
    display = filtered.copy()
    display["timestamp"] = (
        display["timestamp"]
        .astype(str)
        .replace("NaT", "")
    )
    st.caption(
        f"Showing {len(display)} of {len(df)} entries"
    )
    st.dataframe(
        display[
            [
                "line_number",
                "timestamp",
                "level",
                "logger",
                "message",
                "parsed"
            ]
        ],
        use_container_width=True,
        hide_index=True,
        height=420
    )
    csv_data = filtered.to_csv(
        index=False
    ).encode("utf-8")
    st.download_button(
        "⬇️ Export filtered logs as CSV",
        csv_data,
        file_name="loglens_filtered_logs.csv",
        mime="text/csv"
    )
    if st.button(
        "💾 Save this analysis to history",
        type="primary"
    ):
        try:
            analysis_id = save_analysis(
                st.session_state.filename,
                summary,
                level_counts
            )
            logger.info(
                "Saved analysis %s to database",
                analysis_id
            )
            st.success(
                f"Analysis saved successfully (ID: {analysis_id})."
            )
        except Exception:
            logger.exception(
                "Could not save analysis"
            )
            st.error(
                "Could not save analysis. Check the application log."
            )
with tab_history:
    st.subheader("Previous analyses")
    history = get_history()
    if history:
        hist_df = pd.DataFrame(history)
        hist_df = hist_df[
            [
                "id",
                "filename",
                "analyzed_at",
                "total_lines",
                "error_count",
                "critical_count",
                "warning_count",
                "unparsed_count"
            ]
        ]
        hist_df.columns = [
            "ID",
            "Filename",
            "Analyzed at",
            "Total lines",
            "Errors",
            "Critical",
            "Warnings",
            "Unparsed"
        ]
        st.dataframe(
            hist_df,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info(
            "No saved analyses yet. "
            "Go to Log Explorer and save your current analysis."
        )
st.markdown("---")
st.markdown(
    '<p class="small-muted">'
    'LogLens · Python Capstone Project · Local log analysis only'
    '</p>',
    unsafe_allow_html=True
)
