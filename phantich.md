# PHÂN TÍCH VÀ THIẾT KẾ — VNPAY RECONCILIATION CLI

## 1. Input / Output từng chức năng & Edge Cases

Mỗi giao dịch có dạng `[ma_gd, so_tien]` (ví dụ `["VP1001", 120000]`). Hai sổ là danh sách các giao dịch: `sys_book` (hệ thống) và `bank_book` (ngân hàng).

| Chức năng / Bẫy | Input | Output / Hành vi mong đợi |
| :--- | :--- | :--- |
| **Chức năng 1: Xem tóm tắt** | `sys_book`, `bank_book` | In 2 dòng: số lượng giao dịch và tổng tiền (định dạng dấu chấm phân tách nghìn, đơn vị `đ`) của từng sổ. Không làm đổi sổ. |
| **Chức năng 2: Thêm giao dịch** | Sổ đích (1: Hệ thống, 2: Ngân hàng), mã GD, số tiền | Hợp lệ: thêm `[ma_gd, so_tien]` vào cuối sổ đích, báo thành công. Không hợp lệ: giữ nguyên sổ, trả/in thông báo lỗi đúng quy định của `add_tx`. |
| **Chức năng 3: Đối soát** | `sys_book`, `bank_book`, lựa chọn giải pháp (1 hoặc 2) | In 3 dòng: `Chỉ có ở hệ thống:`, `Chỉ có ở ngân hàng:`, `Lệch số tiền:`. Mã GD sắp xếp tăng dần; nhóm rỗng in `(không có)`. Không làm đổi hai sổ. |
| **Chức năng 4: Đo so sánh** | `n` lần lượt `1000, 2000, 4000` (qua `make_big_books`) | In bảng thời gian thực thi (ms) của `reconcile_v1` và `reconcile_v2` qua `timeit`, kèm tỉ lệ tăng so với `n` trước đó (từ `n = 2000`). |
| **Chức năng 5: Thoát** | Lựa chọn `5` ở menu chính | In `Đã lưu biên bản đối soát. Tạm biệt!` và kết thúc vòng lặp chương trình. |
| **Bẫy 1: Khác thứ tự** | Hai sổ chứa cùng mã GD ở vị trí khác nhau | Vẫn khớp đúng mã GD và phát hiện chính xác lệch tiền nếu số tiền khác nhau. |
| **Bẫy 2: Sổ rỗng** | Một hoặc cả hai sổ là `[]` | Sổ rỗng không tạo lỗi; toàn bộ giao dịch sổ kia (nếu có) rơi vào nhóm "chỉ có ở ..."; "Lệch số tiền" là `(không có)`. |
| **Bẫy 3: Thêm giao dịch sai** | Sai định dạng mã (không phải `VP` + ít nhất 4 chữ số), trùng mã trong sổ đích, hoặc tiền không phải số nguyên dương (`<= 0`, không phải `int`) | Từ chối thêm, giữ nguyên sổ, báo lỗi theo docstring của `add_tx`. |
| **Bẫy 4: Không làm đổi sổ** | Sau khi chạy chức năng 1, 3, 4 | Thứ tự phần tử ban đầu trong `sys_book` và `bank_book` giữ nguyên. |
| **Bẫy 5: Menu sai** | Nhập sai ở menu chính (khác `1..5`, chữ, rỗng) hoặc menu phụ (khác `1..2`, chữ, rỗng) | Menu chính: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`. Menu phụ: `Lựa chọn không hợp lệ.`. Không thoát đột ngột. |

---

## 2. Luồng chương trình chính

1. Khởi tạo bản sao hai sổ từ `make_books()` (để bảo toàn dữ liệu gốc).
2. Vòng lặp menu chính:
   - Hiển thị 5 chức năng, đọc lựa chọn.
   - Nếu lựa chọn không hợp lệ -> in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` và quay lại đầu vòng lặp.
   - `1`: Gọi hàm tính số lượng & tổng tiền của hai sổ, in ra 2 dòng tóm tắt.
   - `2`: Hiển thị menu phụ chọn sổ (`1` Hệ thống, `2` Ngân hàng). Kiểm tra lựa chọn menu phụ (sai -> in `Lựa chọn không hợp lệ.`). Nhập mã giao dịch và số tiền, gọi `add_tx(...)`.
   - `3`: Hiển thị menu phụ chọn giải pháp (`1` Giải pháp 1, `2` Giải pháp 2). Kiểm tra lựa chọn menu phụ (sai -> in `Lựa chọn không hợp lệ.`). Gọi `reconcile_v1` hoặc `reconcile_v2` trên bản sao/không làm đổi sổ, in kết quả 3 nhóm.
   - `4`: Gọi hàm benchmark với `n = 1000, 2000, 4000` dùng `timeit`, in bảng kết quả.
   - `5`: In `Đã lưu biên bản đối soát. Tạm biệt!` và thoát.

---

