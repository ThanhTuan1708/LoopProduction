# Trang web studio Loop Production

Trang tĩnh NHIỀU TRANG (mỗi mục menu một trang, như haydaymedia.vn): `/`, `/san-pham/`, `/dich-vu/`, `/vay-cuoi/` (Váy cưới: sắp ra mắt),
`/bang-gia/`, `/anh-cuoi/`, `/lien-he/`, `/dat-lich/` (+ `/admin/` quản trị) (mỗi trang con là thư mục có `index.html`, máy chủ web nào cũng phục vụ được).
Thường chạy cùng máy chủ trang khách (`TRANG/may_chu.py` phục vụ trang này ở `/`, trang khách ở `/k/…`, `/c/…`).

## Sửa nội dung
- KHÔNG sửa thẳng các `index.html` (bị ghi đè). Sửa khối trong `nguon/*.html`, dữ liệu trong `nguon/*.json` hoặc phần TRANG trong `xay.py`, rồi chạy `python xay.py`.
- Admin sửa được hầu hết chữ ngay trên trang (tab "Sửa trang web" của `/admin/`, `admin-web.js`), nên **chạy `git pull` trước khi sửa trên máy**.
  - `nguon/*.html`: `xay.py` (`gan_ma_nguon`) tự gắn `data-s="<tệp>-<số>"` cho mọi đoạn chữ và số cho `data-l` (mục thêm / xoá được: viết `data-l` không số
    vào thẻ mới là đủ). Mã không bao giờ đổi; đừng xoá. Số điện thoại / mạng xã hội trong khối viết `{{DT}}`, `{{DT_DEP}}`, `{{ZALO}}`, `{{FACEBOOK}}`, `{{TIKTOK}}`.
  - `nguon/trang.json`: tiêu đề + mô tả Google, banner từng trang (`trang`), tiêu đề các khối tự dựng (`chu`, `{so_bo}` = số bộ ảnh). `nguon/cai-dat.json`: điện thoại,
    mạng xã hội, chi nhánh, dòng bản quyền. `nguon/video.json`: video TikTok / Facebook cố định (không dùng YouTube). `nguon/phong-cach.json`: phong cách để khách lọc bộ ảnh ở trang Sản phẩm (`chon_phong_cach()`; mỗi bộ ghi `phong_cach` trong `chu-de.json`). `nguon/chu-de-cai-dat.json`: cách chọn chủ đề (`che_do`: ngau-nhien / chon / theo-ngay / co-dinh, `phut`, `giu_mau`). `/gioi-thieu/`, `/video/`, `/album/` chỉ còn là trang chuyển hướng (`CHUYEN`). `nguon/thu-tu-bo-anh.json`: thứ tự hiện các bộ ảnh cưới (`thu_tu_hien()`; `[]` = mới nhất trước). Chữ từ JSON có `data-jh` / `data-j` (đoạn bài viết: `data-jl`).
- Đầu trang / menu / chân trang: `xay.py` (dau_trang, chan_trang). CSS chung: `chung.css`. JS chung: `chung.js`.
- Bản một-trang cũ đã cắt thành các khối trong `nguon/` (bia, gioi-thieu, chuyen, noi-bat, gallery, dich-vu, bang-gia, anh-cuoi, dat, lien-he, noi).

- Bố cục theo nhịp haydaymedia.vn (thanh trên tên ở giữa, bìa tràn màn hình, giới thiệu 2 ảnh lệch, câu chuyện nền tối,
  Feature Wedding, Gallery dải dọc, Dịch vụ, Bảng giá, Đặt lịch, Liên hệ, chân trang bạc hà, nút Zalo nổi).
  Nội dung, logo, ảnh, chữ là của Loop; KHÔNG chép của HayDay.
- Bảng giá lấy từ `E:\WEB\Bang-gia-Loop-Production.png` (10/2026). Đổi giá: sửa `nguon/bang-gia.html` VÀ giá gói trong hàm `doanh_nghiep()` của `xay.py` (dữ liệu cho Google), rồi chạy `python xay.py`.
- Phông: `phong/` Cormorant Garamond (SIL OFL 1.1), tải từ Google Fonts 04/12/2026, tự phục vụ.
- Logo: `anh/logo-den.png`, `logo-trang.png`, `logo-bieu-tuong.png` (làm từ `E:\WEB\particularLoop.png`, nền trong suốt).
- Form liên hệ: trang tĩnh nên KHÔNG lưu dữ liệu khách; bấm gửi = chép sẵn tin nhắn rồi mở Zalo 0989022432.

## Sửa ảnh từ trang quản trị (admin-anh.js)
- Tab **Bộ ảnh cưới** / **Ảnh của trang** của `/admin/` ghi thẳng vào repo GitHub (`GITHUB` đầu `xay.py`) bằng GitHub API:
  mỗi lần lưu là một commit `Admin: …` lên `main`; `.github/workflows/pages.yml` chạy `xay.py` rồi đưa web lên. Mã GitHub ở Firestore `bi_mat/github`.
  Hướng dẫn tạo mã: `HUONG-DAN-ADMIN.md`. Trước khi sửa mã trên máy: `git pull`.
- Ảnh mới của bộ ảnh nhận số chưa dùng (`so_cuoi` trong `chu-de.json`). Ảnh lẻ (`anh/*.jpg|png`) thay cùng tên, nên `phien_ban_anh()` gắn `?v=<mã nội dung>`
  vào mọi đường dẫn ảnh lẻ trong HTML, và chủ đề "mau" có `v` trong `chu-de.js` (Cloudflare giữ ảnh 1 ngày).
- `anh_le()` trong `xay.py` liệt kê ảnh lẻ + trang dùng ảnh đó cho mục "Ảnh của trang" (`window.LOOP_ANH_LE`).

## Sản phẩm, đặt lịch, quản trị
- **`/san-pham/`** (trước là `/album/`, trang cũ tự chuyển hướng): bộ ảnh cưới (mỗi chủ đề một thẻ), mục **Video**, mục **Content**
  nhúng kênh TikTok @loopproduction.vn + trang Facebook (chỉ tải khi khách cuộn tới). Video: admin thêm trong `/admin/`,
  hoặc ghi cố định vào `VIDEO = [...]` trong `xay.py` (link TikTok / Facebook / YouTube).
- **Ảnh không mất mặt người**: `python tam_anh.py` tìm vùng khuôn mặt của mọi ảnh trong `anh/` (bộ dò có sẵn của Windows,
  `nguon/do-mat.ps1`) và ghi `nguon/tam-anh.json`; `xay.py` thêm `object-position` cho ảnh, `chu-de.js` làm việc đó cho ảnh đổi theo chủ đề.
  Thêm bộ ảnh mới: chạy `python tam_anh.py` (chỉ tính ảnh mới) rồi `python xay.py`. Ảnh dò sai: sửa tay số `[x, y]` thành `[x, y, "tay"]`.
- **Chữ chỉ đen (#0A0A0A) / trắng**: khối cuối `chung.css` đặt lại biến màu trên `body` (nền vẫn đổi theo chủ đề ảnh, chữ thì không).
- **3 nút tròn nổi** (`nguon/noi.html`): Mạng xã hội (mở Zalo · TikTok · Facebook), Gọi điện, Đặt lịch.
- Khối bài viết cuối trang: mọi trang trừ những trang trong `KHONG_BAI` (`xay.py`: Liên hệ, Bảng giá, Dịch vụ, 404, Bài viết).
- **Video** (`VIDEO` trong `xay.py`): trang chủ (sau Sản phẩm nổi bật) và trang Sản phẩm. 2 tab TikTok / Facebook (đã bỏ YouTube), hiện dần bằng nút "Xem thêm".
  TikTok hiện ảnh bìa, bấm mới tải trình phát (ảnh bìa TikTok lưu ở `anh/video/`). Video Facebook phải là video
  **cho phép nhúng** (video dùng nhạc có bản quyền sẽ báo "Unavailable" nên đã loại).
- **`/bai-viet/`**: mỗi bộ ảnh một bài "kịch bản ngày cưới" (chữ trong `nguon/bai-viet.json`: tieu, mo, muc [[tiêu đề, đoạn]], youtube).
  Mọi trang (trừ 404 và trang Bài viết) có khối 3 bài viết ở cuối, mỗi trang một nhóm bài khác nhau.
  Thêm bài: thêm mục vào `bai-viet.json` với `id` = mã bộ ảnh (`anh/chu-de/<mã>/`), chạy `python xay.py`.
- Trang bộ ảnh: lưới xếp theo hàng (mỗi hàng cao bằng nhau, lấp kín bề ngang). Mỗi bộ tối đa 60 ảnh (`lam_chu_de.py -n 60`).
- **`/dat-lich/`** (`dat-lich.js`): lịch tháng, ngày đã kín lịch màu xám, ngày thường (thứ 2 – thứ 5, `NGAY_THUONG`) ghi giảm giá + quà
  ngay trên ô ngày. `GIA_LAP_LICH = True`: tự đánh dấu một số ngày mẫu đã kín (chủ yếu cuối tuần) cho lịch trông như thật;
  có dữ liệu đặt lịch thật rồi thì đổi thành `False`. Khách chọn ngày, điền tên + số điện thoại -> yêu cầu vào Firebase (admin duyệt). Chưa có Firebase: gửi qua Zalo.
- Mọi trang (trừ Đặt lịch, 404) kết thúc bằng dải "Đặt lịch ngày cưới" (`nguon/dat.html`); menu có nút Đặt lịch;
  nút tròn nổi (`nguon/noi.html`) bấm mở: Đặt lịch, Zalo, Gọi, Facebook, TikTok.
- **`/admin/`** (`admin.js`, `admin.css`, Firebase): đăng nhập email + mật khẩu; duyệt / từ chối / xoá yêu cầu, bật tắt ngày kín lịch,
  ưu đãi ngày thường + ưu đãi riêng từng ngày, thêm / xoá / sắp xếp video. Cách bật: `../HUONG-DAN-ADMIN.md`, luật bảo mật `../firestore.rules`.

## SEO Google (do `xay.py` tự dựng)
- Mỗi trang: tiêu đề + mô tả riêng có từ khoá, thẻ Open Graph (ảnh xem trước khi gửi link Zalo / Facebook), mỗi trang một thẻ H1
  hiện ra (trang chủ: "Loop Production" + dòng "Phóng sự cưới · Chụp ảnh & quay phim cưới TP.HCM").
- Ảnh khi chia sẻ link: `anh/chia-se.jpg` (1200x630, ảnh thật của Loop, bộ Tứ Thời & Hồng Phúc); trang đám cưới dùng ảnh bìa của đám cưới đó.
- Trang chủ + Liên hệ: dữ liệu doanh nghiệp (schema.org LocalBusiness: tên, địa chỉ, điện thoại, giá các gói, chi nhánh Long An, Facebook + TikTok + Zalo trong sameAs).
- **Mỗi đám cưới một trang** `/san-pham/<mã>/` (tự dựng từ `anh/chu-de/<mã>/chu-de.json`): câu chuyện (bài Facebook), trọn bộ ảnh có
  chữ mô tả, breadcrumb Trang chủ › Sản phẩm › tên, dữ liệu ImageGallery (ảnh ghi tác giả / bản quyền Loop Production).
  Trang Sản phẩm có thẻ dẫn sang từng đám cưới. **Viết thêm cho Google** (càng thật càng tốt) trong chu-de.json rồi chạy `xay.py`:
  `"bai": "đoạn 1\n\nđoạn 2"` (kể về ngày cưới, lễ gia tiên, tiệc…), `"dia_diem": "Nhà hàng …, Tiền Giang"`, đổi `"ten"` nếu muốn.
- `sitemap.xml` có ngày sửa (`lastmod`, trang không đổi giữ ngày cũ) và **sitemap ảnh** (ảnh từng trang, để Google Hình ảnh thấy cả ảnh do JS gắn).
- `robots.txt`, `404.html` (Google không đưa vào kết quả). Ảnh album có chữ mô tả (alt) lấy từ các khối `nguon/`.
- **Khi có tên miền**: điền `TEN_MIEN = "https://..."` ở đầu `xay.py`, chạy `python xay.py` -> có thêm canonical, og:url,
  breadcrumb, `sitemap.xml`. Sau đó vào Google Search Console thêm tên miền và gửi `sitemap.xml`.
- Nên làm thêm: Google Business Profile (Google Maps) cho studio, cùng địa chỉ + số điện thoại như trên trang.

## Bản đồ, xem ảnh, điện thoại
- Bản đồ Google (không cần khoá API), mỗi chi nhánh một bản đồ, ở cuối trang chủ và trang Liên hệ: hàm `ban_do()` trong `xay.py`. Địa chỉ phải ghi đúng
  kiểu Google ("510 Đ. Kinh Dương Vương, …, Việt Nam") thì mới có ghim đỏ đúng số nhà.
- Album / Gallery: chạm ảnh mở khung xem lớn ngay trên trang (vuốt trái phải chuyển ảnh, vuốt xuống / nút Back để đóng) - `chung.js`.
- Điện thoại: Gallery thành hàng ảnh vuốt ngang, menu khoá cuộn và tự đóng khi chọn mục.

## Chủ đề ảnh (mỗi bộ ảnh cưới = một chủ đề web)
- Mỗi lượt khách vào web, trang chọn NGẪU NHIÊN một chủ đề (khác lượt trước): toàn bộ ảnh (bìa, banner, giới thiệu,
  Feature Wedding, Gallery, dịch vụ, album "Tất cả khoảnh khắc") và màu nhấn (nút, menu, nền nhạt, dải màu) đổi theo bộ ảnh.
  Chuyển trang vẫn giữ chủ đề; rời web quá `DOI_CHU_DE_SAU_PHUT` (30 phút, đầu `xay.py`) thì lượt sau đổi chủ đề.
- Thêm chủ đề từ một bài Facebook đã tải (tool `D:\downloadfber`), rồi dựng lại:
  `python lam_chu_de.py <thư mục bài> <mã-khong-dau> "<Tên hiển thị>"` rồi `python xay.py`.
  Ảnh vào `anh/chu-de/<mã>/` (30 ảnh đẹp nhất, đủ ảnh ngang + dọc). Màu do `xay.py` chọn từ màu có thật trong ảnh, khác màu các chủ đề khác;
  ép màu: thêm `"chinh": 200, "nhan": 30` (độ) vào `anh/chu-de/<mã>/chu-de.json`. Bỏ chủ đề: xoá thư mục đó rồi chạy `xay.py`.
- Bộ ảnh mẫu trong `anh/` cũng là một chủ đề (màu xanh lá gốc): tắt bằng `GIU_BO_MAU = False` trong `xay.py`.
- Xem thử một chủ đề: `/?chu-de=<mã>` (vd. `/?chu-de=mau`).
- Cách chạy: `nguon/chu-de.js` (xay.py ghép dữ liệu thành `chu-de.js`, nạp trong `<head>` trước CSS nên không nháy màu).
  Ảnh đổi theo chủ đề có `data-o="<mã ảnh mẫu>"` và KHÔNG có `src` trong HTML (để không tải thừa ảnh mẫu); mỗi vị trí nhận
  một ảnh cùng hướng ngang / dọc của chủ đề. Màu: biến CSS trong `:root` của `chung.css`.

## PHẢI làm trước khi đưa lên mạng
- Ảnh hiện là ẢNH MẪU (`E:\2 CONG CU SU KIEN\mau hinh`, đám cưới khách thật): thay bằng ảnh đã được cô dâu chú rể ĐỒNG Ý
  (thay tệp trong `anh/` cùng tên, hoặc sửa đường dẫn trong index.html).
- Chưa có: lời nhận xét khách (chỉ dùng lời thật, không bịa), tên miền, dự án Firebase (xem `../HUONG-DAN-ADMIN.md`).
