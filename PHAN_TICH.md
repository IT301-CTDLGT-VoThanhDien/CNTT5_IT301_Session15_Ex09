# Phân tích và thiết kế: bảng xếp hạng shop

## 1. Input / Output

Đầu vào theo hợp đồng: `code` là `str`, `rating` là `int` hoặc `float`, `k` là `int`. Mọi mã được chuẩn hóa bằng `normalize` trước khi kiểm tra hay tra cứu. Các thao tác bị từ chối không thay đổi dữ liệu.

| Phương thức | Đầu vào | Trả về bình thường | Trường hợp biên và lỗi |
|---|---|---|---|
| `add(code, rating)` | Mã và điểm trong [0, 5] | Chuỗi `Đã thêm SL101: 4.6 sao` | Kiểm tra lần lượt mã, điểm, trùng: `Mã không hợp lệ: SL10`, `Điểm không hợp lệ: -1`, `Shop đã có: SL101`. Mã khác cách viết vẫn là một shop. |
| `update(code, rating)` | Mã shop đã có và điểm mới | Chuỗi `Đã cập nhật SL105: 3.8 -> 4.95 sao` | Kiểm tra điểm trước khi tra shop; điểm sai trả `Điểm không hợp lệ: 7`; không tìm thấy trả `Không có shop SL999`. Điểm tăng/giảm phải đổi hạng, không đổi số shop. |
| `top(k)` | Số lượng dòng cần lấy | `list[str]`, ví dụ `["1. SL102 4.9 sao"]` | `k <= 0` hoặc bảng rỗng trả `[]`; k lớn hơn n lấy cả bảng. Đồng điểm xếp mã nhỏ trước. |
| `rank_of(code)` | Mã cần tra | Chuỗi `SL103 đứng thứ 2/4` | Không có shop trả `Không có shop SL777`; chấp nhận mã viết thường, khoảng trắng hai đầu. |

`update` và `rank_of` tra mã đã chuẩn hóa; mã sai định dạng không tồn tại sẽ nhận thông báo không có shop. `is_valid_code` được giữ nguyên theo đề bài.

## 2. Thiết kế dữ liệu và hàm so sánh

- `_shops`: danh sách các tuple `(code, rating)`, luôn theo đúng thứ tự xếp hạng sau mỗi thao tác công khai.
- `_ratings`: dictionary ánh xạ mã đã chuẩn hóa sang điểm, giúp kiểm tra tồn tại và lấy điểm cũ trung bình O(1).
- Mỗi mã xuất hiện đúng một lần trong danh sách; hai cấu trúc chứa cùng tập mã và cùng điểm.

Cặp a đứng trước b nếu điểm a cao hơn b; nếu bằng điểm, mã a nhỏ hơn mã b theo so sánh chuỗi.

```text
comes_before(a, b):
    return a.rating > b.rating
           hoặc (a.rating == b.rating và a.code < b.code)

place(shop):
    nối shop vào cuối danh sách
    i = số phần tử - 1
    while i > 0 và comes_before(shop, bảng[i - 1]):
        bảng[i] = bảng[i - 1]
        i = i - 1
    bảng[i] = shop
```

Đây là một lượt chèn của Insertion sort: chỉ dịch phần tử và gán ô, không dùng `sort`, `sorted`, `insert` cho bảng. Phần danh sách trước khi chèn đã có thứ tự; dịch các cặp đứng sau shop sang phải giữ nguyên thứ tự giữa chúng.

## 3. Giải thuật update từng bước và lưu đồ

B1. Chuẩn hóa mã.

B2. Nếu điểm không thuộc [0, 5], trả thông báo lỗi ngay.

B3. Tra dictionary; nếu không có mã, trả thông báo không có shop.

B4. Lưu điểm cũ; duyệt danh sách tìm mã và xóa bản ghi cũ bằng `pop`.

B5. Chèn cặp `(code, rating)` bằng `_place`, dịch các phần tử cần thiết sang phải.

B6. Ghi điểm mới vào dictionary, trả thông báo chứa điểm cũ và mới.

Phải bỏ bản ghi cũ trước khi chèn lại để không xuất hiện hai lần và không tăng số shop. Danh sách sau khi xóa vẫn có thứ tự, nên chỉ cần một lượt chèn; thay điểm ngay tại vị trí cũ có thể phá thứ tự.

```mermaid
flowchart TD
    A([Bắt đầu]) --> B[Chuẩn hóa mã]
    B --> C{Điểm trong 0 đến 5?}
    C -- Không --> D[Trả lỗi điểm]
    C -- Có --> E{Shop tồn tại?}
    E -- Không --> F[Trả không có shop]
    E -- Có --> G[Lưu điểm cũ]
    G --> H[Tìm và xóa bản ghi cũ]
    H --> I[Chèn shop vào đúng vị trí]
    I --> J[Cập nhật dictionary]
    J --> K[Trả thông báo cập nhật]
    D --> L([Kết thúc])
    F --> L
    K --> L
```

## 4. Chạy tay bảy lệnh add

Bảng ghi theo thứ tự từ hạng 1 đến cuối.

| Lệnh | Thông báo | Bảng sau lệnh |
|---|---|---|
| `add("SL101", 4.6)` | Đã thêm SL101: 4.6 sao | SL101:4.6 |
| `add("SL102", 4.9)` | Đã thêm SL102: 4.9 sao | SL102:4.9, SL101:4.6 |
| `add(" sl103 ", 4.6)` | Đã thêm SL103: 4.6 sao | SL102:4.9, SL101:4.6, SL103:4.6 |
| `add("SL1A4", 4.0)` | Mã không hợp lệ: SL1A4 | Không đổi |
| `add("SL104", 5.3)` | Điểm không hợp lệ: 5.3 | Không đổi |
| `add("SL101", 3.0)` | Shop đã có: SL101 | Không đổi |
| `add("SL105", 3.8)` | Đã thêm SL105: 3.8 sao | SL102:4.9, SL101:4.6, SL103:4.6, SL105:3.8 |

## 5. Bộ dữ liệu thử

Các kết quả mong đợi dưới đây được suy ra từ quy tắc xếp hạng. Kết quả thực tế được ghi sau khi chạy kiểm tra. Mỗi dòng bắt đầu bằng bảng mới, trừ dòng có ghi kế tiếp.

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| Thêm `" sl103 "`, 4.6; thêm `"SL103"`, 2 | Chuẩn hóa SL103; lần hai trả `Shop đã có: SL103` | Đúng; lần đầu `Đã thêm SL103: 4.6 sao`, lần hai báo trùng |
| Thêm lần lượt SL10, SL1A4, SL1001 với điểm 4 | Cả ba bị từ chối vì mã sai | Cả ba trả `Mã không hợp lệ: ...` đúng mã |
| Thêm SL109, SL101, SL105 cùng 4.6 | SL101, SL105, SL109 | `1. SL101 4.6 sao`; `2. SL105 4.6 sao`; `3. SL109 4.6 sao` |
| Với bảng đồng điểm trên: thêm SL102 điểm -1, cập nhật SL101 điểm 7 | Hai lỗi điểm; bảng không đổi | `Điểm không hợp lệ: -1`; `Điểm không hợp lệ: 7`; so sánh bảng trước/sau bằng nhau |
| Với bảng đồng điểm trên: cập nhật SL109 thành 5 | SL109, SL101, SL105; vẫn 3 shop | Đúng thứ tự, SL109 5 sao đứng đầu |
| Kế tiếp: cập nhật SL109 thành 0 | SL101, SL105, SL109; không trùng, vẫn 3 shop | Đúng thứ tự; độ dài bằng 3 |
| `top(0)`, `top(-1)`, `rank_of(" sl777 ")` | `[]`, `[]`, `Không có shop SL777` | Khớp cả ba |
| Bảng có SL101: `add("SL10", 7)`, `add("SL101", 7)`, `update("SL999", 7)` | Lỗi mã, lỗi điểm, lỗi điểm theo đúng ưu tiên | Khớp cả ba |
| 1.000 mã SL000–SL999, 2.000 cập nhật, Random(9), điểm nguyên ngẫu nhiên 0–50 chia 10 | Đủ 1.000 shop, cả bảng đúng thứ tự, dưới 3 giây | Đúng toàn bộ 1.000 dòng; 0.2594 giây trong lần đo |

Kiểm tra dữ liệu lớn dùng bảng điểm tham chiếu độc lập để đối chiếu toàn bộ kết quả. Hàm sắp xếp chuẩn chỉ dùng trong kiểm chứng, không dùng trong triển khai bảng xếp hạng.

`python -m pytest -q`: **6 passed in 0.28s**. Kịch bản cuối tệp in đúng toàn bộ nội dung yêu cầu, gồm `SL103 đứng thứ 4/4 | SL105 đứng thứ 1/4` và `[] 4`.

Trên terminal Windows hiện tại, đặt `$env:PYTHONIOENCODING='utf-8'` trước khi chạy `python xep_hang_shop.py` để xuất được tiếng Việt. Thời gian thực tế phụ thuộc máy.

## 6. Độ phức tạp

Gọi n là số shop, m = min(k, n) khi k > 0. Mã có độ dài cố định; coi so sánh mã, số và định dạng một dòng là O(1). Dictionary có thời gian truy cập trung bình O(1).

| Phương thức | Thời gian | Bộ nhớ phụ | Lý do |
|---|---|---|---|
| `add` | O(n), tốt nhất O(1) trung bình khấu hao | O(1) khi chèn trong vùng dung lượng sẵn có | Tra trùng bằng dictionary, dịch tối đa n cặp; thêm cuối không cần dịch |
| `update` | O(n) | O(1) cho biến và bản ghi tạm | Tìm, xóa và chèn đều tối đa O(n); các lượt nối tiếp cộng lại vẫn O(n) |
| `top` | O(m); O(1) nếu k <= 0 | O(m) gồm kết quả, O(1) ngoài kết quả | Chỉ duyệt m vị trí, không sao chép cả bảng |
| `rank_of` | O(n); không tồn tại trung bình O(1) | O(1) | Tra tồn tại rồi duyệt tìm hạng |

Hai cấu trúc lưu trữ tổng cộng O(n). `add` tăng dung lượng dữ liệu thường trực O(1) mỗi shop. Với mô hình mảng động của Python, một lần cấp phát lại list/dictionary có thể cần O(n) vùng nhớ tạm; O(1) bộ nhớ phụ ở trên mô tả thuật toán dịch/chèn, không tính cơ chế cấp phát lại của container. Trường hợp dictionary va chạm xấu nhất có thể làm tra cứu O(n), không đổi cận O(n) chung của add/update/rank_of.

Nếu chạy lại Insertion sort trên bảng tùy ý sau mỗi cập nhật, cận tổng quát là O(n²) thời gian, O(1) bộ nhớ phụ. Tuy nhiên, nếu bảng trước đó đã xếp và chỉ một shop đổi điểm, chỉ O(n) cặp có thể đảo thứ tự, nên Insertion sort chuẩn trên chính dữ liệu gần có thứ tự này cũng đạt O(n). Cách xóa rồi chèn diễn đạt trực tiếp việc chỉ một shop thay đổi và không cần thực hiện lại vòng lặp ngoài trên toàn bảng. Với u cập nhật, cách hiện tại mất O(u·n); không nên khẳng định cách xếp lại luôn mất O(u·n²) cho dữ liệu đặc biệt này.
