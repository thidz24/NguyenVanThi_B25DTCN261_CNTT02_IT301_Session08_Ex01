# Phân tích và thiết kế: hàng chờ Viettel Post

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem hàng chờ | không có | Dòng `to_text()` rồi `Đang chờ: <n> khách` | Hàng rỗng (bẫy 2/3): in `None` và `Đang chờ: 0 khách` |
| 2. Lấy số | không có | `Đã cấp số VP005. Phía trước có 3 khách.` (số mới = `VP` + số lượt đã cấp, không dùng lại số cũ) | Hàng rỗng: `Đã cấp số VP007. Phía trước có 0 khách.` (head, tail cùng là node mới) |
| 3. Gọi khách tiếp theo | không có | `Mời khách số VP001 đến quầy.` | Hàng trống: `Không còn khách trong hàng chờ.` (bắt `IndexError`, chương trình không dừng) |
| 4. Tra vị trí | Số thứ tự (str), gõ thường hoặc có khoảng trắng đều được | `VP003 đang ở vị trí 2, còn 1 khách phía trước.` | Sai dạng: `Lỗi: Số thứ tự phải có dạng VP và 3 chữ số`; không có trong hàng: `Lỗi: Không có số VP001 trong hàng chờ` |
| 5. Khách bỏ về | Số thứ tự (str) | `Khách số VP005 đã rời hàng chờ.` | Hai thông báo lỗi như chức năng 4 |
| 6. Thoát | không có | `Bưu cục đóng cửa. Hẹn gặp lại!` | Menu nhập sai (`x`, rỗng, `7`...): `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` |

## 2. Luồng chương trình

```
line = make_line()                       # VP001..VP004
lặp mãi:
    in menu; đọc choice (bỏ khoảng trắng đầu/cuối)
    thử:
        "1": in line.to_text(); in "Đang chờ: <line.count()> khách"
        "2": ahead = line.count(); ticket = take_ticket(line); in thông báo
        "3": thử call_next(line) -> in "Mời khách số ..."
             bắt IndexError -> in "Không còn khách trong hàng chờ."
        "4": ticket = normalize(nhập); pos = position(line, ticket); in vị trí, còn pos-1 khách
        "5": ticket = leave(line, nhập); in "Khách số ... đã rời hàng chờ."
        "6": in lời chào; thoát vòng lặp
        khác: in "Lựa chọn không hợp lệ, ..."
    bắt ValueError -> in "Lỗi: <thông báo>"   # vòng lặp không bao giờ dừng vì lỗi
```

Hàm nghiệp vụ (`hang_cho.py`) chỉ trả giá trị hoặc ném lỗi; mọi `input()`, `print()` nằm ở `main.py`.

## 3. Sơ đồ head, tail sau từng thao tác

Trạng thái đầu (`make_line()`, issued = 4):

```
head                      tail
 |                         |
VP001 -> VP002 -> VP003 -> VP004 -> None
```

**Gọi khách (chức năng 3)** — `head` tiến sang node kế, `VP001` bị bỏ:

```
        head              tail
         |                 |
VP002 -> VP003 -> VP004 -> None        (tra: VP001 đã ra khỏi hàng)
```

**Lấy số (chức năng 2)** — issued = 5, tạo `VP005`, `tail.next = node mới`, `tail` dời sang node mới:

```
head                      tail
 |                         |
VP002 -> VP003 -> VP004 -> VP005 -> None
```

**Khách cuối bỏ về (chức năng 5, VP005 trúng tail)** — `tail` lùi về `VP004`, `VP004.next = None`:

```
head              tail
 |                 |
VP002 -> VP003 -> VP004 -> None
```

**Lấy số sau đó (issued = 6)** — nhờ `tail` đã lùi đúng nên `VP006` được nối đúng chỗ, không mất:

```
head                      tail
 |                         |
VP002 -> VP003 -> VP004 -> VP006 -> None
```

**Gọi hết khách (bẫy 2)** — lấy node cuối cùng thì cả hai về `None`:

```
head = None, tail = None        (hàng rỗng)
```

**Lấy số khi hàng rỗng (issued = 7)** — node mới vừa là head vừa là tail:

```
head, tail
   |
 VP007 -> None
```

## 4. Trường hợp biên

| Phương thức | Trường hợp | Trước | Sau / kết quả |
|---|---|---|---|
| `remove_first` | Rỗng | `head = tail = None` | Ném `IndexError("danh sách rỗng, không có phần tử để lấy")`, hàng không đổi |
| `remove_first` | Một node | `A` (head = tail = A) | Trả `A`; `head = None`, `tail = None` |
| `remove_first` | Nhiều node | `A -> B -> C` | Trả `A`; `head = B`, `tail` vẫn là `C` |
| `remove` | Rỗng | `None` | Trả `False`, không đổi |
| `remove` | Một node, trúng | `A` | Trả `True`; `head = None`, `tail = None` |
| `remove` | Trúng head | `A -> B -> C` xóa `A` | Trả `True`; `B -> C`, `tail` vẫn là `C` |
| `remove` | Trúng giữa | `A -> B -> C` xóa `B` | Trả `True`; `A -> C`, head, tail không đổi |
| `remove` | Trúng tail | `A -> B -> C` xóa `C` | Trả `True`; `A -> B`, `tail = B`, `B.next = None` |
| `remove` | Không có | `A -> B -> C` xóa `X` | Trả `False`, không đổi |

## 5. Big-O

| Phương thức | Big-O | Lý do |
|---|---|---|
| `add_last` | O(1) | Có `tail`, chỉ nối một node, không duyệt |
| `remove_first` | O(1) | Chỉ đổi `head` (và `tail` nếu hết hàng), không dời phần tử như `pop(0)` |
| `count` | O(n) | Duyệt từ head đến hết |
| `find` | O(n) | Duyệt tuần tự, xấu nhất không có hoặc ở cuối |
| `remove` | O(n) | Phải duyệt tìm node và node đứng trước; thao tác nối lại là O(1) |
| `take_ticket` | O(1) | Chỉ gọi `add_last` |
| `call_next` | O(1) | Chỉ gọi `remove_first` |
| `position`, `leave` | O(n) | Gọi `find` hoặc `remove` |
| `normalize` | O(1) | Chuỗi dài cố định 5 ký tự sau khi chuẩn hóa |
