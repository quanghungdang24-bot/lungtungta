import pandas as pd

def build_eda(data):
    numeric = data.select_dtypes(include="number")
    stats = {}
    for column in numeric.columns:
        values = numeric[column].dropna()
        if values.empty:
            continue
        stats[str(column)] = {
            "count": int(values.count()),
            "mean": round(float(values.mean()), 3),
            "median": round(float(values.median()), 3),
            "std": round(float(values.std()), 3) if len(values) > 1 else 0,
            "min": round(float(values.min()), 3),
            "max": round(float(values.max()), 3),
            "p25": round(float(values.quantile(.25)), 3),
            "p75": round(float(values.quantile(.75)), 3)
        }
    return {"numeric_statistics": stats, "numeric_columns": list(stats.keys())}
