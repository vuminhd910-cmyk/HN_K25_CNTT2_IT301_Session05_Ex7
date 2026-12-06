"""Nghiệp vụ đối soát giao dịch cuối ngày giữa hệ thống cổng thanh toán VNPAY và sao kê ngân hàng.

Mỗi giao dịch là một list: [mã giao dịch, số tiền (đồng)]. Trong mỗi sổ, mã không trùng nhau;
thứ tự trong sổ là thứ tự ghi nhận, không xếp theo mã.
"""
import timeit

SAMPLE_SYSTEM = [
    ["VP1001", 150000],
    ["VP1002", 2300000],
    ["VP1003", 89000],
    ["VP1005", 560000],
    ["VP1006", 1200000],
]
SAMPLE_BANK = [
    ["VP1006", 1200000],
    ["VP1001", 150000],
    ["VP1003", 98000],
    ["VP1004", 45000],
    ["VP1002", 2300000],
]


def make_books():
    """Có sẵn. Trả về (bản sao sổ hệ thống, bản sao sao kê ngân hàng)."""
    return [tx[:] for tx in SAMPLE_SYSTEM], [tx[:] for tx in SAMPLE_BANK]


def make_big_books(n):
    """Có sẵn. Hai sổ giả lập khoảng n giao dịch, có vài giao dịch thiếu và lệch tiền, thứ tự xáo trộn."""
    system = [[f"VP{(k * 7919) % (n + 17):07d}", 10000 + k] for k in range(n)]
    bank = [[code, amount + (1 if k % 97 == 0 else 0)] for k, (code, amount) in enumerate(system) if k % 50]
    bank.reverse()
    return system, bank


def money(amount):
    """Có sẵn. 2300000 -> "2.300.000đ"."""
    return f"{amount:,}".replace(",", ".") + "đ"


def _is_valid_code(code_text):
    """Kiểm tra mã dạng 'VP' theo sau bởi ít nhất 4 chữ số."""
    if not isinstance(code_text, str):
        return False
    if not code_text.startswith("VP"):
        return False
    digits = code_text[2:]
    return len(digits) >= 4 and digits.isdigit()


def _parse_positive_int(amount_text):
    """Chuyển chuỗi số tiền sang số nguyên dương; trả về int hoặc None nếu không hợp lệ."""
    if isinstance(amount_text, bool):
        return None
    if isinstance(amount_text, int):
        return amount_text if amount_text > 0 else None
    if not isinstance(amount_text, str):
        return None
    cleaned = amount_text.strip()
    if not cleaned.isdigit():
        return None
    value = int(cleaned)
    return value if value > 0 else None


def add_tx(book, code_text, amount_text):
    """Thêm giao dịch vào cuối sổ, trả về giao dịch. Lỗi (sổ giữ nguyên):
    "Mã giao dịch phải gồm VP và 4 chữ số trở lên", "Mã <MÃ> đã có trong sổ", "Số tiền phải là số nguyên dương"."""
    code = code_text.strip() if isinstance(code_text, str) else ""
    if not _is_valid_code(code):
        raise ValueError("Mã giao dịch phải gồm VP và 4 chữ số trở lên")

    amount = _parse_positive_int(amount_text)
    if amount is None:
        raise ValueError("Số tiền phải là số nguyên dương")

    for existing_code, _ in book:
        if existing_code == code:
            raise ValueError(f"Mã {code} đã có trong sổ")

    tx = [code, amount]
    book.append(tx)
    return tx


def summary(book):
    """(số giao dịch, tổng tiền)."""
    count = 0
    total = 0
    for _, amount in book:
        count += 1
        total += amount
    return count, total


def _find_tx(book, code):
    """Tìm giao dịch theo mã trong sổ bằng duyệt tuyến tính; trả về [code, amount] hoặc None."""
    for tx in book:
        if tx[0] == code:
            return tx
    return None


def reconcile_v1(system, bank):
    """Giải pháp 1. Trả về bộ (mã chỉ có ở hệ thống, mã chỉ có ở ngân hàng, list bộ (mã, tiền hệ thống, tiền ngân hàng)
    của các giao dịch lệch tiền); ba list đều xếp tăng dần theo mã; không làm đổi system, bank."""
    only_system = []
    only_bank = []
    mismatched = []

    for code, sys_amount in system:
        bank_tx = _find_tx(bank, code)
        if bank_tx is None:
            only_system.append(code)
        elif bank_tx[1] != sys_amount:
            mismatched.append((code, sys_amount, bank_tx[1]))

    for code, _ in bank:
        if _find_tx(system, code) is None:
            only_bank.append(code)

    only_system.sort()
    only_bank.sort()
    mismatched.sort(key=lambda item: item[0])
    return only_system, only_bank, mismatched


def reconcile_v2(system, bank):
    """Giải pháp 2: cùng đầu ra với reconcile_v1, cách làm khác và nhanh hơn rõ rệt khi sổ lớn."""
    # Không dùng dict/set/collections; sao chép và sắp xếp hai sổ theo mã giao dịch rồi quét hai con trỏ.
    sorted_system = sorted((tx[:] for tx in system), key=lambda item: item[0])
    sorted_bank = sorted((tx[:] for tx in bank), key=lambda item: item[0])

    only_system = []
    only_bank = []
    mismatched = []

    i = 0
    j = 0
    n_sys = len(sorted_system)
    n_bank = len(sorted_bank)

    while i < n_sys and j < n_bank:
        sys_code, sys_amount = sorted_system[i]
        bank_code, bank_amount = sorted_bank[j]

        if sys_code < bank_code:
            only_system.append(sys_code)
            i += 1
        elif sys_code > bank_code:
            only_bank.append(bank_code)
            j += 1
        else:
            if sys_amount != bank_amount:
                mismatched.append((sys_code, sys_amount, bank_amount))
            i += 1
            j += 1

    while i < n_sys:
        only_system.append(sorted_system[i][0])
        i += 1

    while j < n_bank:
        only_bank.append(sorted_bank[j][0])
        j += 1

    return only_system, only_bank, mismatched


def benchmark(sizes, number=1):
    """Với từng n trong sizes, trên make_big_books(n): đo bằng timeit thời gian một lần reconcile_v1 và reconcile_v2 (ms).
    Trả về list bộ (n, ms giải pháp 1, ms giải pháp 2)."""
    results = []
    for n in sizes:
        sys_big, bank_big = make_big_books(n)
        sec_v1 = timeit.timeit(lambda s=sys_big, b=bank_big: reconcile_v1(s, b), number=number) / number
        sec_v2 = timeit.timeit(lambda s=sys_big, b=bank_big: reconcile_v2(s, b), number=number) / number
        results.append((n, sec_v1 * 1000.0, sec_v2 * 1000.0))
    return results 