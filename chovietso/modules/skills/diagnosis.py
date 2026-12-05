def diagnose(data, kpis):
    insights = []
    status_col = kpis.get("detected_columns", {}).get("status")
    if status_col and status_col in data.columns:
        statuses = data[status_col].astype(str).str.upper().value_counts().head(8)
        insights.append({
            "title": "Phân bố trạng thái đơn",
            "detail": "; ".join(f"{key}: {int(value)}" for key, value in statuses.items())
        })
    if not insights:
        insights.append({
            "title": "Chưa đủ cấu trúc để chẩn đoán",
            "detail": "Hãy tải dữ liệu giao dịch có cột trạng thái, doanh thu, thời gian, vùng hoặc kênh để phân tích sâu hơn."
        })
    insights.append({
        "title": "Giới hạn phân tích",
        "detail": "Chưa thể kết luận nguyên nhân chênh lệch Q3–Q4 nếu thiếu từ điển dữ liệu, ánh xạ schema và các bảng danh mục."
    })
    return insights
