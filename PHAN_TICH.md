# Phân tích và thiết kế: quầy thu ngân Co.opmart

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1. Xem hai quầy | Lựa chọn `1` (str) | `Quầy 1: 101 -> 104 -> 105 -> 109 -> None`, `Quầy 2: 103 -> 106 -> 107 -> 108 -> 110 -> None` | Quầy rỗng in `Quầy 1: None` hoặc `Quầy 2: None`. |
| 2. Khách vào quầy | `lane_text` (str), `1` hoặc `2` | `Khách số 111 vào quầy 1.`; `join` trả số khách (int) và tăng `next_number`. | `Lỗi: Quầy phải là 1 hoặc 2`; không cấp số khi sai. |
| 3. Đóng quầy 2 | Chọn giải pháp `1` hoặc `2` (str); hai đối tượng Lane | `Đã chuyển 5 khách sang quầy 1.` với mẫu ban đầu; hàm gộp trả số node chuyển (int). | Menu phụ sai: `Lựa chọn không hợp lệ.`; quầy 2 rỗng trả 0; quầy 1 rỗng nhận toàn bộ node quầy 2. Node nhỏ nhất thành head, lớn nhất thành tail. Hai quầy rỗng vẫn rỗng. Không tạo node mới; quầy 2 nhận khách mới bình thường sau gộp. |
| 4. Phục vụ khách | `lane_text` (str) | `Quầy 2 phục vụ khách số 103.`; `serve` trả số khách (int). | `Lỗi: Quầy phải là 1 hoặc 2`; `Lỗi: Quầy 2 không có khách` (hoặc quầy 1 tương ứng). |
| 5. Đo | Lựa chọn `5`; sizes = (500, 1000, 2000), number (int dương) | Tiêu đề `n \| giải pháp 1 (ms) \| giải pháp 2 (ms)` và ba dòng thời gian; benchmark trả list tuple (int, float, float). | Dữ liệu được dựng lại trước mỗi lượt đo. GP2 với 100.000 khách mỗi quầy phải dưới 1 giây. |
| 6. Thoát | Lựa chọn `6` (str) | `Co.opmart cảm ơn quý khách!` | Kết thúc vòng lặp. |
| Menu sai | Chuỗi ngoài 1–6 | Không thay đổi trạng thái | `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 6.` |

Các hàm nghiệp vụ không nhập/in trực tiếp; lỗi nghiệp vụ là ValueError, do main bắt và thêm tiền tố `Lỗi: `. `Lane` giữ `head`, `tail`, không dùng list Python để chứa hàng chờ. List trong `to_text` chỉ phục vụ định dạng chuỗi.

## 2. Luồng chương trình

```text
store ← make_store() (khởi tạo đúng một lần)
LẶP:
    In menu, đọc lựa chọn
    THỬ:
        1: in to_text() của từng quầy
        2: nhập quầy; gọi join; in số khách
        3: nhập giải pháp; nếu sai, in lỗi và quay lại menu
           gọi merge_v1 hoặc merge_v2 trên hai quầy; in số chuyển
        4: nhập quầy; gọi serve; in số được phục vụ
        5: gọi benchmark với ba kích thước; in bảng ms
        6: in lời cảm ơn; thoát vòng lặp
        khác: in lỗi lựa chọn
    BẮT ValueError: in Lỗi: <thông báo>, quay lại menu
    BẮT EOFError/KeyboardInterrupt: kết thúc có thông báo
```

`join` kiểm tra quầy trước khi cấp số, thêm vào tail bằng `add_last`, tăng số tiếp theo. `serve` kiểm tra quầy và rỗng, rồi gọi `remove_first`. Số mới luôn lớn hơn các số đã cấp, nên việc thêm cuối giữ thứ tự tăng dần.

## 3. Hai giải pháp

### Giải pháp 1

Tách node đầu quầy 2, duyệt lại quầy 1 từ head để tìm vị trí chèn. Dùng `previous`, `current` để nối lại liên kết; nếu chèn đầu thì đổi head, nếu chèn cuối thì đổi tail. Lặp đến khi quầy 2 rỗng.

Sơ đồ con trỏ dữ liệu mẫu (mỗi số là node gốc, không sao chép):

```text
A: head -> 101 -> 104 -> 105 -> 109 -> None
B: head -> 103 -> 106 -> 107 -> 108 -> 110 -> None

Tách 103: B.head -> 106
previous -> 101 ; current -> 104 ; node -> 103
101.next = 103 ; 103.next = 104
A: 101 -> 103 -> 104 -> 105 -> 109 -> None

Chèn 106: 101 -> 103 -> 104 -> 105 -> 106 -> 109 -> None
Chèn 107: 101 -> 103 -> 104 -> 105 -> 106 -> 107 -> 109 -> None
Chèn 108: 101 -> 103 -> 104 -> 105 -> 106 -> 107 -> 108 -> 109 -> None
Chèn 110: 101 -> 103 -> 104 -> 105 -> 106 -> 107 -> 108 -> 109 -> 110 -> None
A.tail -> 110 ; B.head = B.tail = None ; moved = 5
```

Mã giả:

```text
moved ← 0
WHILE b.head khác None:
    node ← b.head
    b.head ← node.next
    previous ← None; current ← a.head
    WHILE current khác None và current.value <= node.value:
        previous ← current; current ← current.next
    node.next ← current
    IF previous là None: a.head ← node
    ELSE: previous.next ← node
    IF current là None: a.tail ← node
    moved ← moved + 1
b.tail ← None
RETURN moved
```

Với n khách quầy 1 và m khách quầy 2, lượt chèn thứ j (j bắt đầu từ 0) đi qua tối đa n+j node. Tổng bước tiến tối đa là `mn + m(m-1)/2`, cộng m lượt tách/nối. Thời gian xấu nhất O(m(n+m)), bộ nhớ phụ O(1). Khi n=m, thời gian O(n²). Với dữ liệu xen kẽ của make_big_lanes và n=m, lượt thứ j đi qua 2j+1 node, tổng đúng n² bước tiến.

### Giải pháp 2

Dùng `left`, `right` trỏ đến hai node đầu chưa xử lý. Mỗi lượt lấy node có số nhỏ hơn, lưu con trỏ kế tiếp rồi nối node đó vào cuối chuỗi kết quả bằng `tail`. Không tạo node mới; sau khi hết cả hai nguồn, gán head/tail mới cho quầy 1 và đặt cả hai con trỏ quầy 2 bằng None.

```text
Ban đầu: left -> 101, right -> 103, head = tail = None
Chọn 101: left -> 104, right -> 103, tail -> 101
Chọn 103: left -> 104, right -> 106, tail -> 103
Chọn 104: left -> 105, right -> 106, tail -> 104
Chọn 105: left -> 109, right -> 106, tail -> 105
Chọn 106: left -> 109, right -> 107, tail -> 106
Chọn 107: left -> 109, right -> 108, tail -> 107
Chọn 108: left -> 109, right -> 110, tail -> 108
Chọn 109: left -> None, right -> 110, tail -> 109
Chọn 110: left -> None, right -> None, tail -> 110
Kết quả: head -> 101 -> 103 -> 104 -> 105 -> 106 -> 107 -> 108 -> 109 -> 110 -> None
B.head = B.tail = None, moved = 5
```

Mã giả:

```text
left ← a.head; right ← b.head
head ← None; tail ← None; moved ← 0
WHILE left hoặc right khác None:
    IF right là None hoặc (left khác None và left.value <= right.value):
        node ← left; left ← left.next
    ELSE:
        node ← right; right ← right.next; moved ← moved + 1
    IF tail là None: head ← node
    ELSE: tail.next ← node
    tail ← node
IF tail khác None: tail.next ← None
a.head ← head; a.tail ← tail
b.head ← None; b.tail ← None
RETURN moved
```

Mỗi node được chọn đúng một lần: n+m lượt duyệt, tối đa n+m-1 lần so sánh hai giá trị khi cả hai nguồn có node. Thời gian O(n+m), bộ nhớ phụ O(1). Giữ nguyên địa chỉ node; nếu trùng số (dữ liệu mở rộng ngoài nghiệp vụ), ưu tiên quầy 1 khi bằng nhau.

## 4. So sánh

| Tiêu chí | Giải pháp 1 | Giải pháp 2 |
|---|---|---|
| Tốc độ (Big-O, số đo) | O(m(n+m)); 143.115 ms tại n=m=2000 | O(n+m); 0.364 ms tại n=m=2000 |
| Bộ nhớ phụ | O(1), chỉ biến tham chiếu | O(1), chỉ biến tham chiếu |
| Độ dễ đọc | Dễ hiểu theo thao tác chèn từng khách | Cần hiểu hai con trỏ và chuỗi kết quả |
| Dễ bảo trì | Phải xử lý vị trí chèn và duyệt lại | Quy tắc chọn node nhất quán, cập nhật head/tail tập trung |
| Phù hợp ngày đông khách | Không phù hợp hai quầy lớn | Phù hợp dữ liệu lớn, giữ đúng thứ tự và node |

Phiên bản Python, máy đo: CPython 3.13.5, Linux x86_64, AMD EPYC 9V74 80-Core Processor (môi trường kiểm thử, không phải máy cá nhân). Mỗi dòng là trung bình 3 lượt `timeit.timeit(..., number=1)`; tạo hai quầy mới bên ngoài phần đo vì gộp làm thay đổi đầu vào. Thời gian tính bằng ms.

| n mỗi quầy | Giải pháp 1 (ms) | Giải pháp 2 (ms) | Tỷ lệ tăng GP1 | Tỷ lệ tăng GP2 |
|---:|---:|---:|---:|---:|
| 500 | 9.017533 | 0.113371 | — | — |
| 1,000 | 37.255754 | 0.143994 | 4.13× | 1.27× |
| 2,000 | 143.114609 | 0.364396 | 3.84× | 2.53× |

GP1 tăng gần 4 lần khi n gấp đôi; GP2 có xu hướng tuyến tính, tỷ lệ đo dao động vì phép đo rất ngắn. Tại n=2000, GP2 nhanh hơn khoảng 392.7 lần. Kiểm thử riêng hai quầy 100.000 khách mỗi quầy: GP2 mất 0.017583 giây (không tính tạo dữ liệu), chuyển đúng 100.000 node, chuỗi kết quả từ 0 đến 199999.

Lựa chọn và lý do: chọn GP2 cho dữ liệu lớn vì mỗi node chỉ được duyệt một lần, giữ nguyên danh tính node và chỉ sử dụng bộ nhớ phụ O(1). GP1 phù hợp minh họa thao tác chèn hoặc dữ liệu nhỏ.

Kiểm chứng độc lập: cả hai hàm đúng trên dữ liệu mẫu, quầy rỗng một/hai bên, chèn đầu/cuối, số trùng; 200 cặp ngẫu nhiên; giữ nguyên tập node và tail; thêm khách sau gộp; phục vụ và nhập sai; benchmark; CLI với chuỗi phím và thông báo đối chiếu từ kiểm tra gốc. Đã kiểm tra toàn bộ 200.000 giá trị ở phép thử lớn. Chưa chạy trực tiếp kiem_tra.py chính thức do DNS của môi trường không tải được file. Cần tự chạy trên máy cá nhân và cập nhật số đo. Mã tham khảo có các hàm khởi đầu tương đương chức năng, không phải bản sao nguyên văn. Đề quy định AI-0: tự triển khai và tự kiểm chứng trước khi nộp.
