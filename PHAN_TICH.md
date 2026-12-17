# Phân tích và thiết kế: đối soát chuyến và thanh toán

## 1. Input / Output

| Hàm / phương thức | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `reconcile(trips, payments)` | `trips`: `list[str]` (danh sách mã chuyến). `payments`: `list[tuple[str, int/float]]` (danh sách cặp mã chuyến, số tiền). | `dict[str, list[str]]` gồm 3 khóa: `"chua_thanh_toan"`, `"khong_co_chuyen"`, `"thanh_toan_trung"`. Mỗi danh sách chứa mã chuyến đã chuẩn hóa, giữ đúng thứ tự xuất hiện lần đầu và không trùng lặp. | - **Bẫy 1 (Chuyến gửi lại):** Mã lặp trong `trips` chỉ được ghi nhận 1 lần.<br>- **Bẫy 2 (Thanh toán trùng):** Mã có $\ge 2$ thanh toán chỉ xuất hiện 1 lần trong `"thanh_toan_trung"`; nếu không có trong `trips` thì xuất hiện ở cả `"khong_co_chuyen"` và `"thanh_toan_trung"`.<br>- **Bẫy 3 (Mã khác kiểu):** Chữ thường/khoảng trắng được chuẩn hóa qua `normalize()` trước khi lưu và so khớp.<br>- **Bẫy 4 (Dữ liệu rỗng):** Trả về các list rỗng `[]` tương ứng với khóa không có phần tử.<br>- **Bẫy 5 (Ngày lớn):** Chạy hoàn tất 200.000 phần tử/nguồn trong dưới 2 giây. |
| `report(result)` | `result`: `dict[str, list[str]]` (kết quả trả về từ hàm `reconcile`). | `list[str]` gồm 3 dòng chuỗi theo định dạng:<br>`Chưa thanh toán (N): M1, M2`<br>`Thanh toán không có chuyến (N): M1, M2`<br>`Thanh toán trùng (N): M1, M2` | - **Bẫy 4 (Danh sách rỗng):** Nếu list tương ứng rỗng (`N = 0`), phần sau dấu hai chấm ghi `"không có"` (ví dụ: `"Chưa thanh toán (0): không có"`). |

## 2. Chạy tay reconcile của kịch bản

Dữ liệu kịch bản:
- `trips = ["CX0001", "CX0002", "cx0003 ", "CX0004", "CX0002", "CX0005"]`
- `payments = [("CX0001", 125000), ("CX0003", 48000), ("CX0009", 61000), ("cx0001", 125000), ("CX0005", 230000), ("CX0001", 125000), ("CX0009", 61000)]`

| Bước | `trip_set` (lưu mã chuyến duy nhất theo thứ tự) | `payment_counts` (đếm số lần thanh toán theo thứ tự) | Kết quả 3 danh sách đầu ra |
|---|---|---|---|
| **Sau khi duyệt `trips`** | `{"CX0001": None, "CX0002": None, "CX0003": None, "CX0004": None, "CX0005": None}` (hoặc `trip_order` + `trip_set` tách biệt) | `{}` | Chưa tổng hợp |
| **Sau khi duyệt `payments`** | `{"CX0001": None, "CX0002": None, "CX0003": None, "CX0004": None, "CX0005": None}` | `{"CX0001": 3, "CX0003": 1, "CX0009": 2, "CX0005": 1}` | - `chua_thanh_toan`: `["CX0002", "CX0004"]`<br>- `khong_co_chuyen`: `["CX0009"]`<br>- `thanh_toan_trung`: `["CX0001", "CX0009"]` |

## 3. Thiết kế cấu trúc phụ

Để đạt hiệu năng tra cứu trung bình $O(1)$ đồng thời giữ nguyên thứ tự xuất hiện lần đầu (từ Python 3.7+, `dict` bảo toàn thứ tự chèn khóa), sử dụng các cấu trúc sau:

1. **`trip_codes` (`dict[str, None]`):** Lưu các mã chuyến đã chuẩn hóa từ `trips` làm khóa (giá trị `None` để tiết kiệm bộ nhớ). Đóng vai trò vừa là tập hợp chống trùng lặp khi chuyến bị gửi lại, vừa giữ thứ tự xuất hiện lần đầu trong `trips`, vừa hỗ trợ tra cứu `code in trip_codes` với độ phức tạp $O(1)$.
2. **`payment_counts` (`dict[str, int]`):** Lưu mã chuyến đã chuẩn hóa từ `payments` làm khóa và số lần xuất hiện thanh toán làm giá trị. Đóng vai trò giữ thứ tự xuất hiện lần đầu trong `payments`, đếm số giao dịch của từng mã và hỗ trợ tra cứu `code in payment_counts` với độ phức tạp $O(1)$.
3. **Ba `list[str]` đầu ra** (`chua_thanh_toan`, `khong_co_chuyen`, `thanh_toan_trung`): Được tạo bằng cách duyệt tuần tự qua khóa của `trip_codes` và `payment_counts`.

## 4. Vì sao không dùng list(set(...))

- Kiểu `set` trong Python là cấu trúc bảng băm không có thứ tự (unordered). Khi gọi `list(set(...))`, thứ tự các phần tử phụ thuộc vào giá trị băm (`hash`) tại thời điểm chạy, làm mất hoàn toàn thứ tự thời gian xuất hiện trong dữ liệu gốc.
- **Ví dụ:** Với kịch bản gốc, thứ tự đúng của `"chua_thanh_toan"` phải là `["CX0002", "CX0004"]`. Nếu dùng `list(set({"CX0002", "CX0004"}))`, kết quả có thể bị đảo thành `["CX0004", "CX0002"]`, khiến bộ phận tài xế xử lý sai thứ tự thời gian.

## 5. Chi phí nếu tra trên list

- Nếu kiểm tra `"code in payment_list"` bằng `list` thay vì `dict`/`set`, mỗi lần tra cứu tốn $O(M)$ phép so sánh trong trường hợp xấu nhất (hoặc trung bình $M/2$ khi phần tử tồn tại và $M$ khi không tồn tại).
- Với $N = 200.000$ chuyến và $M = 200.000$ thanh toán:
  $$\text{Số phép so sánh} \approx N \times M = 200.000 \times 200.000 = 40.000.000.000 \text{ (40 tỷ phép so sánh)}$$
- Với Python (tốc độ xử lý vài chục triệu phép so sánh/giây), cách làm này mất hàng chục phút đến hàng giờ, vi phạm nghiêm trọng giới hạn 2 giây.

## 6. Bộ dữ liệu thử

| Đầu vào `(trips, payments)` | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| **1. Kịch bản chuẩn:**<br>`trips = ["CX0001", "CX0002", "cx0003 ", "CX0004", "CX0002", "CX0005"]`<br>`payments = [("CX0001", 125000), ("CX0003", 48000), ("CX0009", 61000), ("cx0001", 125000), ("CX0005", 230000), ("CX0001", 125000), ("CX0009", 61000)]` | `chua_thanh_toan`: `["CX0002", "CX0004"]`<br>`khong_co_chuyen`: `["CX0009"]`<br>`thanh_toan_trung`: `["CX0001", "CX0009"]` | Khớp 100% |
| **2. Bẫy 1 (Chuyến gửi lại):**<br>`trips = ["CX1", "CX1", "CX1"]`, `payments = []` | `chua_thanh_toan`: `["CX1"]`<br>`khong_co_chuyen`: `[]`<br>`thanh_toan_trung`: `[]` | Khớp 100% |
| **3. Bẫy 2 (Thanh toán trùng không có chuyến):**<br>`trips = []`, `payments = [("CX7", 10000), ("CX7", 10000), ("CX7", 10000)]` | `chua_thanh_toan`: `[]`<br>`khong_co_chuyen`: `["CX7"]`<br>`thanh_toan_trung`: `["CX7"]` | Khớp 100% |
| **4. Bẫy 3 (Mã khác kiểu):**<br>`trips = ["  a "]`, `payments = [("A", 1)]` | `chua_thanh_toan`: `[]`<br>`khong_co_chuyen`: `[]`<br>`thanh_toan_trung`: `[]`<br>Báo cáo dòng 1: `"Chưa thanh toán (0): không có"` | Khớp 100% |
| **5. Bẫy 4 (Dữ liệu rỗng):**<br>`trips = []`, `payments = []` | `chua_thanh_toan`: `[]`<br>`khong_co_chuyen`: `[]`<br>`thanh_toan_trung`: `[]`<br>Cả 3 dòng báo cáo đều ghi `"(0): không có"` | Khớp 100% |
| **6. Bẫy 5 (Ngày lớn):**<br>`trips = ["CX%06d" % i for i in range(200000)]`<br>`payments = [("CX%06d" % i, 50000) for i in range(1000, 201000)]` | `len(chua_thanh_toan) == 1000` (bắt đầu bằng `"CX000000"`)<br>`len(khong_co_chuyen) == 1000`<br>`thanh_toan_trung == []`<br>Thời gian chạy < 2 giây | `Ngày lớn: 1000 1000 0` (đạt < 2 giây) |

## 7. Độ phức tạp

Gọi $N = \text{len}(\text{trips})$, $M = \text{len}(\text{payments})$.

| Hàm | Thời gian | Bộ nhớ phụ |
|---|---|---|
| `normalize(code)` | $O(L)$ với $L$ là độ dài chuỗi mã chuyến (coi như $O(1)$ do độ dài mã chuyến ngắn và cố định). | $O(L)$ |
| `reconcile(trips, payments)` | $O(N + M)$ trung bình. Duyệt `trips` tốn $O(N)$, duyệt `payments` tốn $O(M)$, mọi thao tác thêm và tra cứu trên `dict` tốn $O(1)$ trung bình. | $O(N + M)$ để lưu `trip_codes`, `payment_counts` và 3 danh sách kết quả. |
| `report(result)` | $O(K)$ với $K$ là tổng số mã trong 3 danh sách kết quả ($K \le N + 2M$). | $O(K)$ để tạo chuỗi nối bằng `", ".join(...)`. |