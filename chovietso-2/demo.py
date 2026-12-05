"""Chạy thử nhanh Agent với dữ liệu CSV của bạn."""
import os
from agent import run_agent

if __name__ == "__main__":
    folder = input("Nhập đường dẫn thư mục chứa CSV: ").strip()
    paths = [os.path.join(folder, f) for f in os.listdir(folder) if f.lower().endswith(".csv")]
    names = [os.path.basename(p) for p in paths]
    if not paths:
        print("Không tìm thấy tệp CSV.")
    else:
        result, outputs = run_agent(paths, names, os.path.join("runtime", "outputs"))
        print(result["summary"])
        print("Tệp kết quả:", outputs)
