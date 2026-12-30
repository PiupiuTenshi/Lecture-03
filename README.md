# Chương 03 — Logical Clock Simulator

- **Trường** — Học viện Công nghệ Bưu chính Viễn thông - Phân viện Thành phố Hồ Chí Minh
- **Khoa** — Công nghệ Thông tin 2
- **Học phần** — INT1405 Hệ thống Phân tán
- **Sinh viên** — Phạm Minh Sáng (N23DCCN051)
- **Email trường** — n23dccn051@student.ptithcm.edu.vn

## Đề bài

Mô phỏng ba tiến trình đồng thời P0, P1 và P2 bằng ba luồng Python giao tiếp qua các hàng đợi an toàn cho đa luồng. Cập nhật đồng hồ Lamport và Vector Clock cho sự kiện nội bộ, gửi tin và nhận tin. In nhật ký sự kiện, so sánh vector và phát hiện xung đột giữa các thao tác ghi đồng thời.

## Quy tắc đồng hồ

Mỗi tiến trình có một đồng hồ Lamport `L` và một vector `V` với ba thành phần theo thứ tự P0, P1, P2.

| Sự kiện | Lamport | Vector |
| --- | --- | --- |
| Nội bộ hoặc gửi | Tăng `L` thêm 1 | Tăng thành phần của tiến trình thêm 1 |
| Nhận | `L = max(L_local, L_msg) + 1` | Lấy max theo từng thành phần với vector của tin, rồi tăng thành phần của tiến trình nhận |

Mỗi tin mang bản sao bất biến của hai đồng hồ tại thời điểm gửi. Một lần ghi đi trước lần ghi khác theo quan hệ nhân quả nếu vector của nó nhỏ hơn hoặc bằng ở mọi thành phần và nhỏ hơn ở ít nhất một thành phần. Nếu hai vector khác nhau và không vector nào đi trước vector còn lại, hai sự kiện đồng thời. Chương trình đánh dấu `CONFLICT` khi hai lần ghi đồng thời cùng tác động lên một khóa.

## Cài đặt và chạy

Cài Python 3.9 trở lên. Chương trình dùng thư viện chuẩn Python. Mở terminal tại thư mục chứa mã nguồn và chạy lệnh sau.

```sh
python logical_clock_simulator.py
```

Chương trình tự thoát sau khi ba luồng hoàn thành. Thứ tự các dòng độc lập có thể thay đổi tùy lịch chạy của hệ điều hành.

## Dữ liệu mô phỏng và kết quả

1. P0 ghi `x=A` rồi gửi `m01` cho P1. P1 ghi `x=B` trước khi nhận `m01`.
2. Sau khi nhận `m01`, P1 ghi `x=C` rồi gửi `m12` cho P2.
3. P2 nhận `m12`, gửi `m20` về P0 và P0 nhận tin.

Hai lần ghi A và B có vector `(1, 0, 0)` và `(0, 1, 0)`, nên đồng thời và tạo xung đột. Lần ghi C có vector `(2, 3, 0)` và đi sau cả A lẫn B theo quan hệ nhân quả. [Nhật ký chạy đầy đủ](trace.txt) ghi lại cả ba lần gửi và nhận cùng hai đồng hồ sau mỗi sự kiện.

## Ảnh minh chứng

Ảnh hiển thị output của lần chạy chương trình.

![Nhật ký Lamport, Vector Clock và kết quả so sánh ba lần ghi](images/clock-trace.png)
