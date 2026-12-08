# Phân tích và thiết kế: minigame Shopee

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1. Ghi lượt tham gia** | Chọn `'1'` (`str`); mã người dùng `text` (`str` số nguyên từ `0` đến `999999`, có thể gõ đủ 6 chữ số như `'000999'` hoặc ít hơn như `'3'`) | Thêm mã vào cuối `turns` và in `Đã ghi lượt của <mã 6 chữ số>. Tổng <tổng_lượt> lượt.` (vd `Đã ghi lượt của 000999. Tổng 9 lượt.`). | - **Bẫy 2 (mã biên `0`, `999999`, `000003`)**: hợp lệ, lưu là `0`, `999999`, `3` và in đủ 6 chữ số.<br>- **Bẫy 5 (vượt `999999`, có chữ, âm, trống)**: `Lỗi: Mã người dùng phải là số từ 0 đến 999999` (không ghi lượt, không dừng chương trình). |
| **2. Danh sách người chơi** | Chọn `'2'` (`str`); chọn giải pháp `'1'` hoặc `'2'` (`str`) | `<k> người chơi: <tối đa 10 mã đầu, mỗi mã 6 chữ số>` (vd `5 người chơi: 100245, 532001, 777777, 000003, 888120`). | - **Bẫy 1 (trùng lượt)**: `100245` ở lượt 1, 3, 6 chỉ xuất hiện 1 lần ở vị trí đầu.<br>- **Bẫy 3 (danh sách rỗng)**: trả `[]`, in `0 người chơi.`.<br>- **Bẫy 4 (300.000 lượt)**: Giải pháp 2 xong dưới 1 giây (~35 ms).<br>- **Bẫy 5 (menu phụ sai, vd `'3'`)**: `Lựa chọn không hợp lệ.` và quay lại menu chính. |
| **3. Số lượt của một người** | Chọn `'3'` (`str`); mã người dùng (`str` hợp lệ `0..999999`) | `<mã 6 chữ số> đã lắc <số_lượt> lượt.` (vd `100245 đã lắc 3 lượt.`; mã chưa tham gia trả `0 lượt`). | **Bẫy 5 (mã sai, vd `'x'`, `'-5'`, `'1000000'`)**: `Lỗi: Mã người dùng phải là số từ 0 đến 999999`. |
| **4. Đo so sánh hai giải pháp** | Chọn `'4'` (`str`) | Bảng `n \| giải pháp 1 (ms) \| giải pháp 2 (ms)` cho `n = 2.000, 4.000, 8.000` (1 chữ số thập phân). | Tạo dữ liệu `make_big_turns(n)` trước khi đo `timeit` để đo thuần thời gian chạy của từng hàm. |
| **5. Thoát** | Chọn `'5'` (`str`) | `Đã khóa minigame. Tạm biệt!` và thoát vòng lặp. | — |
| **Menu chính sai** | Chuỗi khác `'1'..'5'` (vd `'x'`, `''`) | — | **Bẫy 5**: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình

1. Khởi tạo danh sách lượt mẫu `turns = make_turns()` (8 lượt ban đầu).
2. Lặp vô hạn (`while True`):
   - Gọi `show_menu()` và đọc `choice = input("Chọn chức năng (1-5): ").strip()`.
   - Nếu `choice == "1"`: đọc mã người dùng, gọi `add_turn(turns, text)` trong `try ... except ValueError`. Hợp lệ in `Đã ghi lượt của <mã:06d>. Tổng <len(turns)> lượt.`; sai in `Lỗi: <thông báo>`.
   - Nếu `choice == "2"`: in menu phụ `1. Giải pháp 1  2. Giải pháp 2`, đọc `method`. Nếu `method` khác `"1"` và `"2"`, in `Lựa chọn không hợp lệ.` rồi quay lại đầu vòng lặp. Ngược lại gọi `unique_v1(turns)` hoặc `unique_v2(turns)`, lấy tối đa 10 mã đầu định dạng 6 chữ số để in `<k> người chơi: ...`.
   - Nếu `choice == "3"`: đọc và kiểm tra mã người dùng qua `parse_user_id(...)`. Hợp lệ gọi `count_turns(turns, user_id)` và in `<mã:06d> đã lắc <số_lượt> lượt.`; sai in `Lỗi: <thông báo>`.
   - Nếu `choice == "4"`: gọi `benchmark((2000, 4000, 8000))` và in bảng thời gian `ms`.
   - Nếu `choice == "5"`: in `Đã khóa minigame. Tạm biệt!` và `break`.
   - Ngược lại: in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.`.

## 3. Hai giải pháp

### Giải pháp 1

- **Ý tưởng:** Duyệt lần lượt từng mã `user` trong `turns`. Với mỗi mã, kiểm tra xem nó đã nằm trong danh sách kết quả `result` chưa bằng toán tử `in` (dò tuyến tính từ đầu `result`). Nếu chưa có thì thêm vào cuối `result`. Cách này giữ nguyên thứ tự lượt đầu tiên và không làm thay đổi `turns`.
- **Minh họa trên 8 lượt mẫu** `[100245, 532001, 100245, 777777, 532001, 100245, 3, 888120]`:
  ```text
  Lượt 1 (100245): dò [] -> chưa có -> result = [100245]
  Lượt 2 (532001): dò [100245] (1 bước) -> chưa có -> result = [100245, 532001]
  Lượt 3 (100245): dò [100245, 532001] -> thấy ở vị trí 0 -> bỏ qua
  Lượt 4 (777777): dò [100245, 532001] (2 bước) -> chưa có -> result = [100245, 532001, 777777]
  Lượt 5 (532001): dò [...] -> thấy ở vị trí 1 -> bỏ qua
  Lượt 6 (100245): dò [...] -> thấy ở vị trí 0 -> bỏ qua
  Lượt 7 (000003): dò [100245, 532001, 777777] (3 bước) -> chưa có -> result = [100245, 532001, 777777, 3]
  Lượt 8 (888120): dò 4 phần tử -> chưa có -> result = [100245, 532001, 777777, 3, 888120]
  ```
- **Mã giả:**
  ```text
  hàm unique_v1(turns):
      result = []
      với mỗi user trong turns:
          nếu user không nằm trong result:
              thêm user vào result
      trả về result
  ```
- **Số phần tử Giải pháp 1 xét trong trường hợp xấu nhất:** Khi toàn bộ `n` lượt đều là `n` người chơi khác nhau (không trùng ai), phần tử thứ `i` (`0 <= i < n`) phải dò qua cả `i` phần tử đang có trong `result`, tổng cộng xét `0 + 1 + ... + (n - 1) = n(n - 1) / 2` phần tử (`O(n²)`). Với `n = 300.000`, con số này lên tới gần `45 tỷ` phép so sánh.

### Giải pháp 2

- **Cơ sở của giải pháp:** Giải pháp dựa vào ràng buộc nghiệp vụ rằng **mã người dùng là số nguyên không âm nằm trong miền cố định và đủ nhỏ (`0` đến `MAX_ID = 999999`)**. Nhờ đó, thay vì dùng `dict`/`set` (bị cấm) hay dò lại danh sách kết quả, ta dùng chính giá trị `user` làm **chỉ số trực tiếp (direct addressing)** của một mảng đánh dấu `seen` kiểu `list` có kích thước `1.000.000`.
- **Ý tưởng:** Khởi tạo `seen = [False] * (MAX_ID + 1)`. Duyệt `turns` đúng một lượt từ trái sang phải: tại mỗi `user`, kiểm tra `seen[user]` trong `O(1)`. Nếu là `False`, đánh dấu `seen[user] = True` và thêm `user` vào `result`.
- **Minh họa trên 8 lượt mẫu:**
  ```text
  Khởi tạo seen[0..999999] = False, result = []
  Lượt 1 (100245): seen[100245] là False -> đặt True, result = [100245]
  Lượt 2 (532001): seen[532001] là False -> đặt True, result = [100245, 532001]
  Lượt 3 (100245): seen[100245] là True  -> bỏ qua (O(1))
  Lượt 4 (777777): seen[777777] là False -> đặt True, result = [100245, 532001, 777777]
  Lượt 5 (532001): seen[532001] là True  -> bỏ qua (O(1))
  Lượt 6 (100245): seen[100245] là True  -> bỏ qua (O(1))
  Lượt 7 (000003): seen[3]      là False -> đặt True, result = [100245, 532001, 777777, 3]
  Lượt 8 (888120): seen[888120] là False -> đặt True, result = [100245, 532001, 777777, 3, 888120]
  ```
- **Mã giả:**
  ```text
  hàm unique_v2(turns):
      nếu turns rỗng:
          trả về []
      seen = [False] * (MAX_ID + 1)
      result = []
      với mỗi user trong turns:
          nếu not seen[user]:
              seen[user] = True
              thêm user vào result
      trả về result
  ```

## 4. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ (Big-O, số đo) | `O(n²)`: khi `n` gấp đôi (`2.000 -> 4.000 -> 8.000`), thời gian tăng gấp ~4 lần (`6.6 -> 24.7 -> 100.0 ms`). | `O(n + MAX_ID)`: gần như không đổi khi `n` nhỏ (`3.0 -> 3.8 -> 3.3 ms`) do chi phí chính là tạo mảng `1.000.000` phần tử; xử lý `300.000` lượt chỉ mất **~35.0 ms**. |
| Bộ nhớ phụ (`getsizeof`) | `O(1)` ngoài danh sách `result` trả về (không cấp phát thêm mảng phụ). | `O(MAX_ID)`: mảng `seen` gồm `1.000.000` phần tử `bool` tốn `sys.getsizeof(seen) = 8.000.056` byte (~`7,63 MiB`, cố định; các phần tử trỏ tới singleton `True`/`False` có sẵn). |
| Độ dễ đọc | Rất ngắn gọn (4 dòng), trực quan theo mô tả bài toán. | Ngắn gọn, dễ hiểu với kỹ thuật mảng đánh dấu trực tiếp. |
| Dễ bảo trì | Không phụ thuộc vào `MAX_ID`, chạy được kể cả khi mã người dùng mở rộng tùy ý. | Phụ thuộc giả định `0 <= user <= MAX_ID`; nếu miền mã tăng lên hàng tỷ thì phải đổi cách làm. |
| Phù hợp đợt 12.12 | Không phù hợp: với vài trăm nghìn lượt (`300.000`), thời gian chạy tăng bậc hai lên tới hàng chục giây / hàng phút, gây treo hệ thống. | Rất phù hợp: chỉ dùng `list` đúng yêu cầu hệ thống khóa phiên bản, xử lý `300.000` lượt trong `~35 ms` (< 1 giây) với bộ nhớ cố định ~7,63 MiB rất nhỏ so với RAM hiện đại. |

**Phiên bản Python, máy đo:** Python `3.14.10`, Linux `x86_64` (`AMD Ryzen 5 7520U with Radeon Graphics`).

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---|---|---|
| 2.000 | 6.6 | 3.0 |
| 4.000 | 24.7 | 3.8 |
| 8.000 | 100.0 | 3.3 |

**Lựa chọn và lý do:** Chọn **Giải pháp 2 (`unique_v2` — mảng đánh dấu trực tiếp bằng `list`)** cho chiến dịch 12.12 của Shopee vì đáp ứng đầy đủ ràng buộc kỹ thuật (không dùng `dict`, `set`), giữ nguyên thứ tự lượt lắc đầu tiên, cho kết quả trùng khớp hoàn toàn với Giải pháp 1 và xử lý `300.000` lượt chỉ trong **~35 ms** (đổi lại chỉ tốn cố định `~7,63 MiB` cho mảng `seen`, hoàn toàn chấp nhận được).
