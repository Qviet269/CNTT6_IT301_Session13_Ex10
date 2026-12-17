"""Đối soát cuối ngày giữa nhật ký chuyến đi và nhật ký thanh toán của Xanh SM."""


def normalize(code):
    """Có sẵn. Mã chuyến chuẩn: bỏ khoảng trắng hai đầu, chữ in hoa."""
    return code.strip().upper()


def reconcile(trips, payments):
    """Trả dict ba danh sách: "chua_thanh_toan", "khong_co_chuyen", "thanh_toan_trung"."""
    # Dùng dict để vừa tra cứu trung bình O(1) vừa giữ thứ tự xuất hiện lần đầu
    trip_codes = {}
    for code in trips:
        trip_codes[normalize(code)] = None

    # Đếm số lần thanh toán theo từng mã chuẩn hóa, giữ thứ tự xuất hiện lần đầu
    payment_counts = {}
    for code, _ in payments:
        normalized_code = normalize(code)
        payment_counts[normalized_code] = payment_counts.get(normalized_code, 0) + 1

    # Duyệt dict trip_codes và tra cứu O(1) trong payment_counts
    chua_thanh_toan = [
        code for code in trip_codes if code not in payment_counts
    ]

    # Duyệt dict payment_counts và tra cứu O(1) trong trip_codes
    khong_co_chuyen = []
    thanh_toan_trung = []
    for code, count in payment_counts.items():
        if code not in trip_codes:
            khong_co_chuyen.append(code)
        if count >= 2:
            thanh_toan_trung.append(code)

    return {
        "chua_thanh_toan": chua_thanh_toan,
        "khong_co_chuyen": khong_co_chuyen,
        "thanh_toan_trung": thanh_toan_trung,
    }


def _format_line(label, codes):
    """Hàm phụ định dạng một dòng báo cáo đối soát."""
    body = ", ".join(codes) if codes else "không có"
    return f"{label} ({len(codes)}): {body}"


def report(result):
    """Các dòng báo cáo đối soát (list chuỗi)."""
    return [
        _format_line("Chưa thanh toán", result["chua_thanh_toan"]),
        _format_line("Thanh toán không có chuyến", result["khong_co_chuyen"]),
        _format_line("Thanh toán trùng", result["thanh_toan_trung"]),
    ]


if __name__ == "__main__":
    trips = ["CX0001", "CX0002", "cx0003 ", "CX0004", "CX0002", "CX0005"]
    payments = [("CX0001", 125000), ("CX0003", 48000), ("CX0009", 61000), ("cx0001", 125000),
                ("CX0005", 230000), ("CX0001", 125000), ("CX0009", 61000)]
    for line in report(reconcile(trips, payments)):
        print(line)
    big_trips = ["CX%06d" % i for i in range(200000)]
    big_payments = [("CX%06d" % i, 50000) for i in range(1000, 201000)]
    big = reconcile(big_trips, big_payments)
    print("Ngày lớn:", len(big["chua_thanh_toan"]), len(big["khong_co_chuyen"]), len(big["thanh_toan_trung"])) 