#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""DỰNG TRANG WEB STUDIO (nhiều trang như haydaymedia.vn): ghép khối trong nguon/ thành từng trang.
  python xay.py        -> index.html + gioi-thieu/ album/ dich-vu/ bang-gia/ anh-cuoi/ lien-he/ (mỗi thư mục một index.html)
Sửa nội dung: sửa tệp trong nguon/ (hoặc phần TRANG bên dưới) rồi chạy lại. CSS chung: chung.css, JS chung: chung.js.
Mọi đường dẫn đều tuyệt đối (/anh/..., /chung.css) để trang con trong thư mục vẫn đúng."""
import colorsys
import glob
import datetime
import hashlib
import html as html_lib
import json
import os
import re
import sys
from urllib.parse import quote

GOC = os.path.dirname(os.path.abspath(__file__))
N = os.path.join(GOC, "nguon")
# tâm ảnh (vùng khuôn mặt) do tam_anh.py tìm: {"anh/chu-de/<mã>/01": [x%, y%]} -> object-position, ảnh cắt không mất mặt
try:
    with open(os.path.join(N, "tam-anh.json"), encoding="utf-8") as _f:
        TAM = {k: v for k, v in json.load(_f).items() if "#" not in k}
except FileNotFoundError:
    TAM = {}


def gan_tam(html):
    """<img src="/anh/....jpg"> có tâm ảnh -> thêm style="object-position: x% y%"."""
    def thay(m):
        the = m.group(0)
        if " style=" in the:
            return the
        t = TAM.get(m.group(1))
        return the[:-1] + ' style="object-position:%d%% %d%%">' % tuple(t[:2]) if t else the
    return re.sub(r'<img\b[^>]*?\ssrc="/(anh/[^"]+?)(?:-nho)?\.jpg"[^>]*>', thay, html)

MENU_TRAI = [("gioi-thieu", "Giới thiệu"), ("san-pham", "Sản phẩm"), ("dich-vu", "Dịch vụ")]
MENU_PHAI = [("video", "Video"), ("bang-gia", "Bảng giá"), ("anh-cuoi", "Ảnh cưới"), ("lien-he", "Liên hệ")]
SP = "san-pham"            # trang Sản phẩm (bộ ảnh + video), trước đây là /album/

# ---------- SEO ----------
# TÊN MIỀN của trang khi đưa lên mạng, KHÔNG có "/" cuối, ví dụ "https://loopproduction.vn".
# Để trống: vẫn có tiêu đề, mô tả, Open Graph, dữ liệu doanh nghiệp; điền vào rồi chạy lại xay.py để có thêm
# thẻ canonical, og:url, sitemap.xml (Google cần đường dẫn đầy đủ cho các phần này).
TEN_MIEN = "https://loopproduction.vn"
TEN_STUDIO = "Loop Production"
DIEN_THOAI = "+84989022432"
ANH_CHIA_SE = "/anh/chia-se.jpg"          # ảnh hiện khi gửi link qua Zalo / Facebook (1200x630, cắt từ bộ Tứ Thời & Hồng Phúc)
FACEBOOK = "https://www.facebook.com/loopproduction.vn"
TIKTOK = "https://www.tiktok.com/@loopproduction.vn"
YOUTUBE = "https://www.youtube.com/@LoopProduction"
ZALO = "https://zalo.me/0989022432"
ANH_DN = []                                # ảnh của studio cho dữ liệu doanh nghiệp (main điền: ảnh bìa các đám cưới)
# CHI NHÁNH: "map" viết đúng kiểu Google Maps ghi ("Đ." + "Việt Nam") thì bản đồ mới cắm ghim đỏ đúng số nhà
CHI_NHANH = [
    {"ma": "studio", "ten": "Loop Production – TP.HCM", "ngan": "510 Kinh Dương Vương, An Lạc, Bình Tân, TP.HCM",
     "map": "510 Đ. Kinh Dương Vương, An Lạc, Bình Tân, Thành phố Hồ Chí Minh, Việt Nam", "dt": "0989022432",
     "dc": {"streetAddress": "510 Kinh Dương Vương", "addressLocality": "Phường An Lạc, Quận Bình Tân",
            "addressRegion": "Thành phố Hồ Chí Minh", "addressCountry": "VN"}},
    {"ma": "long-an", "ten": "Loop Production – Chi nhánh Long An", "ngan": "35Đ/7, khu phố 4, Đức Hòa, Tây Ninh (Long An cũ)",
     "map": "35Đ/7, khu phố 4, Đức Hòa, Tây Ninh 82700, Việt Nam", "dt": "0989022432",
     "dc": {"streetAddress": "35Đ/7, Khu phố 4", "addressLocality": "Đức Hòa", "addressRegion": "Tây Ninh",
            "postalCode": "82700", "addressCountry": "VN"}},
]
DIA_CHI_MAP = CHI_NHANH[0]["map"]
Q_MAP = quote(DIA_CHI_MAP)

# ---------- ĐẶT LỊCH (trang /dat-lich/, dat-lich.js) ----------
# Firebase: dán cấu hình web app của dự án Firebase vào đây (xem HUONG-DAN-ADMIN.md). Để trống: lịch vẫn chạy,
# chưa hiện ngày đã đặt, khách gửi yêu cầu qua Zalo.
FIREBASE = {
    "apiKey": "AIzaSyCwEiwijRFdmGQIHlRtp7JWweXyV19rovE",
    "authDomain": "loop-production-3de1b.firebaseapp.com",
    "projectId": "loop-production-3de1b",
    "storageBucket": "loop-production-3de1b.firebasestorage.app",
    "messagingSenderId": "323004480077",
    "appId": "1:323004480077:web:16895d79e70e941228ba04",
}
# Trang quản trị sửa ẢNH bằng cách ghi thẳng vào repo GitHub này (mỗi lần lưu là một commit; GitHub Actions chạy xay.py
# rồi đưa web lên). Mã GitHub (token) admin dán một lần trong /admin/, lưu ở Firestore bi_mat/github.
GITHUB = {"owner": "ThanhTuan1708", "repo": "LoopProduction", "nhanh": "main", "thu_muc": "website"}
NGAY_THUONG = [1, 2, 3, 4]                 # thứ 2 – thứ 5 (0 = chủ nhật): ngày thường có ưu đãi giảm giá + quà tặng
UU_DAI_MAC_DINH = {"giam": "Giảm 10%", "qua": ""}   # khi chưa có Firebase/admin: ô lịch ngày thường ghi "-10%" + hộp quà
# Lịch mẫu: tự đánh dấu một số ngày "đã kín lịch" (chủ yếu thứ 7, chủ nhật) để lịch trông như thật khi chưa có dữ liệu.
# Ngày đã đặt thật (admin duyệt trong /admin/) luôn được cộng thêm. Có dữ liệu thật rồi thì đổi thành False.
GIA_LAP_LICH = True  # chữ ưu đãi khi chưa có admin (admin sửa trong trang /admin/)

# ---------- CHỦ ĐỀ ẢNH ----------
# Mỗi bộ ảnh trong anh/chu-de/<mã>/ (tạo bằng lam_chu_de.py) là một chủ đề: ảnh toàn trang + màu lấy từ ảnh.
# Mỗi lượt vào web chọn ngẫu nhiên một chủ đề, giữ nguyên khi chuyển trang; rời web quá số phút dưới đây thì lượt sau đổi chủ đề.
DOI_CHU_DE_SAU_PHUT = 30
GIU_BO_MAU = True          # True: bộ ảnh mẫu trong anh/ (màu xanh lá gốc) cũng là một chủ đề; False: chỉ dùng anh/chu-de/
SAC_GOC = 141              # sắc của màu xanh lá gốc #295338 (độ): các chủ đề khác chọn màu tránh xa màu này


def tuyet(duong):
    """Đường dẫn đầy đủ khi đã có tên miền (Google, Facebook, Zalo cần dạng này)."""
    return (TEN_MIEN.rstrip("/") + duong) if TEN_MIEN else duong


def chi_nhanh_ld(c):
    """Một chi nhánh (schema.org LocalBusiness) để Google Maps biết Loop có mặt ở đó."""
    return {"@type": "LocalBusiness", "@id": tuyet("/#" + c["ma"]), "name": c["ten"], "url": tuyet("/lien-he/"),
            "telephone": "+84" + c["dt"][1:], "image": tuyet(ANH_CHIA_SE),
            "address": {"@type": "PostalAddress", **c["dc"]},
            "hasMap": "https://www.google.com/maps/search/?api=1&query=" + quote(c["map"])}


def doanh_nghiep():
    """Dữ liệu có cấu trúc (schema.org) để Google hiện tên, địa chỉ, số điện thoại, bản đồ của studio."""
    return {
        "@context": "https://schema.org",
        "@type": "LocalBusiness",
        "additionalType": "https://schema.org/ProfessionalService",
        "@id": tuyet("/#studio"),
        "name": TEN_STUDIO,
        "alternateName": "Particular Loop",
        "description": "Phóng sự cưới: chụp ảnh và quay phim ngày cưới, Same Day Edit, Photobooth in ảnh lấy liền, Flycam tại TP.HCM.",
        "url": tuyet("/"),
        "logo": tuyet("/anh/logo-den.png"),
        "image": [tuyet(ANH_CHIA_SE)] + [tuyet(a) for a in ANH_DN],
        "telephone": DIEN_THOAI,
        "priceRange": "8.000.000đ – 35.000.000đ",
        "currenciesAccepted": "VND",
        "address": {"@type": "PostalAddress", **CHI_NHANH[0]["dc"]},
        "hasMap": "https://www.google.com/maps/search/?api=1&query=" + Q_MAP,
        "areaServed": [{"@type": "City", "name": "Thành phố Hồ Chí Minh"}, {"@type": "AdministrativeArea", "name": "Tây Ninh (Long An cũ)"}],
        "sameAs": [FACEBOOK, TIKTOK, YOUTUBE, ZALO],
        "department": [chi_nhanh_ld(c) for c in CHI_NHANH[1:]],
        "makesOffer": [{"@type": "Offer", "name": "Gói phóng sự cưới " + t, "price": str(g), "priceCurrency": "VND"}
                       for t, g in (("Basic", 10000000), ("Standard", 15000000), ("Premium", 20000000), ("Signature", 35000000))],
    }


def json_ld(d):
    return '<script type="application/ld+json">' + json.dumps(d, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + "</script>"


def ban(tep):
    """Mã phiên bản theo nội dung tệp: sửa CSS / JS là đường dẫn đổi, trình duyệt lấy bản mới ngay."""
    with open(os.path.join(GOC, tep), "rb") as f:
        return hashlib.sha1(f.read()).hexdigest()[:10]


def doc(ten):
    with open(os.path.join(N, ten + ".html"), encoding="utf-8") as f:
        return f.read()


# Ảnh lẻ trong anh/ (bìa, banner, logo, ảnh chia sẻ): admin thay ảnh nhưng giữ tên tệp, mà Cloudflare + trình duyệt giữ
# ảnh 1 ngày -> thêm ?v=<mã nội dung tệp> để khách thấy ảnh mới ngay. Ảnh bộ ảnh cưới (anh/chu-de/) không cần: ảnh mới luôn có tên mới.
ANH_LE_RE = re.compile(r'(/anh/[\w-]+\.(?:jpg|png))(?=["\'\s),])')
_PHIEN_BAN = {}


def phien_ban(p):
    if p not in _PHIEN_BAN:
        _PHIEN_BAN[p] = ban(p) if os.path.exists(os.path.join(GOC, p)) else ""
    return _PHIEN_BAN[p]


def phien_ban_anh(h):
    return ANH_LE_RE.sub(lambda m: m.group(1) + ("?v=" + phien_ban(m.group(1)[1:]) if phien_ban(m.group(1)[1:]) else ""), h)


# ---------- CHỦ ĐỀ ẢNH: màu ----------
def tuong_phan(a, b):
    """Tỉ lệ tương phản WCAG giữa hai màu #RRGGBB (chữ thường cần >= 4,5)."""
    def L(c):
        c = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
        c = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
        return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
    x, y = sorted((L(a), L(b)), reverse=True)
    return (x + 0.05) / (y + 0.05)


def hsl(h, s, l):
    r, g, b = colorsys.hls_to_rgb((h / 360) % 1, max(0, min(1, l)), max(0, min(1, s)))
    return "#%02X%02X%02X" % (round(r * 255), round(g * 255), round(b * 255))


def rgb(hex_):
    return ",".join(str(int(hex_[i:i + 2], 16)) for i in (1, 3, 5))


def toi_den(h, s, l, nen, muc):
    """Giảm độ sáng tới khi màu này trên nền `nen` đạt tương phản `muc`."""
    while l > 0.05 and tuong_phan(hsl(h, s, l), nen) < muc:
        l -= 0.01
    return hsl(h, s, l), l


def bang_mau(h, h2):
    """Bảng màu của một chủ đề từ sắc chủ đạo h (thay xanh lá #295338) và sắc nhấn h2 (thay cam #CE8F22).
    Tên biến trùng với :root trong chung.css."""
    xanh, l = toi_den(h, 0.36, 0.30, "#FFFFFF", 8)           # nút, menu, chữ nhấn trên nền trắng
    mint = hsl(h, 0.38, 0.96)
    la, _ = toi_den(h2, 0.62, 0.50, "#FFFFFF", 3)             # nút Zalo nổi (biểu tượng trắng), số thứ tự
    cam_chu, _ = toi_den(h2, 0.62, 0.42, mint, 4.5)           # chữ nhỏ màu nhấn trên nền sáng
    return {
        "xanh": xanh, "xanh-rgb": rgb(xanh), "xanh-dam": hsl(h, 0.36, l - 0.06), "toi-rgb": rgb(hsl(h, 0.35, l - 0.05)),
        "phu-rgb": rgb(hsl(h, 0.45, 0.06)), "banner-nen": hsl(h, 0.15, 0.14), "xem-nen": hsl(h, 0.15, 0.05),
        "mint": mint, "mint-vien": hsl(h, 0.20, 0.89), "o-anh": hsl(h, 0.20, 0.92), "chu-mo": hsl(h, 0.08, 0.46),
        "nhat": hsl(h, 0.30, 0.92), "nhat-2": hsl(h, 0.30, 0.85), "nhat-3": hsl(h, 0.25, 0.77),
        "la": la, "la-rgb": rgb(la), "cam-chu": cam_chu,
    }


def kc_sac(a, b):
    d = abs(a - b) % 360
    return min(d, 360 - d)


def chon_sac(cac):
    """Chọn sắc chủ đạo + sắc nhấn cho từng chủ đề, lấy trong những màu thật sự có nhiều trong bộ ảnh (>= 4%),
    ưu tiên màu khác xa các chủ đề đã có để mỗi chủ đề một màu. Đi theo ngày đăng: thêm chủ đề mới
    không làm đổi màu chủ đề cũ. Ép màu bằng tay: "chinh" / "nhan" (độ) trong chu-de.json."""
    da = [SAC_GOC]
    for cd in cac:
        sac = cd.get("sac") or [1] * 24
        tam = lambda i: i * 15 + 7.5                       # giữa ô màu i
        ung = [i for i in range(24) if sac[i] >= 4] or [max(range(24), key=lambda i: sac[i])]
        h = cd["chinh"] if "chinh" in cd else tam(max(ung, key=lambda i: (min(min(kc_sac(tam(i), d) for d in da), 90), sac[i])))
        xa = [i for i in range(24) if kc_sac(tam(i), h) >= 60]
        h2 = cd["nhan"] if "nhan" in cd else tam(max(xa, key=lambda i: sac[i]))
        da.append(h)
        cd["_sac"] = (round(h), round(h2))


def ngay_dang(cd):
    m = re.match(r"(\d+)/(\d+)/(\d+)", cd.get("ngay", ""))
    return (int(m.group(3)), int(m.group(2)), int(m.group(1)), cd["id"]) if m else (9999, 0, 0, cd["id"])


def doc_chu_de(co_anh):
    """Đọc anh/chu-de/*/chu-de.json -> danh sách chủ đề cho chu-de.js. Mỗi vị trí ảnh trên web (mã ảnh mẫu trong
    co_anh.json) được gán một ảnh CÙNG HƯỚNG (ngang / dọc) của chủ đề, ảnh điểm cao nhất vào vị trí quan trọng nhất (bìa)."""
    cac = []
    for tep in sorted(glob.glob(os.path.join(GOC, "anh", "chu-de", "*", "chu-de.json"))):
        with open(tep, encoding="utf-8") as f:
            cac.append(json.load(f))
    cac.sort(key=ngay_dang)
    chon_sac(cac)
    ds = []
    if GIU_BO_MAU or not cac:
        ds.append({"id": "mau", "ten": "Bộ ảnh mẫu", "goc": "/anh/", "o": {m: m for m in co_anh},
                   "v": {m: phien_ban("anh/%s.jpg" % m) for m in co_anh if phien_ban("anh/%s.jpg" % m)},
                   "tam": {m: TAM["anh/" + m][:2] for m in co_anh if "anh/" + m in TAM}})
    for cd in cac:
        ngang = [a[0] for a in cd["anh"] if a[1] >= a[2]] or [a[0] for a in cd["anh"]]
        doc_ = [a[0] for a in cd["anh"] if a[1] < a[2]] or ngang
        o, i, j = {}, 0, 0
        for ma, (w, h) in co_anh.items():
            if w >= h:
                o[ma] = ngang[i % len(ngang)]; i += 1
            else:
                o[ma] = doc_[j % len(doc_)]; j += 1
        h, h2 = cd["_sac"]
        ds.append({"id": cd["id"], "ten": cd["ten"], "goc": "/anh/chu-de/%s/" % cd["id"], "o": o,
                   "tat": cd["anh"], "alt": "Ảnh cưới phóng sự · %s – Loop Production" % cd["ten"], "mau": bang_mau(h, h2),
                   "tam": {t: TAM[k][:2] for t in sorted(set(o.values())) if (k := "anh/chu-de/%s/%s" % (cd["id"], t)) in TAM}})
        print("chủ đề %-22s %2d ảnh, màu chủ đạo %s (%d°), màu nhấn %s (%d°)" % (cd["id"], len(cd["anh"]), ds[-1]["mau"]["xanh"], h, ds[-1]["mau"]["la"], h2))
    if GIU_BO_MAU or not cac:
        print("chủ đề %-22s %2d ảnh, màu gốc của chung.css" % ("mau", len(co_anh)))
    return ds, cac


def ghi_chu_de_js(ds):
    """chu-de.js = dữ liệu chủ đề + mã chạy trong nguon/chu-de.js."""
    with open(os.path.join(N, "chu-de.js"), encoding="utf-8") as f:
        ma = f.read()
    du_lieu = json.dumps({"phut": DOI_CHU_DE_SAU_PHUT, "ds": ds}, ensure_ascii=False, separators=(",", ":"))
    with open(os.path.join(GOC, "chu-de.js"), "w", encoding="utf-8", newline="\n") as f:
        f.write("/* Tệp do xay.py dựng: KHÔNG sửa tay (sửa nguon/chu-de.js, anh/chu-de/). */\nwindow.LOOP_CHU_DE=" + du_lieu.replace("</", "<\\/") + ";\n" + ma)


VI_TRI = set()             # mã ảnh mẫu = các vị trí ảnh đổi theo chủ đề (điền trong main từ co_anh.json)


def gan_vi_tri(h):
    """Đánh dấu ảnh đổi theo chủ đề: <img src="/anh/377A0805-nho.jpg"> -> data-o="377A0805-nho" (chu-de.js gắn ảnh).
    Bỏ src trong HTML để trình duyệt không tải ảnh mẫu rồi mới thay (chữ mô tả alt vẫn nằm trong HTML cho Google;
    Google chạy JS nên vẫn thấy ảnh). chu-de.js không tải được thì chung.js gắn ảnh mẫu."""
    def img(m):
        the = m.group(0)
        s = re.search(r' src="/anh/([\w-]+?)(-nho)?\.jpg"', the)
        if not s or s.group(1) not in VI_TRI:
            return the
        the = the.replace("<img", '<img data-o="%s%s"' % (s.group(1), s.group(2) or ""), 1)
        the = re.sub(r' data-dt="/anh/([\w-]+)\.jpg"', r' data-dt-o="\1"', the)
        return the.replace(s.group(0), "", 1)   # bỏ src mẫu: chu-de.js gắn ảnh của chủ đề (thử thật: Edge vẫn tải trước cả ảnh lazy)
    h = re.sub(r"<img\b[^>]*>", img, h)
    return re.sub(r'<a href="/anh/([\w-]+)\.jpg"', lambda m: m.group(0) + (' data-o="%s"' % m.group(1) if m.group(1) in VI_TRI else ""), h)


def sua_duong(h):
    """Khối lấy từ trang một-trang cũ: đường dẫn tương đối / neo # -> đường dẫn trang mới."""
    h = re.sub(r'(src|href|data-dt)="anh/', r'\1="/anh/', h)
    for neo, trang in (("#gioi-thieu", "/gioi-thieu/"), ("#album", "/san-pham/"), ("#gallery", "/san-pham/"),
                       ("#dich-vu", "/dich-vu/"), ("#bang-gia", "/bang-gia/"), ("#anh-cuoi", "/anh-cuoi/"),
                       ("#lien-he", "/lien-he/")):
        h = h.replace('href="%s"' % neo, 'href="%s"' % trang)
    return h


def dau_trang(dang):
    def menu(ds):
        return "".join('<a href="/%s/"%s>%s</a>' % (s, ' class="dang" aria-current="page"' if s == dang else "", t) for s, t in ds)
    dat = '<a class="dat-lich%s" href="/dat-lich/"%s>Đặt lịch</a>' % ((" dang", ' aria-current="page"') if dang == "dat-lich" else ("", ""))
    dt = '<a href="/"%s>Trang chủ</a>' % (' class="dang"' if dang == "" else "") + menu(MENU_TRAI + MENU_PHAI) + dat
    return f"""<header class="top" id="top">
  <a class="logo" href="/" aria-label="Loop Production – trang chủ"><b>Loop Production</b><i>Wedding Journalism</i></a>
  <nav class="menu" aria-label="Menu chính">{menu(MENU_TRAI + MENU_PHAI)}{dat}</nav>
  <button class="moMenu" id="moMenu" type="button" aria-label="Mở menu" aria-controls="menuDt" aria-expanded="false"><i></i><i></i><i></i></button>
</header>
<nav class="menuDt" id="menuDt" aria-label="Menu">
  <button class="dong" id="dongMenu" type="button" aria-label="Đóng menu">×</button>
  {dt}
</nav>
"""


def dt_dep(so):
    return "%s %s %s" % (so[:4], so[4:7], so[7:])


def chan_trang():
    dc = "".join(f'<b>{c["ten"].replace("Loop Production – ", "")}</b>: <a href="https://www.google.com/maps/search/?api=1&amp;query={quote(c["map"])}" '
                 f'target="_blank" rel="noopener">{c["ngan"]}</a><br>\n    ' for c in CHI_NHANH)
    return f"""<footer>
  <div class="lg"><a href="/"><img src="/anh/logo-den.png" alt="Particular Loop – Loop Production"></a></div>
  <div>{dc}<b>Điện thoại / Zalo</b>: <a href="tel:{CHI_NHANH[0]["dt"]}">{dt_dep(CHI_NHANH[0]["dt"])}</a><br>
    <b>Facebook</b>: <a href="{FACEBOOK}" target="_blank" rel="noopener">fb.com/loopproduction.vn</a><br>
    <b>TikTok</b>: <a href="{TIKTOK}" target="_blank" rel="noopener">@loopproduction.vn</a></div>
  <div class="cot"><a href="/gioi-thieu/">Giới thiệu</a><a href="/san-pham/">Sản phẩm</a><a href="/dich-vu/">Dịch vụ</a><a href="/dat-lich/">Đặt lịch</a></div>
  <div class="cot"><a href="/bang-gia/">Bảng giá</a><a href="/anh-cuoi/">Ảnh cưới</a><a href="/lien-he/">Liên hệ</a><a href="/video/">Video</a><a href="/bai-viet/">Bài viết</a></div>
  <div class="ban-quyen">© Loop Production · Chuyên phóng sự cưới</div>
</footer>
"""


def banner(tieu, phu, anh, slug, vet=()):
    """vet: các cấp giữa "Trang chủ" và trang này, [(tên, đường dẫn), …]."""
    giua = "".join(f'<a href="{d}">{t}</a> &nbsp;/&nbsp; ' for t, d in vet)
    return f"""<section class="banner">
  <img src="/anh/{anh}.jpg" alt="{tieu} – ảnh cưới Loop Production" fetchpriority="high" decoding="async">
  <div class="nd hien-dan"><h1>{tieu}</h1>{f'<p>{phu}</p>' if phu else ''}
    <div class="vet"><a href="/">Trang chủ</a> &nbsp;/&nbsp; {giua}{tieu}</div></div>
</section>
"""


def nut(chu, href, cls=""):
    return f'<div class="giua hien-dan"><a class="nut{(" " + cls) if cls else ""}" href="{href}">{chu}</a></div>'


def them_truoc_dong(khoi, html):
    i = khoi.rindex("</section>")
    return khoi[:i] + "  " + html + "\n" + khoi[i:]


def dai_cta(tieu, chu, nut_chu, href):
    return f"""<section class="dai-cta">
  <h2 class="hien-dan">{tieu}</h2>
  <p class="hien-dan">{chu}</p>
  <div class="hien-dan"><a class="nut trang" href="{href}">{nut_chu}</a></div>
</section>
"""


TEN_TRANG = {"": "Trang chủ", **dict(MENU_TRAI + MENU_PHAI), "dat-lich": "Đặt lịch", "bai-viet": "Bài viết"}


# ---------- TRANG RIÊNG CHO TỪNG ĐÁM CƯỚI (/san-pham/<mã>/): mỗi trang một cơ hội lên Google ----------
# Dữ liệu: anh/chu-de/<mã>/chu-de.json. "loi" = câu chuyện (lấy từ bài Facebook). Studio có thể viết thêm vào chu-de.json:
#   "bai": "đoạn 1\n\nđoạn 2"   (kể thêm về ngày cưới, lễ gia tiên, tiệc… càng thật càng tốt cho Google)
#   "dia_diem": "Nhà hàng …, Tiền Giang"
def anh_bia(cd):
    """Ảnh đại diện của đám cưới: ảnh ngang điểm cao nhất -> [mã, rộng, cao]."""
    return next((a for a in cd["anh"] if a[1] >= a[2]), cd["anh"][0])


def rut_gon(chu, n):
    chu = " ".join(chu.split())
    return chu if len(chu) <= n else chu[:n].rsplit(" ", 1)[0].rstrip(",.;:—–- ") + "…"


def e(chu):
    return html_lib.escape(chu, quote=True)


def the_dam_cuoi(cac, tieu, phu, bo=None, id_=""):
    """Khối thẻ dẫn sang trang từng đám cưới (mới nhất trước)."""
    the = ""
    for cd in reversed(cac):
        if cd["id"] == bo:
            continue
        b = anh_bia(cd)
        the += f"""
    <a class="dc hien-dan" href="/san-pham/{cd['id']}/"><div class="o-anh"><img src="/anh/chu-de/{cd['id']}/{b[0]}-nho.jpg" alt="Phóng sự cưới {e(cd['ten'])}" loading="lazy" decoding="async" width="{b[1]}" height="{b[2]}"></div>
      <h3>{e(cd['ten'])}</h3><p>{e(rut_gon(cd.get('loi', ''), 110))}</p><span>Xem album {len(cd['anh'])} ảnh</span></a>"""
    if not the:
        return ""
    return f"""<section class="dam-cuoi"{f' id="{id_}"' if id_ else ""}>
  <h2 class="tieu hien-dan">{tieu}</h2>
  <p class="phu-de hien-dan">{phu}</p>
  <div class="luoi-dc">{the}
  </div>
</section>
"""


def ngay_iso(cd):
    m = re.match(r"(\d+)/(\d+)/(\d+)", cd.get("ngay", ""))
    return "%s-%02d-%02d" % (m.group(3), int(m.group(2)), int(m.group(1))) if m else None


def trang_dam_cuoi(cd, cac):
    """-> (tiêu đề, mô tả, thân trang, thêm cho the_seo + sitemap)."""
    ma, ten, anh = cd["id"], cd["ten"], cd["anh"]
    duong = "/san-pham/%s/" % ma
    b = anh_bia(cd)
    loi = cd.get("loi", "").strip()
    doan = "".join("<p>%s</p>" % e(" ".join(x.split())) for x in [loi] + cd.get("bai", "").split("\n\n") if x.strip())
    if cd.get("dia_diem"):
        doan += '<p class="dia-diem"><b>Địa điểm</b>: %s</p>' % e(cd["dia_diem"])
    if cd.get("nguon"):
        doan += f'<p class="nguon"><a href="{e(cd["nguon"])}" target="_blank" rel="noopener">Xem bài đăng trên Facebook Loop Production</a></p>'
    luoi = "".join(f'<a href="/anh/chu-de/{ma}/{a}.jpg" data-w="{w}" data-h="{h}" style="--r:{w / h:.3f}"><img src="/anh/chu-de/{ma}/{a}-nho.jpg" alt="Phóng sự cưới {e(ten)} – ảnh {i} – Loop Production" loading="lazy" decoding="async" width="{w}" height="{h}"></a>'
                   for i, (a, w, h) in enumerate(anh, 1))
    than = (banner(e(ten), "Album phóng sự cưới · %d ảnh" % len(anh), "chu-de/%s/%s" % (ma, b[0]), ma, vet=[("Sản phẩm", "/san-pham/")])
            + f"""<section class="cau-chuyen">
  <div class="nd hien-dan">
    <h2 class="tieu">Câu chuyện của hai bạn</h2>
    {doan}
  </div>
</section>
<section class="tat-ca" id="tat-ca">
  <h2 class="tieu hien-dan">Khoảnh khắc ngày cưới</h2>
  <p class="phu-de hien-dan">Chạm vào ảnh để xem cỡ lớn.</p>
  <div class="luoi-tat" data-co-dinh>{luoi}</div>
</section>
""" + the_dam_cuoi(cac, "Những đám cưới khác", "Mỗi bộ ảnh là một câu chuyện Loop đã được đồng hành.", bo=ma))
    studio = {"@type": "Organization", "@id": tuyet("/#studio"), "name": TEN_STUDIO, "url": tuyet("/")}
    bo_anh = {"@context": "https://schema.org", "@type": "ImageGallery", "name": "Phóng sự cưới " + ten,
              "description": loi or "Album phóng sự cưới " + ten, "url": tuyet(duong), "inLanguage": "vi",
              "author": studio, "publisher": studio,
              "image": [{"@type": "ImageObject", "contentUrl": tuyet("/anh/chu-de/%s/%s.jpg" % (ma, a)), "width": w, "height": h,
                         "creator": studio, "creditText": TEN_STUDIO, "copyrightNotice": "© " + TEN_STUDIO} for a, w, h in anh]}
    if ngay_iso(cd):
        bo_anh["datePublished"] = ngay_iso(cd)
    tieu_de = "%s – Album phóng sự cưới · %s" % (e(ten), TEN_STUDIO)
    mo_ta = e(rut_gon(loi, 110) + " " if loi else "") + "Album %d ảnh phóng sự cưới %s do Loop Production chụp." % (len(anh), e(ten))
    seo = {"dang": "san-pham", "anh": ("/anh/chu-de/%s/%s.jpg" % (ma, b[0]), b[1], b[2], "Phóng sự cưới " + e(ten)),
           "vet": [("Sản phẩm", "/san-pham/"), (ten, duong)], "them": [bo_anh],
           "anh_sm": ["/anh/chu-de/%s/%s.jpg" % (ma, a[0]) for a in anh]}
    return tieu_de, mo_ta, than, seo


# ---------- BÀI VIẾT (/bai-viet/<mã>/): kịch bản ngày cưới viết từ từng bộ ảnh (nguon/bai-viet.json) ----------
BAI = []          # [(bài, chủ đề)] main điền, mới nhất trước


def the_bai(bv, cd):
    b = anh_bia(cd)
    return f"""
    <a class="bv hien-dan" href="/bai-viet/{bv['id']}/"><div class="o-anh"><img src="/anh/chu-de/{cd['id']}/{b[0]}-nho.jpg" alt="{e(bv['tieu'])}" loading="lazy" decoding="async" width="{b[1]}" height="{b[2]}"></div>
      <span class="bv-ngay">{e(cd.get('ngay', ''))}</span><h3>{e(bv['tieu'])}</h3><p>{e(rut_gon(bv['mo'], 130))}</p><span class="bv-doc">Đọc bài viết</span></a>"""


def khoi_bai(tieu="Bài viết", phu="Kịch bản những ngày cưới Loop đã đồng hành, kể lại qua từng bộ ảnh.", so=3, bo=None, hat=""):
    """Khối thẻ bài viết cuối trang; hat: mỗi trang hiện một nhóm bài khác nhau (cố định theo trang)."""
    ds = [x for x in BAI if x[0]["id"] != bo]
    if not ds:
        return ""
    lech = int(hashlib.md5(hat.encode()).hexdigest(), 16) % len(ds) if hat else 0
    chon = (ds[lech:] + ds[:lech])[:so]
    return f"""<section class="bai-viet-cuoi">
  <h2 class="tieu hien-dan">{tieu}</h2>
  <p class="phu-de hien-dan">{phu}</p>
  <div class="luoi-bv">{"".join(the_bai(bv, cd) for bv, cd in chon)}
  </div>
  <div class="giua hien-dan"><a class="nut" href="/bai-viet/">Xem tất cả bài viết</a></div>
</section>
"""


def trang_bai(bv, cd):
    ma, anh, duong = cd["id"], cd["anh"], "/bai-viet/%s/" % bv["id"]
    b = anh_bia(cd)
    muc = bv["muc"]
    # mỗi đoạn một ảnh, rải đều trong bộ (bỏ ảnh bìa)
    con = [a for a in anh if a[0] != b[0]]
    hinh = [con[(i + 1) * len(con) // (len(muc) + 1)] for i in range(len(muc))] if con else []
    than_bai = ""
    for i, (h2, doan) in enumerate(muc):
        than_bai += f"\n    <h2>{e(h2)}</h2>\n    <p>{e(doan)}</p>"
        if i < len(hinh):
            a, w, h = hinh[i]
            than_bai += (f'\n    <figure class="{"doc" if h > w else "ngang"}"><a href="/anh/chu-de/{ma}/{a}.jpg" data-w="{w}" data-h="{h}">'
                         f'<img src="/anh/chu-de/{ma}/{a}-nho.jpg" alt="{e(h2)} – {e(cd["ten"])} – Loop Production" loading="lazy" decoding="async" width="{w}" height="{h}"></a></figure>')
        if i == 1 and bv.get("youtube"):
            than_bai += (f'\n    <div class="vd bai-vd"><iframe src="https://www.youtube-nocookie.com/embed/{e(bv["youtube"])}?rel=0" title="Phim cưới {e(cd["ten"])}" loading="lazy" '
                         'allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen></iframe></div>')
    than = (banner(e(bv["tieu"]), "", "chu-de/%s/%s" % (ma, b[0]), "bai-viet", vet=[("Bài viết", "/bai-viet/")])
            + f"""<article class="bai">
  <div class="bai-nd">
    <p class="bai-thong-tin">Loop Production · {e(cd.get('ngay', ''))} · Bộ ảnh <a href="/san-pham/{ma}/">{e(cd['ten'])}</a></p>
    <p class="bai-mo">{e(bv['mo'])}</p>{than_bai}
    <div class="bai-cuoi">
      <a class="nut" href="/san-pham/{ma}/">Xem trọn bộ {len(anh)} ảnh</a><a class="nut" href="/dat-lich/">Đặt lịch ngày cưới</a>
    </div>
  </div>
</article>
""" + khoi_bai("Bài viết khác", "Những ngày cưới khác Loop đã kể lại qua ống kính.", bo=bv["id"], hat=bv["id"]))
    studio = {"@type": "Organization", "@id": tuyet("/#studio"), "name": TEN_STUDIO, "url": tuyet("/")}
    ld = {"@context": "https://schema.org", "@type": "BlogPosting", "headline": bv["tieu"], "description": rut_gon(bv["mo"], 160),
          "image": [tuyet("/anh/chu-de/%s/%s.jpg" % (ma, b[0]))], "author": studio, "publisher": studio, "inLanguage": "vi",
          "mainEntityOfPage": tuyet(duong)}
    if ngay_iso(cd):
        ld["datePublished"] = ngay_iso(cd)
    seo = {"dang": "bai-viet", "anh": ("/anh/chu-de/%s/%s.jpg" % (ma, b[0]), b[1], b[2], e(bv["tieu"])),
           "vet": [("Bài viết", "/bai-viet/"), (bv["tieu"], duong)], "them": [ld],
           "anh_sm": ["/anh/chu-de/%s/%s.jpg" % (ma, x[0]) for x in [b] + hinh]}
    return e(bv["tieu"]) + " · " + TEN_STUDIO, e(rut_gon(bv["mo"], 155)), than, seo


def ban_do():
    """Bản đồ Google (không cần khoá API) + nút chỉ đường cho từng chi nhánh. Dùng ở trang chủ và trang Liên hệ."""
    o = "".join(f"""
    <div class="cn hien-dan">
      <h3>{c["ten"].replace("Loop Production – ", "")}</h3>
      <p>{c["ngan"]} · <a href="tel:{c["dt"]}">{dt_dep(c["dt"])}</a></p>
      <div class="khung"><iframe src="https://maps.google.com/maps?q={quote(c["map"])}&amp;z=16&amp;hl=vi&amp;output=embed"
          title="Bản đồ Google: {c["ten"]}" loading="lazy" referrerpolicy="no-referrer-when-downgrade" allowfullscreen></iframe></div>
      <div class="mo"><a class="nut" href="https://www.google.com/maps/dir/?api=1&amp;destination={quote(c["map"])}" target="_blank" rel="noopener">Chỉ đường</a></div>
    </div>""" for c in CHI_NHANH)
    return f"""<section class="ban-do" aria-label="Bản đồ đường đến Loop Production">
  <h2 class="tieu hien-dan">Đường đến Loop</h2>
  <p class="phu-de hien-dan">Loop có {len(CHI_NHANH)} nơi đón hai bạn: TP.HCM và Long An (nay thuộc Tây Ninh).</p>
  <div class="cac-cn">{o}
  </div>
</section>
"""


# ---------- VIDEO & CONTENT (trang Sản phẩm) ----------
# Video riêng hiện ở mục Video: link TikTok / Facebook / YouTube. Admin thêm / xoá trong /admin/ (Firebase);
# danh sách dưới đây là video cố định trong HTML (để trống cũng được: mục Content vẫn hiện kênh TikTok + Facebook).
VIDEO = [
    {"url": "https://www.youtube.com/watch?v=04QtEK4Xck8", "ten": "Phóng sự cưới | Nhi & Diệu 13/01/2026"},
    {"url": "https://www.youtube.com/watch?v=ZkTS-AveBdo", "ten": "Phóng sự cưới | Ngân + Kiên"},
    {"url": "https://www.youtube.com/watch?v=Vs5ZnVyeY9U", "ten": "Phóng sự cưới | Vinh + My"},
    {"url": "https://www.youtube.com/watch?v=CRobv6efRo8", "ten": "Phim cưới Tân Hôn | My + Vinh 30.11.2025"},
    {"url": "https://www.youtube.com/watch?v=KK9z0gOaVHg", "ten": "Phim cưới Vu Quy | My + Vinh 29.11.2025"},
    {"url": "https://www.youtube.com/watch?v=pPtYeQW4J_E", "ten": "Phim cưới truyền thống | Ngọc + Minh"},
    {"url": "https://www.youtube.com/watch?v=seCDLAJHcmA", "ten": "Lễ Hôn Phối | Giang & Thơ"},
    {"url": "https://www.youtube.com/watch?v=Wkt7sp--Sfw", "ten": "Phim cưới sáng quay trưa phát nhà hàng"},
    {"url": "https://www.youtube.com/watch?v=r1SZbmIZUYE", "ten": "Phóng sự cưới | Minh Thái & Mỹ Viên"},
    {"url": "https://www.youtube.com/watch?v=ElwgoY0JVjE", "ten": "Same Day Edit cô dâu quận 4"},
    {"url": "https://www.youtube.com/watch?v=TWigPWFnHRw", "ten": "Phóng sự cưới | Phát + Tâm 21.01.2024"},
    {"url": "https://www.youtube.com/watch?v=_UIg-zz26IE", "ten": "Phóng sự cưới | Duy + Thảo 14.10.2023"},
    {"url": "https://www.youtube.com/watch?v=fceRCOuEupc", "ten": "Phóng sự cưới | Khanh + Vy"},
    {"url": "https://www.youtube.com/watch?v=NawLe4fvyJM", "ten": "Phóng sự cưới sáng quay chiều phát"},
    {"url": "https://www.youtube.com/watch?v=NlqwojOTXrQ", "ten": "Phóng sự ngày cưới | Thảo + Thiên"},
    {"url": "https://www.youtube.com/watch?v=raCz4NtZ8wM", "ten": "Đính hôn | Thảo + Thiên"},
    {"url": "https://www.youtube.com/watch?v=3Q0-ggvaYRY", "ten": "Phóng sự đính hôn | Trung + Thảo"},
    {"url": "https://www.youtube.com/watch?v=jWcRTOG7YyY", "ten": "Phim cưới truyền thống | Duy Vũ + Minh Chân"},
    {"url": "https://www.youtube.com/watch?v=BKEwXdq4J3U", "ten": "Phim phóng sự cưới Bật Tình Yêu Lên"},
    {"url": "https://www.youtube.com/watch?v=lrfykkcs768", "ten": "Same Day Edit 18.02.2023"},
    {"url": "https://www.youtube.com/watch?v=_kF39OppPMA", "ten": "Pre wedding | Hạnh + Nghĩa"},
    {"url": "https://www.youtube.com/watch?v=ucYUADSpLcs", "ten": "Pre wedding film | Thảo & Trung"},
    {"url": "https://www.youtube.com/watch?v=8fDp2f8ueeI", "ten": "Pre wedding Sài Gòn | Vy + Tuấn"},
    {"url": "https://www.tiktok.com/@loopproduction.vn/video/7369435539956600071", "ten": "Cô dâu quận 4 mãi đỉnh", "bia": "/anh/video/tiktok-7369435539956600071.jpg"},
    {"url": "https://www.tiktok.com/@loopproduction.vn/video/7382774795408035077", "ten": "Phóng sự cưới sáng quay chiều phát", "bia": "/anh/video/tiktok-7382774795408035077.jpg"},
    {"url": "https://www.tiktok.com/@loopproduction.vn/video/7579259642178718984", "ten": "Vạn vật như muốn ta bên nhau", "bia": "/anh/video/tiktok-7579259642178718984.jpg"},
    {"url": "https://www.tiktok.com/@loopproduction.vn/video/7489664575822941495", "ten": "Thánh lễ hôn phối Công giáo", "bia": "/anh/video/tiktok-7489664575822941495.jpg"},
    {"url": "https://www.tiktok.com/@loopproduction.vn/video/7384293058570996997", "ten": "Quay lễ nhà thờ rồi chạy lên nhà hàng", "bia": "/anh/video/tiktok-7384293058570996997.jpg"},
    {"url": "https://www.tiktok.com/@loopproduction.vn/video/7386650603084090630", "ten": "Phóng sự đính hôn", "bia": "/anh/video/tiktok-7386650603084090630.jpg"},
    {"url": "https://www.tiktok.com/@loopproduction.vn/video/7385152529220357381", "ten": "Pre wedding Phú Quý", "bia": "/anh/video/tiktok-7385152529220357381.jpg"},
    {"url": "https://www.tiktok.com/@loopproduction.vn/video/7386681160249773317", "ten": "Pre wedding film Vy & Tú", "bia": "/anh/video/tiktok-7386681160249773317.jpg"},
    {"url": "https://www.tiktok.com/@loopproduction.vn/video/7384287166144220421", "ten": "Tình yêu vượt thời gian", "bia": "/anh/video/tiktok-7384287166144220421.jpg"},
    {"url": "https://www.tiktok.com/@loopproduction.vn/video/7311985888735546642", "ten": "Khi nào bạn thấy an tâm bên người ấy?", "bia": "/anh/video/tiktok-7311985888735546642.jpg"},
    {"url": "https://www.tiktok.com/@loopproduction.vn/video/7579058083549154567", "ten": "Same Day Edit: sáng quay, chiều chiếu", "bia": "/anh/video/tiktok-7579058083549154567.jpg"},
    {"url": "https://www.facebook.com/loopproduction.vn/videos/1193526739568491", "ten": "Phim cưới sáng quay – chiều phát"},
    {"url": "https://www.facebook.com/loopproduction.vn/videos/1789087668474628", "ten": "Phim phóng sự cưới 2026"},
    {"url": "https://www.facebook.com/loopproduction.vn/videos/857304773493262", "ten": "Same Day Edit: sáng quay, chiều phát"},
    {"url": "https://www.facebook.com/loopproduction.vn/videos/1396744778031100", "ten": "Phim cưới sáng quay chiều phát"},
    {"url": "https://www.facebook.com/loopproduction.vn/videos/1521399865200937", "ten": "Tình yêu không có rào cản"},
    {"url": "https://www.facebook.com/loopproduction.vn/videos/1195200898687056", "ten": "Lễ hôn phối"},
    {"url": "https://www.facebook.com/loopproduction.vn/videos/27200274169587014", "ten": "Phóng sự ngày cưới"},
    {"url": "https://www.facebook.com/loopproduction.vn/videos/448448364392568", "ten": "Phim phóng sự cưới Dung & Duy"},
    {"url": "https://www.facebook.com/loopproduction.vn/videos/7521691901196841", "ten": "Thánh lễ hôn phối"},
    {"url": "https://www.facebook.com/loopproduction.vn/videos/398757739280395", "ten": "Same Day Edit Thuỳ Vy + Nhật Đan"},
    {"url": "https://www.facebook.com/loopproduction.vn/videos/625310409586099", "ten": "Phim phóng sự cưới Thịnh & Thanh"},
    {"url": "https://www.facebook.com/loopproduction.vn/videos/221469213953141", "ten": "Phóng sự cưới Thành Tâm & Thuý An"},
    {"url": "https://www.facebook.com/loopproduction.vn/videos/623907766283736", "ten": "Phóng sự cưới miền Tây"},
    {"url": "https://www.facebook.com/loopproduction.vn/videos/1182839662360441", "ten": "Phóng sự cưới cô dâu Long Xuyên"},
    {"url": "https://www.facebook.com/loopproduction.vn/videos/719494642951000", "ten": "Phóng sự cưới người Hoa"},
    {"url": "https://www.facebook.com/loopproduction.vn/videos/1157831404769991", "ten": "Phóng sự cưới | Vi + Định"},
]


def video_content(chi_video=False, h1=False):
    du = json.dumps(VIDEO, ensure_ascii=False).replace("</", "<\\/")
    the = "h1" if h1 else "h2"
    vd = f"""<section class="video" id="video">
  <{the} class="tieu hien-dan">Video</{the}>
  <p class="phu-de hien-dan">Phim cưới, Same Day Edit, pre-wedding và những thước phim ngắn Loop ghi lại trong ngày vui của các cặp đôi.</p>
  <div class="vd-tab" role="tablist" aria-label="Nguồn video">
    <button type="button" role="tab" data-nhom="youtube" aria-selected="true">Phim cưới · YouTube</button><button type="button" role="tab" data-nhom="tiktok" aria-selected="false">TikTok</button><button type="button" role="tab" data-nhom="facebook" aria-selected="false">Facebook</button>
  </div>
  <div class="ds-video" id="dsVideo" data-video='{e(du)}'></div>
  <div class="giua"><button class="nut" type="button" id="themVideo">Xem thêm video</button></div>
  <p class="vd-kenh">Xem toàn bộ trên <a href="{YOUTUBE}" target="_blank" rel="noopener">YouTube</a> · <a href="{TIKTOK}" target="_blank" rel="noopener">TikTok</a> · <a href="{FACEBOOK}" target="_blank" rel="noopener">Facebook</a></p>
</section>
"""
    if chi_video:
        return vd
    return vd + f"""<section class="content" id="content">
  <h2 class="tieu hien-dan">Content đám cưới</h2>
  <p class="phu-de hien-dan">Hậu trường, khoảnh khắc và câu chuyện ngày cưới Loop chia sẻ mỗi tuần trên TikTok và Facebook.</p>
  <div class="hai-kenh">
    <div class="kenh hien-dan">
      <h3>TikTok <a href="{TIKTOK}" target="_blank" rel="noopener">@loopproduction.vn</a></h3>
      <div class="nhung" data-nhung="tiktok" data-url="{TIKTOK}"><a href="{TIKTOK}" target="_blank" rel="noopener">Mở kênh TikTok của Loop</a></div>
      <a class="nut" href="{TIKTOK}" target="_blank" rel="noopener">Theo dõi trên TikTok</a>
    </div>
    <div class="kenh hien-dan">
      <h3>Facebook <a href="{FACEBOOK}" target="_blank" rel="noopener">Loop Production</a></h3>
      <div class="nhung" data-nhung="facebook" data-url="{FACEBOOK}"><a href="{FACEBOOK}" target="_blank" rel="noopener">Mở trang Facebook của Loop</a></div>
      <a class="nut" href="{FACEBOOK}" target="_blank" rel="noopener">Theo dõi trên Facebook</a>
    </div>
  </div>
</section>
"""


def thong_tin_lien_he():
    cn = "".join(f"""
  <div class="o hien-dan"><h3>{c["ten"].replace("Loop Production – ", "")}</h3><p>{c["ngan"]}</p>
    <p><a href="https://www.google.com/maps/dir/?api=1&amp;destination={quote(c["map"])}" target="_blank" rel="noopener">Chỉ đường</a></p></div>""" for c in CHI_NHANH)
    return f"""<section class="thong-tin">
  <div class="o hien-dan"><h3>Zalo / Điện thoại</h3><p><a href="{ZALO}" target="_blank" rel="noopener">{dt_dep(CHI_NHANH[0]["dt"])}</a></p>
    <p><a href="/dat-lich/">Đặt lịch online</a></p></div>{cn}
  <div class="o hien-dan"><h3>Mạng xã hội</h3><p><a href="{FACEBOOK}" target="_blank" rel="noopener">Facebook</a> · <a href="{TIKTOK}" target="_blank" rel="noopener">TikTok</a></p>
    <p><a href="/san-pham/#content">Xem content đám cưới</a></p></div>
</section>
"""


# ---------- ĐẶT LỊCH ----------
def trang_dat_lich():
    thu = ["chủ nhật", "thứ 2", "thứ 3", "thứ 4", "thứ 5", "thứ 6", "thứ 7"]
    nt = "%s – %s" % (thu[min(NGAY_THUONG)], thu[max(NGAY_THUONG)]) if NGAY_THUONG else ""
    return f"""<section class="lich-dat" id="lich-dat">
  <h2 class="tieu hien-dan">Lịch của Loop</h2>
  <p class="phu-de hien-dan">Chọn ngày cưới của hai bạn trên lịch. Ngày đã kín lịch hiện màu xám; ngày thường ({nt}) có <b>ưu đãi giảm giá và quà tặng</b> ghi ngay trên lịch.</p>
  <div class="lich-khung">
    <div class="lich" id="lich">
      <div class="lich-dau">
        <button type="button" class="lich-lui" id="lichLui" aria-label="Tháng trước">‹</button>
        <h3 id="lichThang" aria-live="polite">Lịch</h3>
        <button type="button" class="lich-toi" id="lichToi" aria-label="Tháng sau">›</button>
      </div>
      <div class="lich-thu" aria-hidden="true"><span>T2</span><span>T3</span><span>T4</span><span>T5</span><span>T6</span><span>T7</span><span>CN</span></div>
      <div class="lich-ngay" id="lichNgay"></div>
      <ul class="chu-giai">
        <li><i class="cg-trong"></i>Còn trống</li><li><i class="cg-uu"></i>Ngày thường: ưu đãi</li><li><i class="cg-kin"></i>Đã kín lịch</li><li><i class="cg-chon"></i>Ngày bạn chọn</li>
      </ul>
      <p class="lich-ghi" id="lichGhi"></p>
    </div>
    <div class="lich-form">
      <h3 id="dlNgay">Chọn một ngày trên lịch</h3>
      <div class="dl-uu" id="dlUu" hidden></div>
      <form class="form" id="formDat" novalidate>
        <input name="ten" placeholder="Họ và tên" autocomplete="name" maxlength="60" required>
        <input name="dt" placeholder="Số điện thoại / Zalo" autocomplete="tel" inputmode="tel" maxlength="20" required>
        <select name="goi" aria-label="Gói quan tâm"><option value="">Gói quan tâm</option><option>Basic</option><option>Standard</option><option>Premium</option><option>Signature</option><option>Chưa biết, cần tư vấn</option></select>
        <select name="chi_nhanh" aria-label="Chi nhánh">{"".join(f'<option>{c["ten"].replace("Loop Production – ", "")}</option>' for c in CHI_NHANH)}</select>
        <textarea class="rong" name="ghi" placeholder="Địa điểm, Lễ / Tiệc, giờ, mong muốn…" maxlength="500"></textarea>
        <div class="giua"><button class="nut" type="submit" id="nutDat" disabled>Gửi yêu cầu đặt lịch</button></div>
      </form>
      <div class="bao" id="baoDat" role="status"></div>
      <p class="dl-phu">Loop gọi lại xác nhận trong ngày. Cần gấp? Gọi <a href="tel:{CHI_NHANH[0]["dt"]}">{dt_dep(CHI_NHANH[0]["dt"])}</a> hoặc <a href="{ZALO}" target="_blank" rel="noopener">nhắn Zalo</a>.</p>
    </div>
  </div>
</section>
<section class="buoc">
  <h2 class="tieu hien-dan">Đặt lịch thế nào?</h2>
  <div class="ba">
    <div class="hien-dan"><div class="so">01</div><h3>Chọn ngày</h3><p>Chọn ngày cưới còn trống trên lịch. Ngày thường ({nt}) có ưu đãi riêng, ghi ngay trên lịch.</p></div>
    <div class="hien-dan"><div class="so">02</div><h3>Gửi yêu cầu</h3><p>Để lại tên, số điện thoại và gói quan tâm. Yêu cầu tới thẳng Loop.</p></div>
    <div class="hien-dan"><div class="so">03</div><h3>Loop xác nhận</h3><p>Loop gọi lại tư vấn, chốt gói và lịch trình. Xác nhận xong, ngày đó hiện "đã kín lịch" trên web.</p></div>
  </div>
</section>
"""


def dat_lich_js():
    """Cấu hình cho dat-lich.js (Firebase để trống: chưa có ngày đã đặt, yêu cầu gửi qua Zalo)."""
    cfg = {"firebase": FIREBASE, "ngay_thuong": NGAY_THUONG, "uu_dai": UU_DAI_MAC_DINH, "zalo": ZALO, "gia_lap": GIA_LAP_LICH}
    return ('<script>window.LOOP_DAT_LICH=%s;</script>\n<script src="/dat-lich.js?v=%s" defer></script>'
            % (json.dumps(cfg, ensure_ascii=False).replace("</", "<\\/"), ban("dat-lich.js")))


def video_fb_js():
    """Video admin thêm trong /admin/ (Firestore cong_khai/video): đọc qua REST, không nạp SDK Firebase."""
    if not (FIREBASE.get("projectId") and FIREBASE.get("apiKey")):
        return ""
    url = "https://firestore.googleapis.com/v1/projects/%s/databases/(default)/documents/cong_khai/video?key=%s" % (FIREBASE["projectId"], quote(FIREBASE["apiKey"]))
    return """<script>fetch(%s).then(function(r){return r.ok?r.json():null}).then(function(j){
  var ds=j&&j.fields&&j.fields.ds&&j.fields.ds.arrayValue.values||[];
  window.LOOP_VIDEO_THEM=ds.map(function(v){var f=v.mapValue&&v.mapValue.fields||{};return{url:(f.url||{}).stringValue||'',ten:(f.ten||{}).stringValue||''}});
  if(window.LOOP_VE_VIDEO)window.LOOP_VE_VIDEO();}).catch(function(){});</script>""" % json.dumps(url)


def anh_le(co_anh, dung, cac_trang):
    """Danh sách ảnh lẻ trong anh/ cho mục "Ảnh của trang" của /admin/: tệp, có ảnh nhỏ (-nho) không, có phải vị trí
    đổi theo chủ đề (co_anh.json) không, cỡ, và trang nào dùng."""
    def ten_trang(ds):
        ds = sorted(set(ds), key=cac_trang.index)
        if len(ds) >= len(cac_trang) - 1:
            return ["Mọi trang"]
        ra, bo, bai = [], 0, 0
        for s in ds:
            if s.startswith(SP + "/"): bo += 1
            elif s.startswith("bai-viet/"): bai += 1
            else: ra.append(TEN_TRANG.get(s, s))
        return ra + (["%d trang bộ ảnh" % bo] if bo else []) + (["%d bài viết" % bai] if bai else [])
    ds = []
    for p in sorted(glob.glob(os.path.join(GOC, "anh", "*.jpg")) + glob.glob(os.path.join(GOC, "anh", "*.png"))):
        ten, duoi = os.path.splitext(os.path.basename(p))
        if ten.endswith("-nho"):
            continue
        ds.append({"ma": ten, "tep": "anh/" + ten + duoi, "nho": os.path.exists(os.path.join(GOC, "anh", ten + "-nho.jpg")),
                   "chu_de": ten in co_anh, "co": co_anh.get(ten), "dung": ten_trang(dung.get(ten, []))})
    ds.sort(key=lambda a: (not a["chu_de"], a["tep"].endswith(".png"), list(co_anh).index(a["ma"]) if a["chu_de"] else 0, a["ma"]))
    return ds


def trang_admin(anh_le_ds=()):
    """/admin/: trang quản trị (không vào sitemap, Google không đưa vào kết quả)."""
    cfg = json.dumps(FIREBASE, ensure_ascii=False).replace("</", "<\\/")
    gh = json.dumps(dict(GITHUB, v=ban("admin-anh.js")), ensure_ascii=False).replace("</", "<\\/")
    le = json.dumps(list(anh_le_ds), ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>Quản trị · Loop Production</title>
<link rel="icon" href="/anh/logo-bieu-tuong.png" type="image/png">
<link rel="stylesheet" href="/phong.css?v={ban("phong.css")}">
<link rel="stylesheet" href="/chung.css?v={ban("chung.css")}">
<link rel="stylesheet" href="/admin.css?v={ban("admin.css")}">
</head>
<body class="admin">
<main class="ad">
  <header class="ad-dau"><a class="ad-logo" href="/">LOOP PRODUCTION</a><span>Quản trị</span>
    <span class="ad-email" id="adEmail"></span><button class="ad-nut phu" id="adThoat" type="button" hidden>Đăng xuất</button></header>

  <section class="ad-hop" id="chuaCauHinh" hidden>
    <h1>Chưa kết nối Firebase</h1>
    <p>Trang quản trị cần một dự án Firebase. Làm theo tệp <b>HUONG-DAN-ADMIN.md</b> trong repo, dán cấu hình vào <code>FIREBASE</code> trong <code>website/xay.py</code> rồi dựng lại web.</p>
  </section>

  <section class="ad-hop" id="dangNhap" hidden>
    <h1>Đăng nhập quản trị</h1>
    <form id="formDN">
      <input type="email" name="email" placeholder="Email" autocomplete="username" required>
      <input type="password" name="mk" placeholder="Mật khẩu" autocomplete="current-password" required>
      <button class="ad-nut" type="submit">Đăng nhập</button><button class="ad-lien" id="quenMk" type="button">Quên mật khẩu</button>
    </form>
    <p id="baoDN" role="status"></p>
  </section>

  <section class="ad-hop" id="khongQuyen" hidden>
    <h1>Tài khoản chưa có quyền quản trị</h1>
    <p>Trong Firebase Console → Firestore, tạo tài liệu <code>quan_tri/<span id="adUid"></span></code> (để trống cũng được) rồi tải lại trang.</p>
  </section>

  <section id="bang" hidden>
    <nav class="ad-tab"><button type="button" data-tab="yc" class="dang">Yêu cầu đặt lịch<b id="demYc"></b></button><button type="button" data-tab="lich">Lịch &amp; ưu đãi</button><button type="button" data-tab="video">Video</button><button type="button" data-tab="bo">Bộ ảnh cưới</button><button type="button" data-tab="le">Ảnh của trang</button></nav>

    <div id="ghKhung" hidden>
      <div class="ad-khoi gh-ket-noi" id="ghKetNoi" hidden>
        <h3>Kết nối GitHub (làm một lần)</h3>
        <p>Ảnh của web nằm trong repo GitHub <b id="ghRepo"></b>. Trang quản trị cần một <b>mã GitHub</b> (fine-grained token) để ghi ảnh vào repo. Người sở hữu repo tạo mã như sau:</p>
        <ol>
          <li>Mở <a href="https://github.com/settings/personal-access-tokens/new" target="_blank" rel="noopener">github.com/settings/personal-access-tokens/new</a> (đăng nhập GitHub chủ repo).</li>
          <li><b>Token name</b>: <code>Loop admin</code> · <b>Expiration</b>: chọn 1 năm (hết hạn thì tạo mã mới, dán lại ở đây).</li>
          <li><b>Repository access</b>: <i>Only select repositories</i> → chọn <b id="ghRepo2"></b>.</li>
          <li><b>Permissions → Repository permissions</b>: <b>Contents</b> = <i>Read and write</i>; <b>Actions</b> = <i>Read-only</i> (để xem web đã cập nhật xong chưa).</li>
          <li>Bấm <b>Generate token</b>, chép mã (bắt đầu bằng <code>github_pat_</code>) rồi dán vào ô dưới.</li>
        </ol>
        <form id="ghForm"><input name="ma" type="password" autocomplete="off" placeholder="github_pat_…" required><button class="ad-nut" type="submit">Lưu mã GitHub</button></form>
        <p class="ad-ghi">Mã được lưu trong Firestore, chỉ tài khoản quản trị đọc được, để mọi máy của admin dùng chung. Mã chỉ có quyền với repo này.</p>
      </div>
      <p class="gh-tt" id="ghTrangThai" role="status"></p>
    </div>

    <div id="tab-bo" hidden><p class="trong">Đang tải…</p></div>
    <div id="tab-le" hidden><p class="trong">Đang tải…</p></div>
    <dialog class="ad-hop-thoai" id="adHopThoai"></dialog>

    <div id="tab-yc">
      <div class="ad-loc"><label>Hiện: <select id="locYc"><option value="cho">Chờ duyệt</option><option value="duyet">Đã duyệt</option><option value="tu_choi">Từ chối</option><option value="">Tất cả</option></select></label></div>
      <div id="dsYc"></div>
    </div>

    <div id="tab-lich" hidden>
      <div class="ad-hai">
        <div class="ad-khoi">
          <div class="ad-lich-dau"><button class="ad-nut phu" id="adLui" type="button" aria-label="Tháng trước">‹</button><h3 id="adThang"></h3><button class="ad-nut phu" id="adToi" type="button" aria-label="Tháng sau">›</button></div>
          <div class="ad-thu"><span>T2</span><span>T3</span><span>T4</span><span>T5</span><span>T6</span><span>T7</span><span>CN</span></div>
          <div class="ad-ngay" id="adNgay"></div>
          <p class="ad-ghi">Bấm một ngày để đánh dấu kín lịch hoặc đặt ưu đãi riêng. Nền vàng nhạt: ngày thường có ưu đãi.</p>
        </div>
        <div>
          <div class="ad-khoi">
            <h3 id="adNgayChon">Chọn một ngày trên lịch</h3>
            <div id="adNgayForm" hidden>
              <label><input type="checkbox" id="adKin"> Đã kín lịch (khách không chọn được)</label>
              <input id="adGiamR" maxlength="60" placeholder="Giảm giá riêng ngày này (VD: Giảm 15% hoặc Giảm 3.000.000đ)">
              <input id="adQuaR" maxlength="60" placeholder="Quà tặng riêng (VD: Tặng Flycam)">
              <button class="ad-nut" id="adLuuNgay" type="button">Lưu ngày này</button>
              <p class="ad-ghi" id="adNgayYc"></p>
            </div>
          </div>
          <div class="ad-khoi">
            <h3>Ưu đãi ngày thường</h3>
            <div id="adThu"></div>
            <input id="adGiam" maxlength="60" placeholder="Giảm giá (VD: Giảm 10% hoặc Giảm 2.000.000đ)">
            <input id="adQua" maxlength="60" placeholder="Quà tặng (VD: Tặng album 30x30)">
            <button class="ad-nut" id="adLuuUu" type="button">Lưu ưu đãi</button>
            <p class="ad-ghi">Chữ này hiện ngay trên ô ngày của lịch đặt lịch. Ô lịch chỉ hiện con số (VD "Giảm 10%" → -10%, "Giảm 2.000.000đ" → -2tr) và hình hộp quà; chữ đầy đủ hiện khi khách chọn ngày.</p>
          </div>
        </div>
      </div>
    </div>

    <div id="tab-video" hidden>
      <div class="ad-khoi">
        <h3>Thêm video vào trang Sản phẩm</h3>
        <form id="formVd">
          <input type="url" name="url" placeholder="Link video TikTok / Facebook / YouTube" required>
          <input name="ten" maxlength="100" placeholder="Tên hiện dưới video (VD: Phim cưới Huy &amp; Bảo Trâm)">
          <button class="ad-nut" type="submit">Thêm video</button>
        </form>
      </div>
      <div class="ad-khoi"><h3>Video đang hiện</h3><ol id="dsVd"></ol></div>
    </div>
  </section>
  <p class="ad-bao" id="adBao" role="status"></p>
</main>
<script>window.LOOP_FB={cfg};window.LOOP_GH={gh};window.LOOP_ANH_LE={le};</script>
<script type="module" src="/admin.js?v={ban("admin.js")}"></script>
</body>
</html>
"""


DAT_KHOI = [""]            # khối "Đặt lịch ngày cưới" (nguon/dat.html): main điền, trang() gắn vào cuối mọi trang


def the_seo(slug, tieu_de, mo_ta, anh=None, vet=None, them=()):
    """Thẻ cho Google + chia sẻ Facebook / Zalo + dữ liệu có cấu trúc.
    anh: (đường dẫn, rộng, cao, chữ mô tả) ảnh khi chia sẻ link; vet: [(tên, đường dẫn), …] breadcrumb sau "Trang chủ";
    them: dữ liệu schema.org riêng của trang."""
    duong = "/" + (slug + "/" if slug else "")
    if slug == "404":
        return '<meta name="robots" content="noindex">'
    a, w, h, alt = anh or (ANH_CHIA_SE, 1200, 630, "Ảnh cưới phóng sự của Loop Production")
    t = [f'<meta name="robots" content="index, follow, max-image-preview:large">',
         f'<meta property="og:type" content="{"article" if anh else "website"}">',
         f'<meta property="og:site_name" content="{TEN_STUDIO}">',
         f'<meta property="og:locale" content="vi_VN">',
         f'<meta property="og:title" content="{tieu_de}">',
         f'<meta property="og:description" content="{mo_ta}">',
         f'<meta property="og:image" content="{tuyet(a)}">',
         f'<meta property="og:image:width" content="{w}"><meta property="og:image:height" content="{h}">',
         f'<meta property="og:image:alt" content="{alt}">',
         f'<meta name="twitter:card" content="summary_large_image">']
    if TEN_MIEN:
        t[:0] = [f'<link rel="canonical" href="{tuyet(duong)}">']
        t.append(f'<meta property="og:url" content="{tuyet(duong)}">')
    if slug in ("", "lien-he"):
        t.append(json_ld(doanh_nghiep()))
    t += [json_ld(x) for x in them]
    if slug and TEN_MIEN:
        cap = [("Trang chủ", "/")] + (vet or [(TEN_TRANG.get(slug, slug), duong)])
        t.append(json_ld({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i, "name": ten, "item": tuyet(d)} for i, (ten, d) in enumerate(cap, 1)]}))
    return "\n".join(t)


# các trang không có khối "bài viết" ở cuối
KHONG_BAI = ("404", "bai-viet", "lien-he", "bang-gia", "dich-vu")


def trang(slug, tieu_de, mo_ta, than, dang=None, cuoi="", **seo):
    """dang: mục menu được tô (mặc định = slug); cuoi: mã thêm trước </body>; seo: anh / vet / them cho the_seo.
    Mọi trang (trừ Đặt lịch, 404) kết thúc bằng dải "Đặt lịch ngày cưới" có nút Đặt lịch."""
    if slug not in KHONG_BAI and not slug.startswith("bai-viet/"):
        than += khoi_bai(hat=slug or "trang-chu")          # bài viết cuối trang (trừ các trang trong KHONG_BAI)
    if slug not in ("dat-lich", "404") and 'class="dat"' not in than:
        than += DAT_KHOI[0]
    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<script src="/chu-de.js?v={ban("chu-de.js")}"></script>
<title>{tieu_de}</title>
<meta name="description" content="{mo_ta}">
{the_seo(slug, tieu_de, mo_ta, **seo)}
<meta name="theme-color" content="#FFFFFF">
<meta name="format-detection" content="telephone=no">
<link rel="icon" href="/anh/logo-bieu-tuong.png" type="image/png">
<link rel="apple-touch-icon" href="/anh/logo-bieu-tuong.png">
<link rel="preload" href="/phong/cormorant-400-normal-vietnamese.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/phong.css?v={ban("phong.css")}">
<link rel="stylesheet" href="/chung.css?v={ban("chung.css")}">
</head>
<body>

{dau_trang(slug if dang is None else dang)}
<main id="noi-dung">
{gan_vi_tri(than)}</main>
{chan_trang()}
{doc("noi")}
<script src="/chung.js?v={ban("chung.js")}"></script>
{cuoi}
</body>
</html>
"""


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")   # cửa sổ lệnh Windows: in được tiếng Việt
    except AttributeError:
        pass
    k ={t: sua_duong(doc(t)) for t in ("bia", "gioi-thieu", "chuyen", "noi-bat", "gallery", "dich-vu", "bang-gia",
                                         "anh-cuoi", "dat", "lien-he")}
    co_anh = json.load(open(os.path.join(GOC, "anh", "co_anh.json")))
    DAT_KHOI[0] = k["dat"]
    VI_TRI.update(co_anh)
    ds_chu_de, dam_cuoi = doc_chu_de(co_anh)
    theo_ma = {cd["id"]: cd for cd in dam_cuoi}
    with open(os.path.join(GOC, "nguon", "bai-viet.json"), encoding="utf-8") as f:
        BAI[:] = [(bv, theo_ma[bv["id"]]) for bv in json.load(f) if bv["id"] in theo_ma]
    BAI.sort(key=lambda x: ngay_iso(x[1]) or "", reverse=True)
    ghi_chu_de_js(ds_chu_de)
    ANH_DN[:] = ["/anh/chu-de/%s/%s.jpg" % (cd["id"], anh_bia(cd)[0]) for cd in dam_cuoi]
    # chữ mô tả ảnh (alt) lấy từ các khối nguon/: Google Hình ảnh đọc chữ này, ảnh nào chưa có thì dùng câu chung
    mo_ta_anh = {}
    for khoi in k.values():
        for ma, alt in re.findall(r'src="/anh/([\w-]+?)(?:-nho)?\.jpg"[^>]*?alt="([^"]+)"', khoi):
            mo_ta_anh.setdefault(ma, alt)
    ten = " · Loop Production"
    TRANG = {}

    # ---------- Trang chủ: như HayDay, mỗi khối là phần mở đầu và dẫn sang trang riêng ----------
    TRANG[""] = ("Loop Production · Phóng sự cưới TP.HCM – Chụp ảnh & quay phim cưới",
                 "Loop Production – phóng sự cưới: chụp ảnh và quay phim ngày cưới, Same Day Edit, Photobooth. 510 Kinh Dương Vương, Bình Tân. Zalo 0989 022 432.",
                 k["bia"] + them_truoc_dong(k["gioi-thieu"].replace(   # trang chủ: tiêu đề này là H1 (hiện ra, có từ khoá)
                     '<h2 class="chu-ky">Loop Production</h2>',
                     '<h1 class="chu-ky">Loop Production<small>Phóng sự cưới · Chụp ảnh &amp; quay phim cưới TP.HCM</small></h1>', 1), "")
                 .replace("</p>\n  </div>", "</p>\n    " + nut("Về Loop Production", "/gioi-thieu/").replace('class="giua hien-dan"', 'class="giua"') + "\n  </div>", 1)
                 + k["chuyen"]
                 + them_truoc_dong(k["noi-bat"], nut("Xem tất cả sản phẩm", "/san-pham/"))
                 + video_content(chi_video=True).replace('<p class="vd-kenh">', '<div class="giua"><a class="nut" href="/video/">Trang video của Loop</a></div>\n  <p class="vd-kenh">', 1)
                 + k["dich-vu"].replace('href="/bang-gia/">Xem bảng giá', 'href="/dich-vu/">Xem chi tiết dịch vụ')
                 + dai_cta("Bảng giá phóng sự cưới", "Bốn gói từ 8.000.000đ, giá trọn gói cho Lễ &amp; Tiệc. Xem chi tiết từng gói và các dịch vụ thêm.", "Xem bảng giá", "/bang-gia/")
                 + them_truoc_dong(k["anh-cuoi"].split('<form class="mo-album')[0] + "</section>\n", nut("Mở album ảnh cưới", "/anh-cuoi/"))
                 + k["dat"] + k["lien-he"] + ban_do(),
                 {"anh_sm": [ANH_CHIA_SE] + ANH_DN})

    # ---------- Giới thiệu ----------
    TRANG["gioi-thieu"] = ("Giới thiệu – Ekip phóng sự cưới TP.HCM" + ten, "Câu chuyện và cách làm việc của Loop Production – chuyên phóng sự cưới.",
        banner("Giới thiệu", "Loop Production – chuyên phóng sự cưới", "377A0785", "gioi-thieu")
        + k["gioi-thieu"] + k["chuyen"]
        + """<section class="buoc">
  <h2 class="tieu hien-dan">Cách Loop làm việc</h2>
  <div class="ba">
    <div class="hien-dan"><div class="so">01</div><h3>Gặp gỡ &amp; lên ý tưởng</h3><p>Loop lắng nghe câu chuyện của hai bạn, lịch trình Lễ – Tiệc và những khoảnh khắc gia đình mong được giữ lại.</p></div>
    <div class="hien-dan"><div class="so">02</div><h3>Ngày cưới</h3><p>Ekip theo sát từ lúc trang điểm, rước dâu đến tiệc cưới: ghi lại tự nhiên, không làm gián đoạn buổi lễ.</p></div>
    <div class="hien-dan"><div class="so">03</div><h3>Hậu kỳ &amp; trao ảnh</h3><p>Ảnh và phim được hậu kỳ tỉ mỉ, gửi qua trang ảnh cưới riêng: hai bạn và khách mời xem, tải, chọn album ngay trên điện thoại.</p></div>
  </div>
</section>
""" + k["dat"])

    # ---------- Sản phẩm: bộ ảnh cưới + video + content Facebook / TikTok (trước đây /album/) ----------
    TRANG[SP] = ("Sản phẩm: album ảnh cưới & video phóng sự" + ten,
        "Sản phẩm của Loop Production: %d bộ ảnh phóng sự cưới, video và content đám cưới trên TikTok, Facebook. Lễ gia tiên, rước dâu, tiệc cưới tại TP.HCM và Long An." % len(dam_cuoi),
        banner("Sản phẩm", "Bộ ảnh, video và content từ những đám cưới Loop đã đồng hành", "377A0805", SP)
        + """<nav class="muc-sp" aria-label="Mục trong trang"><a href="#bo-anh">Bộ ảnh cưới</a><a href="#video">Video</a><a href="#content">Content TikTok &amp; Facebook</a></nav>
""" + the_dam_cuoi(dam_cuoi, "Bộ ảnh cưới", "%d đám cưới Loop đã chụp: chọn một bộ để xem câu chuyện và trọn bộ ảnh phóng sự." % len(dam_cuoi), id_="bo-anh")
        + video_content(),
        {"anh_sm": list(ANH_DN), "cuoi": video_fb_js()})

    # ---------- Video: YouTube / TikTok / Facebook + content ----------
    TRANG["video"] = ("Video phóng sự cưới, phim cưới, Same Day Edit" + ten,
        "Video của Loop Production: phim phóng sự cưới, Same Day Edit, video TikTok và Facebook từ những đám cưới Loop đã quay tại TP.HCM và Long An.",
        banner("Video", "Phim cưới, Same Day Edit và content từ những đám cưới Loop đã quay", "377A0086", "video")
        + video_content().replace('<h2 class="tieu hien-dan">Video</h2>', '<h2 class="tieu hien-dan">Phim cưới &amp; video ngắn</h2>', 1), {"cuoi": video_fb_js()})

    # ---------- Mỗi đám cưới một trang: /san-pham/<mã>/ ----------
    for cd in dam_cuoi:
        TRANG[SP + "/" + cd["id"]] = trang_dam_cuoi(cd, dam_cuoi)

    # ---------- Đặt lịch: lịch trống / đã đặt, ưu đãi ngày thường, gửi yêu cầu ----------
    TRANG["bai-viet"] = ("Bài viết: kịch bản ngày cưới, kinh nghiệm phóng sự cưới" + ten,
        "Bài viết của Loop Production: kịch bản từng ngày cưới Loop đã chụp, từ lễ gia tiên, rước dâu đến tiệc cưới, kèm ảnh phóng sự thật.",
        banner("Bài viết", "Kịch bản những ngày cưới Loop đã đồng hành", "377A0751", "bai-viet")
        + f"""<section class="bai-viet-cuoi tat-bv">
  <div class="luoi-bv">{"".join(the_bai(bv, cd) for bv, cd in BAI)}
  </div>
</section>
""", {"anh_sm": ["/anh/chu-de/%s/%s.jpg" % (cd["id"], anh_bia(cd)[0]) for _, cd in BAI]})
    for bv, cd in BAI:
        TRANG["bai-viet/" + bv["id"]] = trang_bai(bv, cd)

    TRANG["dat-lich"] = ("Đặt lịch chụp ảnh, quay phim cưới – xem lịch trống & ưu đãi" + ten,
        "Đặt lịch phóng sự cưới Loop Production: xem ngày còn trống, ngày đã kín lịch và ưu đãi ngày thường (thứ 2 – thứ 5) giảm giá, tặng quà. TP.HCM và Long An.",
        banner("Đặt lịch", "Chọn ngày cưới để xem lịch trống và ưu đãi của Loop", "bia-hon", "dat-lich") + trang_dat_lich(),
        {"cuoi": dat_lich_js()})

    # ---------- Dịch vụ ----------
    hang = [
        ("377A0751", "Phóng sự cưới", "Từ 8.000.000đ", "Chụp ảnh và quay phim trọn ngày Lễ và Tiệc theo góc nhìn phóng sự: tự nhiên, không sắp đặt, giữ đúng cảm xúc của gia đình.",
         ["Nhiếp ảnh truyền thống và phóng sự", "Phim phóng sự 3 – 12 phút, bản dài 30 – 60 phút (gói Signature)", "Bộ hình hậu kỳ 300 – 800 tấm tuỳ gói"]),
        ("377A0805", "Same Day Edit", "4.000.000đ (tặng kèm gói Standard, Signature)", "Sáng quay, trưa phát: thước phim về buổi lễ được dựng ngay trong ngày và chiếu tại nhà hàng.", []),
        ("377A0086", "Photobooth – in ảnh lấy liền", "6.000.000đ (tặng kèm gói Premium, Signature)", "Khách mời chụp và nhận ảnh in ngay tại tiệc, kèm mã QR tải ảnh về điện thoại.", []),
        ("377A1324", "Flycam", "2.500.000đ", "Những góc máy trên cao cho không gian tiệc cưới (chỉ bay tại khu vực được phép).", []),
        ("377A0602", "Album photobook &amp; in ảnh", "Album 3.000.000đ · in lẻ 5.000đ / tấm", "Album photobook 30x30 cm, 30 trang; in hình riêng lẻ 13x18 cm.", []),
    ]
    dv = "".join(f"""<section class="hang-dv">
  <div class="anh hien-dan"><img src="/anh/{a}-nho.jpg" alt="{t}" loading="lazy"></div>
  <div class="chu hien-dan"><h2>{t}</h2><div class="gia-tu">{g}</div><p>{c}</p>{('<ul>' + ''.join('<li>' + x + '</li>' for x in ds) + '</ul>') if ds else ''}</div>
</section>
""" for a, t, g, c, ds in hang)
    TRANG["dich-vu"] = ("Dịch vụ quay chụp cưới: phóng sự, Same Day Edit, Photobooth" + ten,
        "Dịch vụ cưới của Loop Production: chụp ảnh và quay phim phóng sự cưới, Same Day Edit, Photobooth in ảnh lấy liền, Flycam, album photobook tại TP.HCM.",
        banner("Dịch vụ", "Kể câu chuyện tình yêu bằng những thước phim và bức ảnh chân thật", "377A0086", "dich-vu")
        + dv + dai_cta("Chọn gói phù hợp", "Xem bảng giá bốn gói phóng sự cưới và các dịch vụ thêm.", "Xem bảng giá", "/bang-gia/"))

    # ---------- Bảng giá ----------
    TRANG["bang-gia"] = ("Bảng giá chụp ảnh, quay phim cưới" + ten,
        "Bảng giá phóng sự cưới Loop Production từ 8.000.000đ: gói Basic, Standard, Premium, Signature cho Lễ & Tiệc, kèm Same Day Edit, Photobooth, Flycam, album.",
        banner("Bảng giá", "Giá trọn gói cho Lễ &amp; Tiệc cùng ngày hoặc chỉ Lễ / chỉ Tiệc", "bia-hon", "bang-gia")
        + k["bang-gia"])

    # ---------- Ảnh cưới (dịch vụ trang khách) ----------
    TRANG["anh-cuoi"] = ("Ảnh cưới của bạn" + ten, "Xem, tìm bằng khuôn mặt, tải và chọn album ảnh cưới trên trang riêng của Loop Production.",
        banner("Ảnh cưới của bạn", "Mở album ảnh cưới Loop đã gửi cho bạn", "377A1324", "anh-cuoi")
        + k["anh-cuoi"]
        + """<section class="buoc">
  <h2 class="tieu hien-dan">Nhận ảnh thế nào?</h2>
  <div class="ba">
    <div class="hien-dan"><div class="so">01</div><h3>Cô dâu chú rể</h3><p>Loop gửi link riêng và mã PIN 6 số qua Zalo. Mở link, nhập PIN là xem toàn bộ ảnh, chọn album, yêu cầu sửa.</p></div>
    <div class="hien-dan"><div class="so">02</div><h3>Khách mời</h3><p>Quét mã QR ở tiệc (hoặc link cô dâu chú rể chia sẻ), rồi quét khuôn mặt để thấy ngay những tấm có mình.</p></div>
    <div class="hien-dan"><div class="so">03</div><h3>Tải &amp; giữ kỷ niệm</h3><p>Tải từng tấm về điện thoại, thả tim tấm mình thích. Studio sửa xong ảnh nào, trang báo ngay.</p></div>
  </div>
</section>
""")

    # ---------- Liên hệ ----------
    TRANG["lien-he"] = ("Liên hệ đặt lịch chụp cưới – TP.HCM & Long An" + ten,
        "Liên hệ Loop Production: Zalo 0989 022 432. Studio 510 Kinh Dương Vương, Bình Tân, TP.HCM và chi nhánh Đức Hòa, Long An (Tây Ninh). Facebook, TikTok, bản đồ chỉ đường.",
        banner("Liên hệ", "Loop Production luôn sẵn sàng lắng nghe hai bạn", "377A0008", "lien-he")
        + thong_tin_lien_he()
        + ban_do().replace('<section class="ban-do"', '<section class="ban-do" id="ban-do"', 1) + k["lien-he"])

    def ghi(ten_tep, noi_dung):
        p = os.path.join(GOC, ten_tep)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p + ".tam", "w", encoding="utf-8", newline="\n") as f:
            f.write(noi_dung)
        os.replace(p + ".tam", p)

    # ngày sửa của từng trang cho sitemap (lastmod): trang không đổi giữ ngày cũ trong sitemap.xml, trang đổi lấy ngày hôm nay
    ngay_cu = {}
    if os.path.exists(os.path.join(GOC, "sitemap.xml")):
        with open(os.path.join(GOC, "sitemap.xml"), encoding="utf-8") as f:
            ngay_cu = dict(re.findall(r"<loc>([^<]+)</loc><lastmod>([^<]+)</lastmod>", f.read()))
    hom_nay = datetime.date.today().isoformat()
    ngay_sua, anh_sm = {}, {}
    dung_anh = {}            # ảnh lẻ -> các trang dùng nó (cho mục "Ảnh của trang" trong /admin/)
    for slug, (tieu, mo_ta, than, *them) in TRANG.items():
        seo = dict(them[0]) if them else {}
        anh_sm[slug] = seo.pop("anh_sm", [])
        tep = os.path.join(slug, "index.html") if slug else "index.html"
        moi = phien_ban_anh(gan_tam(trang(slug, tieu, mo_ta, than, **seo)))
        for ma_anh in set(re.findall(r'data-(?:dt-)?o="([\w-]+?)(?:-nho)?"', moi)) | set(re.findall(r'/anh/([\w-]+?)(?:-nho)?\.(?:jpg|png)', moi)):
            dung_anh.setdefault(ma_anh, []).append(slug)
        cu = None
        if os.path.exists(os.path.join(GOC, tep)):
            with open(os.path.join(GOC, tep), encoding="utf-8") as f:
                cu = f.read()
        loc = tuyet("/" + (slug + "/" if slug else ""))
        ngay_sua[slug] = ngay_cu.get(loc, hom_nay) if cu == moi else hom_nay
        ghi(tep, moi)
        print("đã dựng", "/" + (slug + "/" if slug else ""))

    # xoá trang của đám cưới đã bỏ (thư mục anh/chu-de/<mã>/ đã xoá) + trang /album/<mã>/ cũ
    for thu_muc in (SP, "album", "bai-viet"):
        for d in glob.glob(os.path.join(GOC, thu_muc, "*", "index.html")):
            ma = os.path.basename(os.path.dirname(d))
            if thu_muc + "/" + ma not in TRANG or thu_muc == "album":
                os.remove(d)
                try:
                    os.rmdir(os.path.dirname(d))
                except OSError:
                    pass
                print("đã xoá /%s/%s/" % (thu_muc, ma))
    # /album/ đổi thành /san-pham/: trang cũ chuyển hướng (Google không đưa trang cũ vào kết quả)
    ghi(os.path.join("album", "index.html"), """<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8"><title>Sản phẩm · Loop Production</title>
<meta name="robots" content="noindex"><link rel="canonical" href="%s">
<meta http-equiv="refresh" content="0; url=/san-pham/"></head>
<body><p>Trang Album đã chuyển sang <a href="/san-pham/">Sản phẩm</a>.</p></body></html>
""" % tuyet("/san-pham/"))

    # trang 404 (Google không đưa vào kết quả tìm kiếm)
    ghi(os.path.join("admin", "index.html"), trang_admin(anh_le(co_anh, dung_anh, list(TRANG))))

    ghi("404.html", phien_ban_anh(trang("404", "Không tìm thấy trang" + ten, "Trang bạn tìm không còn hoặc đã đổi địa chỉ.",
        banner("Không tìm thấy trang", "Trang bạn tìm không còn hoặc đã đổi địa chỉ.", "377A0805", "404")
        + nut("Về trang chủ", "/").replace('<div class="giua hien-dan">', '<div class="giua hien-dan" style="margin:60px 0">'))))

    # robots.txt + sitemap.xml (sitemap cần tên miền đầy đủ)
    robots = "User-agent: *\nAllow: /\nDisallow: /nguon/\nDisallow: /xay.py\nDisallow: /lam_chu_de.py\n"
    if TEN_MIEN:
        robots += "\nSitemap: " + tuyet("/sitemap.xml") + "\n"
        # sitemap + sitemap ảnh: liệt kê ảnh của từng trang để Google Hình ảnh tìm thấy dù ảnh do JS gắn (chủ đề)
        dong = []
        for s in TRANG:
            anh = "".join("<image:image><image:loc>%s</image:loc></image:image>" % tuyet(a) for a in anh_sm[s])
            dong.append("  <url><loc>%s</loc><lastmod>%s</lastmod><priority>%s</priority>%s</url>\n"
                        % (tuyet("/" + (s + "/" if s else "")), ngay_sua[s], "1.0" if not s else ("0.7" if "/" in s else "0.8"), anh))
        ghi("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n' + "".join(dong) + "</urlset>\n")
        print("đã dựng sitemap.xml (%d trang, %d ảnh)" % (len(TRANG), sum(len(v) for v in anh_sm.values())))
    else:
        print("CHƯA CÓ TÊN MIỀN: điền TEN_MIEN ở đầu xay.py rồi chạy lại để có canonical + sitemap.xml")
    ghi("robots.txt", robots)


if __name__ == "__main__":
    main()
