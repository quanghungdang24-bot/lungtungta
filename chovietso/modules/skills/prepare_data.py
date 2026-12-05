import os
import pandas as pd

def prepare_data(paths, names, output_dir):
    os.makedirs(output_dir, exist_ok=True)
    frames = []
    input_rows = 0
    for path, name in zip(paths, names):
        try:
            frame = pd.read_csv(path, low_memory=False)
        except Exception as exc:
            raise ValueError(f"Không đọc được {name}: {exc}")
        frame["_source_file"] = name
        frame["_source_row"] = range(2, len(frame) + 2)
        input_rows += len(frame)
        frames.append(frame)

    if not frames:
        raise ValueError("Không có dữ liệu để xử lý.")
    data = pd.concat(frames, ignore_index=True, sort=False)
    original_columns = [c for c in data.columns if not c.startswith("_source_")]

    # Duplicate rows are detected across original business columns only.
    duplicate_mask = data.duplicated(subset=original_columns, keep="first")
    duplicates = data.loc[duplicate_mask].copy()
    duplicates["quarantine_reason"] = "Bản ghi trùng nội dung"
    unique = data.loc[~duplicate_mask].copy()

    # Do not invent identifiers: if a likely identifier exists, quarantine missing IDs.
    id_candidates = [c for c in unique.columns if c.lower() in
                     {"record_id", "order_id", "transaction_id", "id"}]
    if id_candidates:
        id_col = id_candidates[0]
        missing_id = unique[id_col].isna() | (unique[id_col].astype(str).str.strip() == "")
        quarantine = unique.loc[missing_id].copy()
        quarantine["quarantine_reason"] = f"Thiếu khóa định danh: {id_col}"
        clean = unique.loc[~missing_id].copy()
    else:
        quarantine = unique.iloc[0:0].copy()
        quarantine["quarantine_reason"] = pd.Series(dtype=str)
        clean = unique.copy()

    # Preserve valid outliers; do not delete them based on size.
    clean_path = os.path.join(output_dir, "clean.csv")
    quarantine_path = os.path.join(output_dir, "quarantine.csv")
    duplicates_path = os.path.join(output_dir, "duplicates.csv")
    clean.to_csv(clean_path, index=False, encoding="utf-8-sig")
    quarantine.to_csv(quarantine_path, index=False, encoding="utf-8-sig")
    duplicates.to_csv(duplicates_path, index=False, encoding="utf-8-sig")

    quality = {
        "input_rows": int(input_rows),
        "clean_rows": int(len(clean)),
        "quarantine_rows": int(len(quarantine)),
        "duplicate_rows": int(len(duplicates)),
        "reconciled": int(input_rows) == int(len(clean) + len(quarantine) + len(duplicates)),
        "columns": original_columns,
        "missing_by_column": {
            str(c): int(data[c].isna().sum()) for c in original_columns
        },
        "source_trace_columns": ["_source_file", "_source_row", "quarantine_reason"]
    }
    clean.attrs["clean_path"] = clean_path
    clean.attrs["quarantine_path"] = quarantine_path
    clean.attrs["duplicates_path"] = duplicates_path
    return clean, quarantine, duplicates, quality
