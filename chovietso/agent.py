"""Entry point for the Chợ Việt Số Data Analytics Agent."""
from modules.skills.prepare_data import prepare_data
from modules.skills.eda import build_eda
from modules.skills.kpi import build_kpis
from modules.skills.diagnosis import diagnose

def run_agent(paths, names, output_dir):
    clean, quarantine, duplicates, quality = prepare_data(paths, names, output_dir)
    eda = build_eda(clean)
    kpis = build_kpis(clean)
    diagnosis = diagnose(clean, kpis)
    summary = {
        "input_rows": quality["input_rows"],
        "clean_rows": quality["clean_rows"],
        "quarantine_rows": quality["quarantine_rows"],
        "duplicate_rows": quality["duplicate_rows"]
    }
    return {
        "summary": summary,
        "quality": quality,
        "eda": eda,
        "kpis": kpis,
        "diagnosis": diagnosis,
        "notes": [
            "Các phép tính được thực hiện trên những cột có thể nhận diện từ tệp CSV.",
            "Để tính KPI chính xác theo đề DA301, cần cung cấp DATA_DICTIONARY.md và schema_mapping.json.",
            "Không tự điền mã, ngày hoặc giá trị còn thiếu; dòng thiếu khóa định danh được đưa vào quarantine."
        ]
    }, {
        "clean": clean.attrs["clean_path"],
        "quarantine": clean.attrs["quarantine_path"],
        "duplicates": clean.attrs["duplicates_path"]
    }
