"""Chương trình dòng lệnh VNPAY Reconciliation CLI."""
from doi_soat import (
    add_tx,
    benchmark,
    make_books,
    money,
    reconcile_v1,
    reconcile_v2,
    summary,
)

MAIN_ERR = "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
SUB_ERR = "Lựa chọn không hợp lệ."


def _print_main_menu():
    print("===== VNPAY - ĐỐI SOÁT CUỐI NGÀY =====")
    print("1. Xem tóm tắt hai sổ")
    print("2. Thêm giao dịch")
    print("3. Đối soát")
    print("4. Đo so sánh hai giải pháp")
    print("5. Thoát")


def _do_summary(system, bank):
    sys_count, sys_total = summary(system)
    bank_count, bank_total = summary(bank)
    print(f"Hệ thống: {sys_count} giao dịch, tổng {money(sys_total)}")
    print(f"Ngân hàng: {bank_count} giao dịch, tổng {money(bank_total)}")


def _do_add_tx(system, bank):
    print("1. Sổ hệ thống  2. Sổ ngân hàng")
    book_choice = input("Chọn sổ: ").strip()
    if book_choice == "1":
        target = system
    elif book_choice == "2":
        target = bank
    else:
        print(SUB_ERR)
        return

    code_text = input("Nhập mã giao dịch: ")
    amount_text = input("Nhập số tiền: ")
    try:
        add_tx(target, code_text, amount_text)
        print("Đã thêm giao dịch.")
    except ValueError as exc:
        print(str(exc))


def _print_reconcile(only_system, only_bank, mismatched):
    if only_system:
        print("Chỉ có ở hệ thống: " + ", ".join(only_system))
    else:
        print("Chỉ có ở hệ thống: (không có)")

    if only_bank:
        print("Chỉ có ở ngân hàng: " + ", ".join(only_bank))
    else:
        print("Chỉ có ở ngân hàng: (không có)")

    if mismatched:
        parts = [
            f"{code} hệ thống {money(sys_amt)}, ngân hàng {money(bank_amt)}"
            for code, sys_amt, bank_amt in mismatched
        ]
        print("Lệch số tiền: " + "; ".join(parts))
    else:
        print("Lệch số tiền: (không có)")


def _do_reconcile(system, bank):
    print("1. Giải pháp 1  2. Giải pháp 2")
    sol_choice = input("Chọn giải pháp: ").strip()
    if sol_choice == "1":
        only_sys, only_bnk, diff = reconcile_v1(system, bank)
    elif sol_choice == "2":
        only_sys, only_bnk, diff = reconcile_v2(system, bank)
    else:
        print(SUB_ERR)
        return

    _print_reconcile(only_sys, only_bnk, diff)


def _do_benchmark():
    sizes = [1000, 2000, 4000]
    rows = benchmark(sizes=sizes, number=1)
    print("n | giải pháp 1 (ms) | giải pháp 2 (ms)")
    prev_t1 = None
    prev_t2 = None
    for n, t1, t2 in rows:
        if prev_t1 is None or prev_t2 is None or prev_t1 == 0 or prev_t2 == 0:
            print(f"{n} | {t1:.1f} | {t2:.1f}")
        else:
            r1 = t1 / prev_t1
            r2 = t2 / prev_t2
            print(f"{n} | {t1:.1f} (x{r1:.1f}) | {t2:.1f} (x{r2:.1f})")
        prev_t1 = t1
        prev_t2 = t2


def main():
    system, bank = make_books()
    while True:
        _print_main_menu()
        choice = input("Chọn chức năng (1-5): ").strip()
        if choice == "1":
            _do_summary(system, bank)
        elif choice == "2":
            _do_add_tx(system, bank)
        elif choice == "3":
            _do_reconcile(system, bank)
        elif choice == "4":
            _do_benchmark()
        elif choice == "5":
            print("Đã lưu biên bản đối soát. Tạm biệt!")
            break
        else:
            print(MAIN_ERR)


if __name__ == "__main__":
    main() 