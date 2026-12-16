# Hướng dẫn bật trang quản trị (admin) và đặt lịch online

Web Loop là trang tĩnh (GitHub Pages). Phần cần lưu dữ liệu (yêu cầu đặt lịch, ngày đã kín lịch, ưu đãi) dùng **Firebase** của Google, gói miễn phí (Spark) là đủ.

Khi chưa làm các bước dưới đây, web vẫn chạy bình thường: lịch hiện ưu đãi ngày thường, khách bấm "Gửi yêu cầu" thì tin nhắn được chép sẵn và mở Zalo. Trang `/admin/` báo "Chưa kết nối Firebase".

## 1. Tạo dự án Firebase (khoảng 10 phút)

1. Vào <https://console.firebase.google.com>, đăng nhập Google của studio, bấm **Create a project / Tạo dự án** (VD: `loop-production`). Google Analytics: tắt cũng được.
2. **Build → Authentication → Get started → Sign-in method → Email/Password → Enable → Save.**
3. **Authentication → Users → Add user**: nhập email và mật khẩu cho người quản trị (mỗi người một tài khoản). Sau khi tạo, chép cột **User UID** của từng người.
4. **Build → Firestore Database → Create database** → chọn vị trí `asia-southeast1 (Singapore)` → **Start in production mode**.
5. **Firestore → Rules**: xoá hết, dán toàn bộ nội dung tệp [`firestore.rules`](firestore.rules) trong repo này → **Publish**.
6. **Firestore → Data → Start collection**:
   - Collection ID: `quan_tri`
   - Document ID: dán **User UID** ở bước 3, thêm một field bất kỳ (VD `ten` = `Tuấn`) → Save.
   - Thêm admin khác: thêm tài liệu mới trong `quan_tri` với ID là UID của người đó.
7. **Project settings (bánh răng) → General → Your apps → biểu tượng `</>` (Web)** → đặt tên app → **Register app**. Firebase hiện đoạn `const firebaseConfig = { apiKey: ..., authDomain: ..., projectId: ..., ... }`: chép lại.
8. **Authentication → Settings → Authorized domains**: thêm tên miền web (VD `loopproduction.vn`, và `thanhtuan1708.github.io` nếu còn dùng địa chỉ GitHub Pages).

> Cấu hình web của Firebase (apiKey, projectId…) là thông tin **công khai**, được phép nằm trong mã trang web. Dữ liệu được bảo vệ bằng luật ở bước 5, không phải bằng việc giấu apiKey.

## 2. Gắn cấu hình vào web

Mở `website/xay.py`, tìm dòng `FIREBASE = {}` và dán cấu hình vào, dạng:

```python
FIREBASE = {
    "apiKey": "AIza...",
    "authDomain": "loop-production.firebaseapp.com",
    "projectId": "loop-production",
    "storageBucket": "loop-production.firebasestorage.app",
    "messagingSenderId": "1234567890",
    "appId": "1:1234567890:web:abc123",
}
```

Rồi dựng lại web: `python website/xay.py`, commit và push.

## 3. Dùng trang quản trị

Mở `https://<tên miền>/admin/` → đăng nhập bằng email / mật khẩu ở bước 3.

| Mục | Làm được gì |
|---|---|
| **Sửa trang web** (mở sẵn) | Trang web thật hiện ngay trong trang quản trị. Chọn trang ở ô trên cùng (hoặc bấm "Xem" rồi bấm link để đi trang khác). **Bấm vào chữ** để sửa: Enter là xong, Shift+Enter xuống dòng, Esc huỷ; nút **B / I / Link** để in đậm, nghiêng, gắn đường dẫn. **Rê chuột lên một mục** (thẻ dịch vụ, gói giá, dòng trong danh sách, bước làm việc…) để **＋ Thêm** (nhân bản mục đó, rồi sửa chữ) hoặc **✕ Xoá mục**. **Rê lên ảnh** để **Thay ảnh**, **◎ Tâm** (chọn tâm ảnh) hoặc **✕ Xoá ảnh**: ảnh được bỏ ở đúng chỗ đó, tệp ảnh vẫn còn; xoá nhầm thì bấm **Ảnh đã xoá** ở thanh trên cùng để hiện lại. Ảnh bìa trang chủ có nút **‹ ›** để chuyển từng ảnh (luôn phải còn ít nhất một ảnh); bật **Điện thoại** để thay ảnh bìa dọc của màn hình điện thoại. Ảnh của bộ ảnh cưới (trang bộ ảnh, thẻ ở trang Sản phẩm) còn có **＋ Thêm ảnh** (chèn sau ảnh đó), **★ Bìa**; **✕ Xoá ảnh** ở đây là xoá hẳn khỏi bộ, không hiện lại được. Sửa ảnh được lưu lên web ngay, không cần bấm Lưu. Trang bộ ảnh có mục **Phim cưới**: bấm **＋ Tải video lên** để chọn tệp video .mp4 trong máy (tối đa 70 MB, nên dưới 40 MB), video hiện ngay trên trang; **⟳ Đổi video** / **✕ Xoá video** để thay hoặc bỏ. Bộ chưa có video thì khách không thấy mục này. Nút **Tiêu đề Google** (tiêu đề + mô tả hiện trên Google, Zalo, Facebook của trang đang xem), **Liên hệ & chi nhánh** (số điện thoại, Zalo, mạng xã hội, địa chỉ, bản đồ, dòng chân trang). **Phong cách** (mục Sản phẩm có 4 phong cách: Vui vẻ · Hoạt náo, Nhẹ nhàng · Lãng mạn, Ấm áp · Gia đình, Sang trọng · Tinh tế): rê lên thẻ bộ ảnh, bấm **✦ Phong cách** để chọn bộ đó thuộc phong cách nào (được chọn nhiều); rê lên ảnh của một phong cách (4 ô ở trang Sản phẩm, trang `/phong-cach/…`), bấm **✦ Ảnh phong cách** để chọn ảnh đại diện (★), thêm ảnh từ các bộ, xếp thứ tự hoặc bỏ bớt. Bỏ ảnh ở đây không xoá ảnh khỏi bộ ảnh cưới. Tên và lời tả phong cách: bấm vào chữ trên ô để sửa. Chữ viền xanh là đã sửa chưa lưu; bấm **Lưu lên web** (một lần cho mọi thay đổi, ở mọi trang). |
| **Yêu cầu đặt lịch** | Xem yêu cầu khách gửi (tên, số điện thoại, gói, chi nhánh, ghi chú), bấm số để gọi hoặc mở Zalo. **Duyệt** thì ngày đó hiện "Đã kín lịch" trên web; **Từ chối**; **Huỷ duyệt**; **Xoá**. |
| **Lịch & ưu đãi** | Bấm một ngày trên lịch: bật / tắt "Đã kín lịch" (VD lịch nhận qua điện thoại), đặt ưu đãi riêng cho ngày đó. Ưu đãi ngày thường: chọn các thứ (mặc định thứ 2 – thứ 5) và nhập mức giảm giá, quà tặng; chữ này hiện ngay trên lịch của khách. |
| **Chủ đề web** | Chọn cách web đổi chủ đề (ảnh bìa, banner, màu nhấn lấy từ một bộ ảnh): **ngẫu nhiên mỗi lượt khách** (mặc định), **ngẫu nhiên trong các bộ tôi chọn** (có nút chọn nhanh theo phong cách), **mỗi ngày một bộ** (lần lượt), hoặc **cố định một bộ**. Chỉnh số phút giữ chủ đề cho mỗi khách, bật / tắt bộ ảnh mẫu (màu xanh lá gốc). Nút **Xem thử** mở web với chủ đề đó. Bấm **Lưu lên web**. |
| **Bộ ảnh cưới** | Đổi thứ tự các bộ ảnh hiện trên web (kéo thả, ◀ ▶, ⇤ Đầu, rồi **Lưu thứ tự lên web**; chưa xếp thì bộ mới nhất lên trước; cũng đổi được trong "Sửa trang web" bằng cách rê chuột lên thẻ bộ ảnh ở trang Sản phẩm). Tạo bộ ảnh mới; sửa tên, ngày, địa điểm, câu chuyện, **phong cách** (bộ ảnh hiện ở trang của những phong cách được chọn; bộ mới nhớ chọn ít nhất một phong cách để khách tìm thấy); thêm ảnh (kéo thả hoặc chọn từ máy), xoá ảnh, kéo thả đổi thứ tự, ★ chọn ảnh bìa (ảnh ngang), ◎ chọn tâm ảnh (chỗ giữ lại khi web cắt ảnh, thường là khuôn mặt); xoá cả bộ. |
| **Ảnh của trang** | Thay ảnh bìa, banner, ảnh các mục, ảnh chia sẻ Zalo / Facebook, logo. Ảnh JPG được cắt đúng tỉ lệ ảnh cũ (bấm vào ảnh để chọn vùng giữ lại) nên không vỡ bố cục; chọn tâm ảnh. **Xoá**: đánh dấu những chỗ muốn bỏ ảnh; **Ảnh đã xoá** để hiện lại. Ảnh bìa, banner ở đây thuộc "Bộ ảnh mẫu": khi web đổi chủ đề ngẫu nhiên, khách chỉ thấy lúc vào trúng bộ này (muốn luôn thấy: **Chủ đề web** → cố định **Bộ ảnh mẫu**). |

Quên mật khẩu: bấm **Quên mật khẩu** ở trang đăng nhập, Firebase gửi thư đặt lại.

### Ảnh: cách hoạt động và kết nối GitHub (làm một lần)

Ảnh không lưu trên Firebase (Firebase Storage cần gói trả phí) mà nằm ngay trong repo GitHub (`website/anh/`). Khi bấm **Lưu**, trang quản trị:
1. thu nhỏ ảnh ngay trên máy (ảnh lớn cạnh dài 2000px, ảnh nhỏ 900px, như `lam_chu_de.py`);
2. ghi ảnh + `chu-de.json` / `co_anh.json` / `nguon/tam-anh.json` vào repo thành **một commit** trên nhánh `main` (tên commit bắt đầu bằng `Admin:`);
3. GitHub Actions (`.github/workflows/pages.yml`) chạy `xay.py` rồi đưa web lên, khoảng 2–3 phút. Trang quản trị báo khi web cập nhật xong.

Để ghi được vào repo, trang quản trị cần một **mã GitHub** (fine-grained token). Chủ repo (`ThanhTuan1708`) tạo một lần:
1. Mở <https://github.com/settings/personal-access-tokens/new>.
2. **Token name**: `Loop admin`; **Expiration**: 1 năm.
3. **Repository access**: *Only select repositories* → `ThanhTuan1708/LoopProduction`.
4. **Permissions → Repository permissions**: **Contents** = *Read and write*; **Actions** = *Read-only*.
5. **Generate token**, chép mã `github_pat_…`, mở `/admin/` → tab **Bộ ảnh cưới** → dán vào ô **Kết nối GitHub**.

Mã lưu ở Firestore `bi_mat/github` (luật ở `firestore.rules`: chỉ admin đọc được), nên mọi máy của admin dùng chung. Mã hết hạn thì trang quản trị tự hiện lại ô dán mã.

Lưu ý:
- Ảnh bìa, banner các trang là **vị trí đổi theo chủ đề**: mỗi lượt khách vào, web lấy ảnh từ một bộ ảnh cưới ngẫu nhiên. Ảnh trong mục "Ảnh của trang" là "Bộ ảnh mẫu", chỉ là một trong các chủ đề (xem thử: thêm `?chu-de=mau` vào đường dẫn web).
- Ảnh lẻ thay cùng tên tệp, nên `xay.py` gắn `?v=<mã nội dung>` vào đường dẫn ảnh: Cloudflare (giữ ảnh 1 ngày) không hiện ảnh cũ.
- Ảnh iPhone dạng HEIC: chuyển sang JPG trước khi tải lên.
- Trang quản trị commit thẳng lên `main`: **trước khi sửa mã trên máy, chạy `git pull`**.
- Xoá nhầm: ảnh vẫn còn trong lịch sử GitHub, lấy lại bằng `git revert <commit Admin: …>`.

### Sửa trang web: chữ được ghi vào đâu

Mỗi lần **Lưu lên web** là một commit `Admin: sửa nội dung web` vào repo, rồi GitHub dựng lại web (2–3 phút), như phần ảnh.
- Chữ các khối (giới thiệu, dịch vụ, bảng giá, ảnh cưới, đặt lịch, liên hệ…): `website/nguon/*.html`. Mỗi đoạn chữ có mã `data-s="<tệp>-<số>"`, mỗi mục thêm / xoá được có `data-l` để trình sửa tìm lại đúng chỗ. **Đừng xoá các mã này** khi sửa tay.
- Ảnh đã xoá khỏi trang: `website/nguon/anh-an.json` (mỗi vị trí ảnh có mã `data-a="<tệp>-a<số>"`, banner là `banner-<trang>`; bỏ một dòng trong tệp là ảnh hiện lại).
- Chữ banner, tiêu đề các khối tự dựng, tiêu đề + mô tả Google: `website/nguon/trang.json`.
- Liên hệ, chi nhánh: `website/nguon/cai-dat.json`. Phong cách (tên, lời tả, ảnh): `website/nguon/phong-cach.json`; mỗi bộ ảnh ghi `phong_cach` trong `chu-de.json`. Cách chọn chủ đề: `website/nguon/chu-de-cai-dat.json`.
- Tên, câu chuyện, địa điểm bộ ảnh cưới: `anh/chu-de/<mã>/chu-de.json`.
- Một khối dùng ở nhiều trang (VD "Đặt lịch ngày cưới" ở cuối mọi trang): sửa một chỗ là đổi ở mọi trang.

## 4. Những phần vẫn sửa trong mã nguồn

Menu, bố cục, màu, phông (`chung.css`), các nút do `xay.py` tự thêm (VD "Xem tất cả sản phẩm"), giá gói trong dữ liệu cho Google (`doanh_nghiep()` trong `xay.py`: đổi giá ở bảng giá thì sửa cả chỗ này). Sửa xong chạy `python website/xay.py` rồi push (nhớ `git pull` trước). Thêm nhanh một bộ ảnh từ thư mục tải về vẫn dùng được `website/lam_chu_de.py`.

## Chống spam (tuỳ chọn)

Ai cũng gửi được yêu cầu đặt lịch (đúng ý đồ), luật Firestore đã giới hạn độ dài và định dạng. Nếu sau này bị spam nhiều, bật **App Check** (reCAPTCHA v3) trong Firebase Console.
