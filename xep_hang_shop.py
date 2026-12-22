"""Bảng xếp hạng shop theo điểm đánh giá trên Lazada."""


def normalize(code):
    """Có sẵn. Bỏ khoảng trắng hai đầu, đổi sang chữ hoa."""
    return code.strip().upper()


def is_valid_code(code):
    """Có sẵn. Mã shop hợp lệ: SL và đúng 3 chữ số, ví dụ SL101."""
    return len(code) == 5 and code[:2] == "SL" and code[2:].isdigit()


class SellerRanking:
    def __init__(self):
        # Tự chọn các thuộc tính lưu bảng xếp hạng (không dùng sort(), sorted()).
        self._shops = []
        self._ratings = {}

    @staticmethod
    def _comes_before(a, b):
        return a[1] > b[1] or (a[1] == b[1] and a[0] < b[0])

    def _place(self, shop):
        # Một lượt chèn: dịch các phần tử đứng sau sang phải, O(n).
        self._shops.append(shop)
        index = len(self._shops) - 1
        while index > 0 and self._comes_before(shop, self._shops[index - 1]):
            self._shops[index] = self._shops[index - 1]
            index -= 1
        self._shops[index] = shop

    def add(self, code, rating):
        """Thêm shop mới với điểm rating (0 đến 5); trả về thông báo."""
        code = normalize(code)
        if not is_valid_code(code):
            return f"Mã không hợp lệ: {code}"
        if not 0 <= rating <= 5:
            return f"Điểm không hợp lệ: {rating}"
        if code in self._ratings:
            return f"Shop đã có: {code}"
        self._place((code, rating))
        self._ratings[code] = rating
        return f"Đã thêm {code}: {rating} sao"

    def update(self, code, rating):
        """Đổi điểm của shop đã có, giữ bảng đúng thứ tự; trả về thông báo."""
        code = normalize(code)
        if not 0 <= rating <= 5:
            return f"Điểm không hợp lệ: {rating}"
        if code not in self._ratings:
            return f"Không có shop {code}"
        old_rating = self._ratings[code]
        # Tìm và xóa bản ghi cũ trước khi chèn, không tạo shop trùng.
        for index, shop in enumerate(self._shops):
            if shop[0] == code:
                self._shops.pop(index)
                break
        self._place((code, rating))
        self._ratings[code] = rating
        return f"Đã cập nhật {code}: {old_rating} -> {rating} sao"

    def top(self, k):
        """List k dòng đầu bảng dạng "1. SL103 4.9 sao"; k <= 0 trả về []."""
        if k <= 0:
            return []
        return [
            f"{index + 1}. {self._shops[index][0]} {self._shops[index][1]} sao"
            for index in range(min(k, len(self._shops)))
        ]

    def rank_of(self, code):
        """Thông báo hạng của shop dạng "SL103 đứng thứ 2/4"."""
        code = normalize(code)
        if code not in self._ratings:
            return f"Không có shop {code}"
        for index, shop in enumerate(self._shops):
            if shop[0] == code:
                return f"{code} đứng thứ {index + 1}/{len(self._shops)}"


if __name__ == "__main__":
    ranking = SellerRanking()
    for code, rating in (("SL101", 4.6), ("SL102", 4.9), (" sl103 ", 4.6), ("SL1A4", 4.0),
                         ("SL104", 5.3), ("SL101", 3.0), ("SL105", 3.8)):
        print(ranking.add(code, rating))
    print("\n".join(ranking.top(3)))
    print(ranking.update("SL105", 4.95))
    print(ranking.update("SL999", 4.0))
    print(ranking.rank_of("sl103"), "|", ranking.rank_of("SL105"))
    print(ranking.top(0), len(ranking.top(10)))
