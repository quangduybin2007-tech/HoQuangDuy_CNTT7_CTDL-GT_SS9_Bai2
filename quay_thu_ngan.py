import timeit


class Node:
    def __init__(self, value, next=None):
        self.value = value
        self.next = next


class Lane:
    def __init__(self):
        self.head = None
        self.tail = None

    def add_last(self, value):
        node = Node(value)
        if self.head is None:
            self.head = node
        else:
            self.tail.next = node
        self.tail = node

    def remove_first(self):
        if self.head is None:
            raise IndexError("danh sách rỗng, không có phần tử để lấy")
        value = self.head.value
        self.head = self.head.next
        if self.head is None:
            self.tail = None
        return value

    def to_text(self):
        parts = []
        current = self.head
        while current is not None:
            parts.append(str(current.value))
            current = current.next
        parts.append("None")
        return " -> ".join(parts)


class Store:
    def __init__(self):
        self.lanes = (Lane(), Lane())
        self.next_number = 101


def make_store():
    store = Store()
    for value in (101, 104, 105, 109):
        store.lanes[0].add_last(value)
    for value in (103, 106, 107, 108, 110):
        store.lanes[1].add_last(value)
    store.next_number = 111
    return store


def make_big_lanes(n):
    a, b = Lane(), Lane()
    for k in range(n):
        a.add_last(2 * k)
        b.add_last(2 * k + 1)
    return a, b


def lane_index(text):
    text = text.strip()
    if text not in ("1", "2"):
        raise ValueError("Quầy phải là 1 hoặc 2")
    return int(text) - 1


def join(store, lane_text):
    index = lane_index(lane_text)
    number = store.next_number
    store.lanes[index].add_last(number)
    store.next_number += 1
    return number


def serve(store, lane_text):
    index = lane_index(lane_text)
    lane = store.lanes[index]
    if lane.head is None:
        raise ValueError(f"Quầy {index + 1} không có khách")
    return lane.remove_first()


def merge_v1(a, b):
    """Chèn từng node vào đúng vị trí, tìm lại từ đầu mỗi lượt."""
    moved = 0
    while b.head is not None:
        node = b.head
        b.head = node.next
        previous = None
        current = a.head
        while current is not None and current.value <= node.value:
            previous = current
            current = current.next

        # Nối node cũ vào giữa previous và current, không cấp phát node.
        node.next = current
        if previous is None:
            a.head = node
        else:
            previous.next = node
        if current is None:
            a.tail = node
        moved += 1
    b.tail = None
    return moved


def merge_v2(a, b):
    """Gộp bằng hai con trỏ, duyệt mỗi node tối đa một lần."""
    left, right = a.head, b.head
    head = tail = None
    moved = 0
    while left is not None or right is not None:
        if right is None or (left is not None and left.value <= right.value):
            node = left
            left = left.next
        else:
            node = right
            right = right.next
            moved += 1

        # Lưu con trỏ kế tiếp trước khi nối node vào chuỗi kết quả.
        if tail is None:
            head = node
        else:
            tail.next = node
        tail = node
    if tail is not None:
        tail.next = None
    a.head, a.tail = head, tail
    b.head = b.tail = None
    return moved


def benchmark(sizes, number=1):
    if number < 1:
        raise ValueError("Số lần đo phải là số nguyên dương")
    rows = []
    for n in sizes:
        times = []
        for merge in (merge_v1, merge_v2):
            total = 0.0
            for _ in range(number):
                # Tạo cặp quầy mới ngoài phép đo vì merge thay đổi dữ liệu.
                a, b = make_big_lanes(n)
                total += timeit.timeit(lambda: merge(a, b), number=1)
            times.append(total * 1000 / number)
        rows.append((n, times[0], times[1]))
    return rows
