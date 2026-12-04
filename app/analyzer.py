"""Analysis helpers for parsed log records."""
from collections import Counter
import pandas as pd
LEVEL_ORDER = ["CRITICAL", "ERROR", "WARNING", "INFO", "DEBUG", "UNPARSED"]
def records_to_dataframe(records: list[dict]) -> pd.DataFrame:
    df = pd.DataFrame(records)
    if df.empty:
        return pd.DataFrame(columns=["line_number", "timestamp", "level", "logger", "message", "raw", "parsed"])
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    return df
def summarize(df: pd.DataFrame) -> dict:
    counts = df["level"].value_counts().to_dict() if not df.empty else {}
    return {
        "total": int(len(df)),
        "errors": int(counts.get("ERROR", 0)),
        "critical": int(counts.get("CRITICAL", 0)),
        "warnings": int(counts.get("WARNING", 0)),
        "info": int(counts.get("INFO", 0)),
        "debug": int(counts.get("DEBUG", 0)),
        "unparsed": int(counts.get("UNPARSED", 0)),
        "parsed": int(df["parsed"].sum()) if not df.empty else 0,
    }
def find_top_keywords(df: pd.DataFrame, limit: int = 10) -> list[tuple[str, int]]:
    if df.empty:
        return []
    text = " ".join(df.loc[df["level"].isin(["ERROR", "CRITICAL", "WARNING"]), "message"].astype(str)).lower()
    words = [w.strip(".,:;!?()[]{}<>\"'") for w in text.split()]
    stop = {"the", "and", "for", "with", "from", "this", "that", "was", "are", "has", "have"}
    counts = Counter(w for w in words if len(w) > 3 and w not in stop)
    return counts.most_common(limit)
