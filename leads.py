"""
leads.py
--------
Tự động phát hiện SỐ ĐIỆN THOẠI trong tin nhắn/comment của khách và lưu lại
vào file khach_hang.csv để chủ shop gọi lại chốt đơn.

Bạn KHÔNG cần sửa file này.
"""

import re
import csv
import sys
from datetime import datetime
from pathlib import Path

# Đảm bảo in tiếng Việt ra màn hình Windows không bị lỗi mã hoá
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

# File lưu khách hàng (nằm cùng thư mục)
FILE_KHACH = Path(__file__).with_name("khach_hang.csv")

# Mẫu nhận diện số điện thoại Việt Nam:
# - 10 số bắt đầu bằng 0 (vd 0987654321)
# - hoặc dạng +84 / 84 (vd +84987654321)
# Cho phép có dấu cách, chấm, gạch ngang giữa các số.
_MAU_SDT = re.compile(
    r"(?:(?:\+?84)|0)(?:[\s.\-]?\d){9}"
)


def tim_so_dien_thoai(text: str) -> str | None:
    """Trả về số điện thoại đầu tiên tìm thấy (đã làm sạch), hoặc None."""
    if not text:
        return None
    for match in _MAU_SDT.finditer(text):
        so = re.sub(r"[\s.\-]", "", match.group())
        # Chuẩn hoá về dạng 0xxxxxxxxx
        if so.startswith("+84"):
            so = "0" + so[3:]
        elif so.startswith("84") and len(so) == 11:
            so = "0" + so[2:]
        # Số điện thoại VN hợp lệ: 10 chữ số, bắt đầu bằng 0
        if len(so) == 10 and so.startswith("0"):
            return so
    return None


def luu_khach_hang(ten: str, so_dt: str, noi_dung: str, nguon: str):
    """Ghi 1 dòng khách hàng vào file CSV (tạo file + tiêu đề nếu chưa có)."""
    file_moi = not FILE_KHACH.exists()
    with FILE_KHACH.open("a", newline="", encoding="utf-8-sig") as f:
        writer = csv.writer(f)
        if file_moi:
            writer.writerow(["Thời gian", "Tên khách", "Số điện thoại", "Nguồn", "Nội dung"])
        writer.writerow([
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            ten or "",
            so_dt,
            nguon,
            noi_dung.replace("\n", " ").strip(),
        ])
    print(f"📋 ĐÃ LƯU KHÁCH: {ten} - {so_dt} ({nguon})")


def xu_ly_lead(ten: str, noi_dung: str, nguon: str) -> str | None:
    """Tìm SĐT trong nội dung, nếu có thì lưu và trả về số đó."""
    so = tim_so_dien_thoai(noi_dung)
    if so:
        luu_khach_hang(ten, so, noi_dung, nguon)
    return so


# Chạy thử nhanh: python leads.py
if __name__ == "__main__":
    test = [
        "Shop ơi cho mình hỏi giá, sđt mình 0987654321 nhé",
        "Liên hệ 098.765.4321 ạ",
        "+84912345678 gọi cho em",
        "không có số nào ở đây",
    ]
    for t in test:
        print(f"{t!r:55} -> {tim_so_dien_thoai(t)}")
