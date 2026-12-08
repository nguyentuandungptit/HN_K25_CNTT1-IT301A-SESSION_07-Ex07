"""Nghiệp vụ lọc người chơi minigame "Lắc xu" của Shopee.

Mỗi lượt tham gia ghi mã người dùng là số nguyên từ 0 đến MAX_ID (người dùng có thể lắc nhiều lần).
Danh sách lượt tham gia là list số nguyên theo thứ tự thời gian. Không dùng dict, set.
"""
import timeit

MAX_ID = 999999
SAMPLE = [100245, 532001, 100245, 777777, 532001, 100245, 3, 888120]


def make_turns():
    """Có sẵn. Trả về bản sao các lượt mẫu."""
    return SAMPLE[:]


def make_big_turns(n):
    """Có sẵn. n lượt giả lập, khoảng một nửa là người chơi lặp lại."""
    return [(k * 7919) % (n // 2 + 1) * 37 % (MAX_ID + 1) for k in range(n)]


def parse_user_id(text):
    """Chuyển chuỗi thành mã người dùng hợp lệ (0..MAX_ID); sai báo ValueError."""
    error_message = f"Mã người dùng phải là số từ 0 đến {MAX_ID}"
    cleaned = text.strip() if isinstance(text, str) else ""
    if not (cleaned.isascii() and cleaned.isdigit()):
        raise ValueError(error_message)
    user_id = int(cleaned)
    if not 0 <= user_id <= MAX_ID:
        raise ValueError(error_message)
    return user_id


def add_turn(turns, text):
    """Ghi một lượt; mã là số nguyên 0..MAX_ID (gõ đủ 6 chữ số hoặc ít hơn), sai báo ValueError("Mã người dùng phải là số từ 0 đến 999999")."""
    user_id = parse_user_id(text)
    turns.append(user_id)
    return user_id


def unique_v1(turns):
    """Giải pháp 1. List mã người chơi, mỗi người một lần, theo thứ tự lượt đầu tiên của họ; không làm đổi turns."""
    result = []
    for user in turns:
        # Dò tuyến tính trên danh sách kết quả hiện tại để kiểm tra trùng
        if user not in result:
            result.append(user)
    return result


def unique_v2(turns):
    """Giải pháp 2: cùng kết quả với giải pháp 1, cách làm khác, nhanh hơn rõ rệt; 300.000 lượt trong 1 giây. Không dùng dict, set."""
    if not turns:
        return []
    # Mảng đánh dấu trực tiếp theo miền giá trị 0..MAX_ID, chỉ dùng list
    seen = [False] * (MAX_ID + 1)
    result = []
    for user in turns:
        if not seen[user]:
            seen[user] = True
            result.append(user)
    return result


def count_turns(turns, user):
    """Số lượt của một mã."""
    return turns.count(user)


def benchmark(sizes, number=1):
    """Với từng n trong sizes, trên make_big_turns(n): đo bằng timeit một lần mỗi giải pháp (ms). Trả về list bộ (n, ms 1, ms 2)."""
    results = []
    for n in sizes:
        turns = make_big_turns(n)
        ms_v1 = (timeit.timeit(lambda: unique_v1(turns), number=number) / number) * 1000
        ms_v2 = (timeit.timeit(lambda: unique_v2(turns), number=number) / number) * 1000
        results.append((n, ms_v1, ms_v2))
    return results
