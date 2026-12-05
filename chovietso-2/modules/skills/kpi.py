import pandas as pd

def find_column(columns, candidates):
    lookup = {str(c).lower(): c for c in columns}
    for candidate in candidates:
        if candidate in lookup:
            return lookup[candidate]
    for c in columns:
        low = str(c).lower()
        if any(word in low for word in candidates):
            return c
    return None

def build_kpis(data):
    columns = list(data.columns)
    status_col = find_column(columns, ["status", "order_status"])
    revenue_col = find_column(columns, ["revenue", "sales", "amount", "total"])
    profit_col = find_column(columns, ["gross_profit", "profit"])
    order_col = find_column(columns, ["record_id", "order_id", "transaction_id", "id"])

    completed = data
    if status_col:
        completed = data[data[status_col].astype(str).str.upper().str.contains("COMPLETED|COMPLETE|SUCCESS", regex=True, na=False)]

    def total(frame, col):
        if not col:
            return None
        values = pd.to_numeric(frame[col], errors="coerce")
        return round(float(values.sum()), 2)

    revenue = total(completed, revenue_col)
    profit = total(completed, profit_col)
    margin = round(profit / revenue * 100, 2) if profit is not None and revenue not in (None, 0) else None
    avg = round(revenue / len(completed), 2) if revenue is not None and len(completed) else None
    return {
        "completed_transactions": int(len(completed)),
        "revenue": revenue,
        "gross_profit": profit,
        "gross_margin_percent": margin,
        "average_completed_transaction_value": avg,
        "detected_columns": {
            "status": str(status_col) if status_col else None,
            "revenue": str(revenue_col) if revenue_col else None,
            "profit": str(profit_col) if profit_col else None,
            "transaction_id": str(order_col) if order_col else None
        },
        "warning": "KPI chỉ được tính khi nhận diện được cột phù hợp; cần đối chiếu từ điển dữ liệu trước khi dùng làm báo cáo chính thức."
    }
