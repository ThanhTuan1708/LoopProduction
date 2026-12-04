# Trang web studio Loop Production

Trang tĩnh NHIỀU TRANG (mỗi mục menu một trang, như haydaymedia.vn): `/`, `/gioi-thieu/`, `/album/`, `/dich-vu/`,
`/bang-gia/`, `/anh-cuoi/`, `/lien-he/` (mỗi trang con là thư mục có `index.html`, máy chủ web nào cũng phục vụ được).
Thường chạy cùng máy chủ trang khách (`TRANG/may_chu.py` phục vụ trang này ở `/`, trang khách ở `/k/…`, `/c/…`).

## Sửa nội dung
- KHÔNG sửa thẳng các `index.html` (bị ghi đè). Sửa khối trong `nguon/*.html` hoặc phần TRANG trong `xay.py`, rồi chạy `python xay.py`.
- Đầu trang / menu / chân trang: `xay.py` (dau_trang, CHAN). CSS chung: `chung.css`. JS chung: `chung.js`.
- Bản một-trang cũ đã cắt thành các khối trong `nguon/` (bia, gioi-thieu, chuyen, noi-bat, gallery, dich-vu, bang-gia, anh-cuoi, dat, lien-he, noi).

- Bố cục theo nhịp haydaymedia.vn (thanh trên tên ở giữa, bìa tràn màn hình, giới thiệu 2 ảnh lệch, câu chuyện nền tối,
  Feature Wedding, Gallery dải dọc, Dịch vụ, Bảng giá, Đặt lịch, Liên hệ, chân trang bạc hà, nút Zalo nổi).
  Nội dung, logo, ảnh, chữ là của Loop; KHÔNG chép của HayDay.
- Bảng giá lấy từ `E:\WEB\Bang-gia-Loop-Production.png` (10/2026). Đổi giá: sửa khối `<section class="gia">` trong index.html.
- Phông: `phong/` Cormorant Garamond (SIL OFL 1.1), tải từ Google Fonts 04/12/2026, tự phục vụ.
- Logo: `anh/logo-den.png`, `logo-trang.png`, `logo-bieu-tuong.png` (làm từ `E:\WEB\particularLoop.png`, nền trong suốt).
- Form liên hệ: trang tĩnh nên KHÔNG lưu dữ liệu khách; bấm gửi = chép sẵn tin nhắn rồi mở Zalo 0989022432.

## PHẢI làm trước khi đưa lên mạng
- Ảnh hiện là ẢNH MẪU (`E:\2 CONG CU SU KIEN\mau hinh`, đám cưới khách thật): thay bằng ảnh đã được cô dâu chú rể ĐỒNG Ý
  (thay tệp trong `anh/` cùng tên, hoặc sửa đường dẫn trong index.html).
- Chưa có: video phim cưới, lời nhận xét khách (chỉ dùng lời thật, không bịa), Facebook / TikTok của studio, tên miền.
