# Hướng dẫn bật trang quản trị (admin) và đặt lịch online

Web Loop là trang tĩnh (GitHub Pages). Phần cần lưu dữ liệu (yêu cầu đặt lịch, ngày đã kín lịch, ưu đãi, video) dùng **Firebase** của Google, gói miễn phí (Spark) là đủ.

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
| **Yêu cầu đặt lịch** | Xem yêu cầu khách gửi (tên, số điện thoại, gói, chi nhánh, ghi chú), bấm số để gọi hoặc mở Zalo. **Duyệt** thì ngày đó hiện "Đã kín lịch" trên web; **Từ chối**; **Huỷ duyệt**; **Xoá**. |
| **Lịch & ưu đãi** | Bấm một ngày trên lịch: bật / tắt "Đã kín lịch" (VD lịch nhận qua điện thoại), đặt ưu đãi riêng cho ngày đó. Ưu đãi ngày thường: chọn các thứ (mặc định thứ 2 – thứ 5) và nhập mức giảm giá, quà tặng; chữ này hiện ngay trên lịch của khách. |
| **Video** | Dán link video TikTok / Facebook / YouTube để hiện ở mục Video của trang Sản phẩm; đổi thứ tự, xoá. |

Quên mật khẩu: bấm **Quên mật khẩu** ở trang đăng nhập, Firebase gửi thư đặt lại.

## 4. Những phần vẫn sửa trong mã nguồn

Bộ ảnh cưới (thêm bằng `website/lam_chu_de.py`), bảng giá, chữ giới thiệu, địa chỉ chi nhánh vẫn nằm trong `website/xay.py` và `website/nguon/`. Sửa xong chạy `python website/xay.py` rồi push. Ảnh không đưa lên Firebase vì Firebase Storage cần gói trả phí.

## Chống spam (tuỳ chọn)

Ai cũng gửi được yêu cầu đặt lịch (đúng ý đồ), luật Firestore đã giới hạn độ dài và định dạng. Nếu sau này bị spam nhiều, bật **App Check** (reCAPTCHA v3) trong Firebase Console.
