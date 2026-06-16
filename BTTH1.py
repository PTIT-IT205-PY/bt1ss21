import logging
import os
import sys
import unittest

logging.basicConfig(
    filename="momo_transactions.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
)
logger = logging.getLogger(__name__)


class InvalidAmountError(Exception):
    pass


class InsufficientBalanceError(Exception):
    pass


def deposit(balance: float, amount: float) -> float:
    if amount <= 0:
        logger.error(
            f"InvalidAmountError: Attempted to process {int(amount)} VND."
        )
        raise InvalidAmountError()

    new_balance = balance + amount
    logger.info(
        f"Deposit successful: +{int(amount)} VND. "
        f"Current Balance: {int(new_balance)}"
    )
    return new_balance


def transfer(balance: float, phone: str, amount: float) -> float:
    if amount <= 0:
        logger.error(
            f"InvalidAmountError: Attempted to process {int(amount)} VND."
        )
        raise InvalidAmountError()

    if amount > balance:
        logger.error(
            f"InsufficientBalanceError: Attempted to transfer "
            f"{int(amount)} VND with balance {int(balance)} VND."
        )
        raise InsufficientBalanceError()

    if amount >= 10000000:
        logger.warning(
            f"High value transaction detected: "
            f"{int(amount)} VND to {phone}"
        )

    new_balance = balance - amount
    logger.info(
        f"Transfer successful: -{int(amount)} VND to {phone}. "
        f"Current Balance: {int(new_balance)}"
    )
    return new_balance


def check_balance(balance: float) -> float:
    logger.info(f"Balance checked. Current Balance: {int(balance)}")
    return balance


def display_menu() -> None:
    print("========== VÍ MOMO GIẢ LẬP ==========")
    print("1. Nạp tiền vào ví")
    print("2. Chuyển tiền")
    print("3. Xem số dư hiện tại")
    print("4. Thoát chương trình")
    print("===============================================")


def get_numeric_amount(prompt_text: str) -> float:
    while True:
        try:
            user_input = input(prompt_text).strip()
            return float(user_input)
        except ValueError:
            print("Lỗi: Vui lòng nhập số tiền hợp lệ.")
            logger.error("ValueError: Invalid numeric input for deposit.")


def handle_deposit(balance: float) -> float:
    print("--- NẠP TIỀN VÀO VÍ ---")
    while True:
        amount = get_numeric_amount("Nhập số tiền cần nạp: ")
        try:
            new_balance = deposit(balance, amount)
            print(f"Nạp tiền thành công: +{int(amount):,} VND")
            print(f"Số dư hiện tại: {int(new_balance):,} VND")
            return new_balance
        except InvalidAmountError:
            print("Lỗi: Số tiền giao dịch phải lớn hơn 0.")
            return balance


def handle_transfer(balance: float) -> float:
    print("--- CHUYỂN TIỀN ---")
    phone = input("Nhập số điện thoại người nhận: ").strip()

    if len(phone) != 10 or not phone.isdigit():
        print("Lỗi: Số điện thoại người nhận phải đúng định dạng 10 số.")
        return balance

    amount = get_numeric_amount("Nhập số tiền cần chuyển: ")

    try:
        new_balance = transfer(balance, phone, amount)
        print(f"Chuyển tiền thành công tới số điện thoại {phone}.")
        print(f"Số tiền đã chuyển: {int(amount):,} VND")
        print(f"Số dư còn lại: {int(new_balance):,} VND")
        return new_balance
    except InvalidAmountError:
        print("Lỗi: Số tiền giao dịch phải lớn hơn 0.")
        return balance
    except InsufficientBalanceError:
        print("Giao dịch thất bại: Số dư của bạn không đủ.")
        print(f"Số dư hiện tại: {int(balance):,} VND")
        return balance


def handle_balance_check(balance: float) -> None:
    if not os.path.exists("momo_transactions.log"):
        print("Chưa có lịch sử giao dịch nào trong hệ thống.")
        return

    current_balance = check_balance(balance)
    print("--- SỐ DƯ VÍ MOMO ---")
    print(f"Số dư hiện tại: {int(current_balance):,} VND")


class TestWalletFunctions(unittest.TestCase):

    def test_deposit_success(self) -> None:
        balance = 0.0
        new_balance = deposit(balance, 500000.0)
        self.assertEqual(new_balance, 500000.0)

    def test_transfer_insufficient_balance(self) -> None:
        balance = 300000.0
        with self.assertRaises(InsufficientBalanceError):
            transfer(balance, "0987654321", 500000.0)

    def test_invalid_amount(self) -> None:
        balance = 0.0
        with self.assertRaises(InvalidAmountError):
            deposit(balance, -100000.0)

        balance = 200000.0
        with self.assertRaises(InvalidAmountError):
            transfer(balance, "0987654321", -50000.0)


if len(sys.argv) > 1 and sys.argv[1] == "test":
    sys.argv = [sys.argv[0]]
    unittest.main()
else:
    current_wallet_balance = 0.0
    while True:
        display_menu()
        choice = input("Chọn chức năng (1-4): ").strip()
        if choice == "1":
            current_wallet_balance = handle_deposit(current_wallet_balance)
        elif choice == "2":
            current_wallet_balance = handle_transfer(current_wallet_balance)
        elif choice == "3":
            handle_balance_check(current_wallet_balance)
        elif choice == "4":
            print("Cảm ơn bạn đã sử dụng dịch vụ")
            logger.info("System shutdown")
            sys.exit(0)
        else:
            print("Lỗi: Chức năng không hợp lệ, vui lòng chọn từ 1 đến 4.")