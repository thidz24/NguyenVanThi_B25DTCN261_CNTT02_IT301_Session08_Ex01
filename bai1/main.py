"""Chương trình menu dòng lệnh hàng chờ bưu cục Viettel Post. Chạy: python main.py"""
from hang_cho import make_line, take_ticket, call_next, position, leave, normalize


def show_menu():
    """Có sẵn. In menu chính."""
    print()
    print("===== VIETTEL POST - HÀNG CHỜ NHẬN HÀNG =====")
    print("1. Xem hàng chờ")
    print("2. Lấy số")
    print("3. Gọi khách tiếp theo")
    print("4. Tra vị trí")
    print("5. Khách bỏ về")
    print("6. Thoát")


def main():
    """Vòng lặp menu: đọc lựa chọn 1-6; lỗi dữ liệu in "Lỗi: <thông báo>"."""
    line = make_line()
    while True:
        show_menu()
        try:
            choice = input("Chọn chức năng (1-6): ").strip()
        except EOFError:
            # Hết dữ liệu nhập: thoát êm, không báo lỗi
            break

        try:
            if choice == "1":
                print(line.to_text())
                print("Đang chờ: " + str(line.count()) + " khách")
            elif choice == "2":
                ahead = line.count()  # số khách đứng trước, đếm trước khi thêm
                ticket = take_ticket(line)
                print("Đã cấp số " + ticket + ". Phía trước có " + str(ahead) + " khách.")
            elif choice == "3":
                try:
                    print("Mời khách số " + call_next(line) + " đến quầy.")
                except IndexError:
                    print("Không còn khách trong hàng chờ.")
            elif choice == "4":
                ticket = normalize(input("Số thứ tự: "))
                pos = position(line, ticket)
                print(ticket + " đang ở vị trí " + str(pos) + ", còn " + str(pos - 1) + " khách phía trước.")
            elif choice == "5":
                ticket = leave(line, input("Số thứ tự: "))
                print("Khách số " + ticket + " đã rời hàng chờ.")
            elif choice == "6":
                print("Bưu cục đóng cửa. Hẹn gặp lại!")
                break
            else:
                print("Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.")
        except ValueError as error:
            print("Lỗi: " + str(error))


if __name__ == "__main__":
    main()
