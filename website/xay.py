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

MENU_TRAI = [("san-pham", "Sản phẩm"), ("dich-vu", "Dịch vụ"), ("vay-cuoi", 'Váy cưới<small class="sap-co">Sắp có</small>')]
MENU_PHAI = [("bang-gia", "Bảng giá"), ("anh-cuoi", "Ảnh cưới"), ("lien-he", "Liên hệ")]
# trang đã bỏ -> chuyển hướng (link cũ, Google): {đường dẫn cũ: (đường dẫn mới, tên trang mới)}
CHUYEN = {"album": ("/san-pham/", "Sản phẩm"), "phong-cach": ("/san-pham/", "Sản phẩm"), "gioi-thieu": ("/", "Trang chủ"), "video": ("/san-pham/", "Sản phẩm"),
          "bai-viet": ("/san-pham/", "Sản phẩm")}
# mục Bài viết đã bỏ: link cũ của từng bài (/bai-viet/<mã>/) về bộ ảnh cùng mã; main điền vào CHUYEN
BAI_CU = ("phien-ban-dep-nhat", "khoanh-khac-vo-gia", "muoi-ba-nam", "quen-tu-19-tuoi", "chuyen-tinh-15-nam",
          "tu-thoi-hong-phuc", "huy-hoa-bao-tram", "bao-chau-viktor", "nhom-ban-than", "tu-hom-nay-la-gia-dinh")
SP = "san-pham"            # trang Sản phẩm (bộ ảnh cưới), trước đây là /album/

# ---------- SEO ----------
# TÊN MIỀN của trang khi đưa lên mạng, KHÔNG có "/" cuối, ví dụ "https://loopproduction.vn".
# Để trống: vẫn có tiêu đề, mô tả, Open Graph, dữ liệu doanh nghiệp; điền vào rồi chạy lại xay.py để có thêm
# thẻ canonical, og:url, sitemap.xml (Google cần đường dẫn đầy đủ cho các phần này).
TEN_MIEN = "https://loopproduction.vn"
TEN_STUDIO = "Loop Production"
ANH_CHIA_SE = "/anh/chia-se.jpg"          # ảnh hiện khi gửi link qua Zalo / Facebook (1200x630, cắt từ bộ Tứ Thời & Hồng Phúc)
ANH_DN = []                                # ảnh của studio cho dữ liệu doanh nghiệp (main điền: ảnh bìa các đám cưới)


def doc_json(p):
    with open(os.path.join(GOC, p), encoding="utf-8") as f:
        return json.load(f)


# DỮ LIỆU admin sửa được trong /admin/ → "Sửa trang web" (cũng sửa tay được, rồi chạy lại xay.py):
#   nguon/cai-dat.json: số điện thoại, Zalo, Facebook, TikTok, YouTube, dòng bản quyền, chi nhánh
#     (chi nhánh: "map" viết đúng kiểu Google Maps ghi ("Đ." + "Việt Nam") thì bản đồ mới cắm ghim đỏ đúng số nhà)
#   nguon/trang.json: tiêu đề + mô tả Google, chữ banner từng trang ("trang") và tiêu đề các khối dựng tự động ("chu")
#   nguon/*.html: chữ các khối (mỗi đoạn chữ có data-s="<tệp>-<số>", mỗi mục thêm / xoá được có data-l, xem gan_ma_nguon)
CAI_DAT = doc_json("nguon/cai-dat.json")
TR = doc_json("nguon/trang.json")
DIEN_THOAI = "+84" + CAI_DAT["dien_thoai"].lstrip("0")
FACEBOOK = CAI_DAT["facebook"]
TIKTOK = CAI_DAT["tiktok"]
YOUTUBE = CAI_DAT["youtube"]
ZALO = CAI_DAT["zalo"]
CHI_NHANH = CAI_DAT["chi_nhanh"]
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
# cách chọn chủ đề (admin chỉnh ở tab "Chủ đề web"): che_do = ngau-nhien | chon (ngẫu nhiên trong các bộ đã chọn) | theo-ngay | co-dinh
CD_CAI = {"che_do": "ngau-nhien", "chon": [], "co_dinh": "", "phut": 30, "giu_mau": True}
if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "nguon", "chu-de-cai-dat.json")):
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "nguon", "chu-de-cai-dat.json"), encoding="utf-8") as _f:
        CD_CAI.update(json.load(_f))
DOI_CHU_DE_SAU_PHUT = max(1, int(CD_CAI.get("phut") or 30))
GIU_BO_MAU = bool(CD_CAI.get("giu_mau", True))   # True: bộ ảnh mẫu trong anh/ (màu xanh lá gốc) cũng là một chủ đề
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


def thay_bien():
    """Chữ thay cho {{...}} trong nguon/*.html (số điện thoại, mạng xã hội lấy từ cai-dat.json). admin-web.js đổi ngược lại khi ghi."""
    dt = CAI_DAT["dien_thoai"]
    return {"{{ZALO}}": ZALO, "{{FACEBOOK}}": FACEBOOK, "{{TIKTOK}}": TIKTOK, "{{YOUTUBE}}": YOUTUBE, "{{DT_DEP}}": dt_dep(dt), "{{DT}}": dt}


def doc(ten):
    with open(os.path.join(N, ten + ".html"), encoding="utf-8") as f:
        h = f.read()
    for k, v in thay_bien().items():
        h = h.replace(k, v)
    return h


# ---------- MÃ CHO TỪNG ĐOẠN CHỮ (trình "Sửa trang web" của /admin/ tìm lại đúng chỗ trong nguon/*.html để ghi) ----------
# data-s="<tệp>-<số>": khối chữ (mọi con bên trong chỉ là chữ / b / i / a / span / br…), admin sửa chữ.
# data-l="<tệp>-<số>": mục lặp lại (thẻ dịch vụ, gói giá, dòng danh sách…): admin thêm (nhân bản) / xoá. Viết data-l (không số)
# vào thẻ mới là đủ: xay.py tự gắn số. Mã đã gắn không bao giờ đổi, nên mỗi lần chạy chỉ thêm mã cho chữ mới.
CHU_NHO = {"b", "i", "em", "strong", "small", "br", "span", "a", "u", "sup", "sub", "s", "mark"}
KHONG_SUA = {"script", "style", "svg", "select", "option", "textarea", "button", "form", "input", "iframe", "template", "img",
             "video", "picture", "source"}
KHONG_TEP = {"chan", "dau", "noi"}          # khối cũ không dùng / nút nổi


def gan_ma(src, goc_ten):
    """-> src có data-s / data-l đủ mã (giữ nguyên mọi thứ khác)."""
    from html.parser import HTMLParser
    dong = [0] + [m.end() for m in re.finditer("\n", src)]
    goc = {"tag": "", "con": [], "chu": False, "cam": False}
    ngan = [goc]

    class P(HTMLParser):
        def vt(self):
            l, c = self.getpos()
            return dong[l - 1] + c

        def handle_starttag(self, tag, attrs, rong=False):
            cha = ngan[-1]
            n = {"tag": tag, "at": dict(attrs), "vt": self.vt(), "the": self.get_starttag_text(), "con": [], "chu": False,
                 "cam": cha["cam"] or tag in KHONG_SUA}
            cha["con"].append(n)
            if not rong and tag not in ("br", "img", "input", "meta", "link", "hr", "source", "wbr"):
                ngan.append(n)

        def handle_startendtag(self, tag, attrs):
            self.handle_starttag(tag, attrs, True)

        def handle_endtag(self, tag):
            for i in range(len(ngan) - 1, 0, -1):
                if ngan[i]["tag"] == tag:
                    del ngan[i:]
                    break

        def handle_data(self, d):
            if d.strip():
                ngan[-1]["chu"] = True

        def handle_entityref(self, name):
            ngan[-1]["chu"] = True

        handle_charref = handle_entityref

    P(convert_charrefs=False).feed(src)
    # ảnh (data-a="<tệp>-a<số>"): để admin xoá đúng một vị trí ảnh, dù cùng ảnh đó còn dùng ở chỗ khác
    so_a = max([0] + [int(x) for x in re.findall(r'data-a="%s-a(\d+)"' % re.escape(goc_ten), src)])

    def chi_chu(n):          # mọi con là thẻ chữ, có chữ
        return all(c["tag"] in CHU_NHO and chi_chu_con(c) for c in n["con"])

    def chi_chu_con(n):
        return all(c["tag"] in CHU_NHO and chi_chu_con(c) for c in n["con"])

    def co_chu(n):
        return n["chu"] or any(co_chu(c) for c in n["con"])

    them, so = [], [0]
    for m in re.finditer(r'data-[sl]="%s-(\d+)"' % re.escape(goc_ten), src):
        so[0] = max(so[0], int(m.group(1)))

    def moi():
        so[0] += 1
        return "%s-%d" % (goc_ten, so[0])

    def di_anh(n):
        nonlocal so_a
        for c in n["con"]:
            if c["tag"] == "img" and "data-a" not in c["at"] and re.match(r"/?anh/", c["at"].get("src") or ""):
                so_a += 1
                them.append((c["vt"] + 4, 0, ' data-a="%s-a%d"' % (goc_ten, so_a)))
            di_anh(c)
    di_anh(goc)

    def di(n):
        for c in n["con"]:
            if c["cam"]:
                continue
            the = c["the"]
            if "data-l" in c["at"] and not c["at"]["data-l"]:
                m = re.search(r"\sdata-l(?=[\s>/])", the)
                them.append((c["vt"] + m.start(), len(m.group(0)), ' data-l="%s"' % moi()))
            if c["tag"] not in CHU_NHO and chi_chu(c) and co_chu(c):
                if "data-s" not in c["at"]:
                    them.append((c["vt"] + 1 + len(c["tag"]), 0, ' data-s="%s"' % moi()))
            else:
                di(c)
    di(goc)
    for vt, bo, chen in sorted(them, reverse=True):
        src = src[:vt] + chen + src[vt + bo:]
    return src


def gan_ma_nguon():
    """Gắn mã còn thiếu cho mọi nguon/*.html (ghi lại tệp nếu có đổi)."""
    for p in sorted(glob.glob(os.path.join(N, "*.html"))):
        ten = os.path.basename(p)[:-5]
        if ten in KHONG_TEP:
            continue
        with open(p, encoding="utf-8") as f:
            cu = f.read()
        moi_ = gan_ma(cu, ten)
        if moi_ != cu:
            with open(p, "w", encoding="utf-8", newline="\n") as f:
                f.write(moi_)
            print("đã gắn mã chữ cho nguon/%s.html" % ten)


# ---------- ẢNH ADMIN ĐÃ XOÁ KHỎI TRANG ----------
# nguon/anh-an.json: [{"id": "gallery-a3", "ma": "377A0436", "cho": "Gallery 3"}]. Chỉ bỏ ảnh ở đúng vị trí đó khi dựng web;
# tệp ảnh và nguon/*.html giữ nguyên, nên admin bấm "Hiện lại" là có lại.
try:
    with open(os.path.join(N, "anh-an.json"), encoding="utf-8") as _f:
        AN = {x["id"] for x in json.load(_f)}
except (FileNotFoundError, ValueError, TypeError, KeyError):      # chưa có tệp / tệp hỏng: hiện mọi ảnh, không làm hỏng cả lần dựng web
    AN = set()
TEN_KHOI = {"bia": "Ảnh bìa", "gioi-thieu": "Giới thiệu", "chuyen": "Câu chuyện Loop", "noi-bat": "Feature Wedding", "gallery": "Gallery",
            "dich-vu": "Thẻ dịch vụ", "dat": "Khối Đặt lịch", "lien-he": "Nền khối Liên hệ", "dich-vu-chi-tiet": "Chi tiết dịch vụ",
            "vay-cuoi": "Thẻ váy cưới"}
CHO_ANH = {}               # mọi vị trí ảnh xoá được: {id: {id, ma, dt, ten, trang: [slug]}} (cho /admin/)


def an_anh(h, slug):
    """Ghi lại các vị trí ảnh của trang, rồi bỏ những ảnh admin đã xoá (cùng khung chỉ chứa ảnh đó: figure / a / div)."""
    the = re.findall(r'<img\b[^>]*\sdata-a="[^"]+"[^>]*>', h)
    ids = [re.search(r'\sdata-a="([^"]+)"', t).group(1) for t in the]
    for t, i in zip(the, ids):
        tep = i.rsplit("-", 1)[0]
        if i.startswith("banner-"):
            ten = "Banner"
        else:
            cung = [x for x in dict.fromkeys(ids) if x.rsplit("-", 1)[0] == tep]
            ten = TEN_KHOI.get(tep, tep) + (" %d" % (cung.index(i) + 1) if len(cung) > 1 else "")
        dt = re.search(r'\sdata-dt="/anh/([\w-]+)\.jpg"', t)
        ma = re.search(r'\ssrc="/anh/([^"?]+?)(?:-nho)?\.(?:jpe?g|png|webp)"', t)
        c = CHO_ANH.setdefault(i, {"id": i, "ma": ma.group(1) if ma else "",
                                   "dt": dt.group(1) if dt else "", "ten": ten, "trang": []})
        if slug not in c["trang"]:
            c["trang"].append(slug)
    an = AN & set(ids)
    bia = [i for i in ids if i.startswith("bia-")]
    if bia and all(i in an for i in bia):
        an.discard(bia[0])                 # trang chủ luôn còn ít nhất một ảnh bìa
    if not an:
        return h
    bo = lambda m: "" if m.group("id") in an else m.group(0)
    anh_ = r'<img\b[^>]*\sdata-a="(?P<id>[^"]+)"[^>]*>'
    h = re.sub(r"<(?P<t>figure|a|div)\b[^>]*>\s*" + anh_ + r"\s*</(?P=t)>", bo, h)
    h = re.sub(anh_, bo, h)
    h = re.sub(r'<div class="cot">\s*</div>', "", h)            # Feature Wedding: cột hết ảnh
    if bia and '<figure class="hien">' not in h:
        h = h.replace("<figure>", '<figure class="hien">', 1)   # ảnh bìa đầu tiên hiện ngay khi mở trang
    return h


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
    ma_co = {c["id"] for c in ds}
    che_do = CD_CAI.get("che_do") if CD_CAI.get("che_do") in ("ngau-nhien", "chon", "theo-ngay", "co-dinh") else "ngau-nhien"
    chon = [m for m in CD_CAI.get("chon", []) if m in ma_co]
    co_dinh = CD_CAI.get("co_dinh") if CD_CAI.get("co_dinh") in ma_co else ""
    if (che_do == "chon" and not chon) or (che_do == "co-dinh" and not co_dinh):
        che_do = "ngau-nhien"
    du_lieu = json.dumps({"phut": DOI_CHU_DE_SAU_PHUT, "che_do": che_do, "chon": chon, "co_dinh": co_dinh, "ds": ds},
                         ensure_ascii=False, separators=(",", ":"))
    print("chọn chủ đề: %s%s" % (che_do, (" " + ", ".join(chon)) if che_do == "chon" else (" " + co_dinh) if che_do == "co-dinh" else ""))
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
    for neo, trang in (("#gioi-thieu", "/#gioi-thieu"), ("#album", "/san-pham/"), ("#gallery", "/san-pham/"),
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
  <div class="cot"><a href="/san-pham/">Sản phẩm</a><a href="/dich-vu/">Dịch vụ</a><a href="/vay-cuoi/">Váy cưới</a><a href="/dat-lich/">Đặt lịch</a></div>
  <div class="cot"><a href="/bang-gia/">Bảng giá</a><a href="/anh-cuoi/">Ảnh cưới</a><a href="/lien-he/">Liên hệ</a></div>
  <div class="ban-quyen">{e(CAI_DAT["ban_quyen"])}</div>
</footer>
"""


def banner(tieu, phu, anh, slug, vet=(), j_tieu="", j_phu=""):
    """vet: các cấp giữa "Trang chủ" và trang này, [(tên, đường dẫn), …]. j_tieu / j_phu: thuộc tính data-j… cho trình sửa."""
    giua = "".join(f'<a href="{d}">{t}</a> &nbsp;/&nbsp; ' for t, d in vet)
    return f"""<section class="banner">
  <img{'' if '/' in anh else f' data-a="banner-{slug}"'} src="/anh/{anh}.jpg" alt="{re.sub("<[^>]+>", "", tieu)} – ảnh cưới Loop Production" fetchpriority="high" decoding="async">
  <div class="nd hien-dan"><h1{j_tieu}>{tieu}</h1>{f'<p{j_phu}>{phu}</p>' if phu else ''}
    <div class="vet"><a href="/">Trang chủ</a> &nbsp;/&nbsp; {giua}{re.sub("<[^>]+>", "", tieu)}</div></div>
</section>
"""


def jh(duong):
    """Thuộc tính cho chữ lấy từ nguon/trang.json (chữ có thẻ b / i…): data-jh="tệp|đường.dẫn"."""
    return ' data-jh="nguon/trang.json|%s"' % duong


def jt(tep, duong):
    """Thuộc tính cho chữ thuần lấy từ một tệp JSON (bộ ảnh cưới, phong cách): data-j="tệp|đường.dẫn"."""
    return ' data-j="%s|%s"' % (tep, duong)


def chu(k, **bien):
    """-> (chữ trong trang.json "chu", thuộc tính data-jh). bien: {so_bo: 10} thay {so_bo}; trình sửa đổi ngược lại khi ghi."""
    h, thay = TR["chu"][k], []
    for b, v in bien.items():
        if "{%s}" % b in h:
            h = h.replace("{%s}" % b, str(v))
            thay.append("{%s}=%s" % (b, v))
    return h, jh("chu." + k) + (' data-thay="%s"' % e(";".join(thay)) if thay else "")


def khoa_tr(slug):
    """Khoá của trang trong trang.json ("404" đổi thành "loi-404": khoá toàn số bị JavaScript xếp lên đầu khi ghi lại tệp)."""
    return "loi-404" if slug == "404" else slug


def banner_tr(slug, vet=()):
    """Banner của trang tĩnh, chữ lấy từ trang.json."""
    k = khoa_tr(slug)
    t = TR["trang"][k]
    return banner(t["banner"], t.get("phu", ""), t["anh"], slug, vet, jh("trang.%s.banner" % k), jh("trang.%s.phu" % k))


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


TEN_TRANG = {"": "Trang chủ", **dict(MENU_TRAI + MENU_PHAI), "dat-lich": "Đặt lịch"}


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


def thu_tu_hien(cac):
    """Thứ tự hiện các bộ ảnh cưới (trang Sản phẩm, "Những đám cưới khác"): bộ có trong nguon/thu-tu-bo-anh.json (admin xếp
    trong /admin/) đứng trước theo đúng thứ tự đó, bộ còn lại sau, mới nhất trước. Màu chủ đề không đổi theo thứ tự này."""
    xep = [m for m in doc_json("nguon/thu-tu-bo-anh.json") if isinstance(m, str)]
    vt = {m: i for i, m in enumerate(xep)}
    moi_truoc = list(reversed(cac))
    return sorted(moi_truoc, key=lambda cd: (0, vt[cd["id"]]) if cd["id"] in vt else (1, moi_truoc.index(cd)))


def ta(x):
    """chữ hoặc (chữ, thuộc tính data-jh của chu()) -> (chữ, thuộc tính)."""
    return x if isinstance(x, tuple) else (x, "")


def so_cot(n):
    """Số cột của lưới n thẻ để hàng cuối không lẻ loi một thẻ."""
    return n if n <= 4 else 4 if n % 4 == 0 or n % 3 == 1 else 3


def the_dam_cuoi(cac, tieu, phu, id_="", duoi=""):
    """Khối thẻ dẫn sang trang từng đám cưới. tieu / phu: chữ hoặc chu(...); duoi: mã thêm dưới các thẻ (nút)."""
    (tieu, at_t), (phu, at_p) = ta(tieu), ta(phu)
    the = ""
    for cd in cac:
        b = anh_bia(cd)
        the += f"""
    <a class="dc hien-dan" href="/san-pham/{cd['id']}/" data-bo="{cd['id']}" data-pc="{' '.join(cd.get('phong_cach', []))}"><div class="o-anh">{('<div class="pc-nhom">' + nhan_pc(cd) + '</div>') if cd.get('phong_cach') else ''}<img src="/anh/chu-de/{cd['id']}/{b[0]}-nho.jpg" alt="Phóng sự cưới {e(cd['ten'])}" loading="lazy" decoding="async" width="{b[1]}" height="{b[2]}"></div>
      <h3>{e(cd['ten'])}</h3><p>{e(rut_gon(cd.get('loi', ''), 110))}</p><span>Xem album {len(cd['anh'])} ảnh</span></a>"""
    if not the:
        return ""
    return f"""<section class="dam-cuoi"{f' id="{id_}"' if id_ else ""}>
  <h2 class="tieu hien-dan"{at_t}>{tieu}</h2>
  <p class="phu-de hien-dan"{at_p}>{phu}</p>
  <div class="luoi-dc" style="--cot:{so_cot(len(cac))}">{the}
  </div>{duoi}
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
    tep_cd = "anh/chu-de/%s/chu-de.json" % ma
    doan = ("<p%s>%s</p>" % (jt(tep_cd, "loi"), e(" ".join(loi.split())))) if loi else ""
    doan += "".join("<p%s>%s</p>" % (jt(tep_cd, "bai#%d" % i), e(" ".join(x.split())))
                    for i, x in enumerate(cd.get("bai", "").split("\n\n")) if x.strip())
    if cd.get("phong_cach"):
        doan += '<p class="pc-bo">Phong cách: %s</p>' % nhan_pc(cd, lien_ket=True)
    if cd.get("dia_diem"):
        doan += '<p class="dia-diem"><b>Địa điểm</b>: <span%s>%s</span></p>' % (jt(tep_cd, "dia_diem"), e(cd["dia_diem"]))
    if cd.get("nguon"):
        doan += f'<p class="nguon"><a href="{e(cd["nguon"])}" target="_blank" rel="noopener">Xem bài đăng trên Facebook Loop Production</a></p>'
    luoi = "".join(f'<a href="/anh/chu-de/{ma}/{a}.jpg" data-w="{w}" data-h="{h}" style="--r:{w / h:.3f}"><img src="/anh/chu-de/{ma}/{a}-nho.jpg" alt="Phóng sự cưới {e(ten)} – ảnh {i} – Loop Production" loading="lazy" decoding="async" width="{w}" height="{h}"></a>'
                   for i, (a, w, h) in enumerate(anh, 1))
    (t1, a1), (t2, a2), (t3, a3) = chu("dc_tieu"), chu("dc_anh_tieu"), chu("dc_anh_phu")
    (t4, a4), (t5, a5) = chu("dc_phim_tieu"), chu("dc_phim_phu")
    vd = cd.get("video", "").strip()
    # phim cưới của bộ: ảnh bìa là ảnh bìa của bộ, bấm mới tải trình phát (chung.js); chưa có video thì khối ẩn (trình sửa trang hiện ô thêm)
    phim = f"""<section class="phim-cuoi"{'' if vd else ' hidden'} data-bo="{ma}">
  <h2 class="tieu hien-dan"{a4}>{t4}</h2>
  <p class="phu-de hien-dan"{a5}>{t5}</p>
  <div class="phim-khung hien-dan" data-video="{e(vd)}" data-ten="Phim cưới {e(ten)}">
    <button type="button" class="phim-bia" aria-label="Phát phim cưới {e(ten)}"><img src="/anh/chu-de/{ma}/{b[0]}.jpg" alt="" loading="lazy" decoding="async" width="{b[1]}" height="{b[2]}"><span class="phim-chu"><span class="phim-nhan">Phim cưới</span><span class="phim-ten">{e(ten)}</span></span><span class="phim-phat" aria-hidden="true"></span></button>
  </div>
</section>
"""
    khac = [x for x in thu_tu_hien(cac) if x["id"] != ma]
    chung = lambda x: len(set(x.get("phong_cach", [])) & set(cd.get("phong_cach", [])))
    cung = sorted((x for x in khac if chung(x)), key=lambda x: -chung(x))[:3]      # cùng nhiều phong cách nhất trước
    than = (banner(e(ten), "Album phóng sự cưới · %d ảnh" % len(anh), "chu-de/%s/%s" % (ma, b[0]), ma, vet=[("Sản phẩm", "/san-pham/")],
                   j_tieu=jt(tep_cd, "ten"))
            + f"""<section class="cau-chuyen">
  <div class="nd hien-dan">
    <h2 class="tieu"{a1}>{t1}</h2>
    {doan}
  </div>
</section>
""" + f"""<section class="tat-ca" id="tat-ca">
  <h2 class="tieu hien-dan"{a2}>{t2}</h2>
  <p class="phu-de hien-dan"{a3}>{t3}</p>
  <div class="luoi-tat" data-co-dinh>{luoi}</div>
</section>
""" + phim + phong_cach_khac(an=next((p["pc"]["id"] for p in PC_CO if p["pc"]["id"] in cd.get("phong_cach", [])), None))
            + the_dam_cuoi(cung or khac[:3], chu("dc_khac_tieu" if cung else "bo_anh_tieu"), chu("dc_khac_phu"),
                           duoi=nut("Xem tất cả đám cưới", "/san-pham/#bo-anh")))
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
  <h2 class="tieu hien-dan"{chu("ban_do_tieu")[1]}>{chu("ban_do_tieu")[0]}</h2>
  <p class="phu-de hien-dan"{chu("ban_do_phu")[1]}>{chu("ban_do_phu")[0]}</p>
  <div class="cac-cn">{o}
  </div>
</section>
"""


# ---------- PHONG CÁCH: cửa vào trang Sản phẩm, trang riêng từng phong cách (/phong-cach/<duong>/), gợi ý phong cách khác ----------
# nguon/phong-cach.json: [{id, duong, ten, mo, anh}]. id: mã ghi trong "phong_cach" của bộ ảnh; duong: đường dẫn của trang;
# anh: ["<bộ>/<số ảnh>"]: tấm đầu là ảnh đại diện, tấm ngang đầu tiên là ảnh đầu trang (máy tính), còn lại là "Khoảnh khắc".
# Admin xếp ảnh trong /admin/. Ảnh đã xoá hoặc thuộc bộ không còn phong cách này thì tự bỏ qua.
PC = "phong-cach"
PC_TEP = "nguon/phong-cach.json"
PHONG_CACH = doc_json(PC_TEP)
PC_IT_ANH = 6              # phong cách có ít ảnh hơn số này thì lấy thêm ảnh từ các bộ của nó
PC_CO = []                 # các phong cách có đám cưới (main điền): [{i, pc, duong, bo: [bộ ảnh], anh: [{cd, so, w, h}]}]


def ten_ngan(pc):
    return pc["ten"].split("·")[0].strip()


def ten_trong_cau(pc):
    """"Vui vẻ · Hoạt náo" -> "vui vẻ, hoạt náo"."""
    return ", ".join(x.strip() for x in pc["ten"].split("·")).lower()


def ten_pc(pc):
    """Tên phong cách xuống dòng ở dấu "·" (dấu ẩn bằng CSS, chữ vẫn là "Vui vẻ · Hoạt náo" để sửa trong /admin/)."""
    return " <i>·</i> ".join(e(x.strip()) for x in pc["ten"].split("·"))


def cac_phong_cach(cac):
    ds = []
    for i, pc in enumerate(PHONG_CACH):
        bo = [cd for cd in thu_tu_hien(cac) if pc["id"] in cd.get("phong_cach", [])]
        if not bo:
            continue
        co = {"%s/%s" % (cd["id"], a[0]): {"cd": cd, "so": a[0], "w": a[1], "h": a[2]} for cd in bo for a in cd["anh"]}
        ma = [m for m in dict.fromkeys(pc.get("anh", [])) if m in co]
        if len(ma) < PC_IT_ANH:          # phong cách mới, hoặc ảnh đã chọn bị xoá gần hết: lần lượt lấy ảnh bìa rồi ảnh kế tiếp của từng bộ
            xep = [[anh_bia(cd)[0]] + [a[0] for a in cd["anh"]] for cd in bo]
            them = ["%s/%s" % (cd["id"], x[k]) for k in range(max(map(len, xep))) for cd, x in zip(bo, xep) if k < len(x)]
            ma = list(dict.fromkeys(ma + them))[:max(len(ma), 12)]
        ds.append({"i": i, "pc": pc, "duong": "/%s/%s/" % (PC, pc["duong"]), "bo": bo, "anh": [co[m] for m in ma]})
    return ds


def anh_o(a, cd_lon, thuoc=""):
    """<img> của một ảnh trong bộ ảnh cưới, trình duyệt tự chọn cỡ. cd_lon: thuộc tính sizes cho (ảnh dọc, ảnh ngang)."""
    goc, w, h = "/anh/chu-de/%s/%s" % (a["cd"]["id"], a["so"]), a["w"], a["h"]
    nho = round(w * min(1, 900 / max(w, h)))
    return (f'<img src="{goc}-nho.jpg" srcset="{goc}-nho.jpg {nho}w, {goc}.jpg {w}w" sizes="{cd_lon[w >= h]}" '
            f'alt="" decoding="async" width="{w}" height="{h}"{thuoc}>')


def tam_o(a):
    return TAM.get("anh/chu-de/%s/%s" % (a["cd"]["id"], a["so"]), [50, 40])[:2]


def nhan_pc(cd, lien_ket=False):
    """Nhãn phong cách của một bộ ảnh."""
    ds = [p for p in PC_CO if p["pc"]["id"] in cd.get("phong_cach", [])]
    if lien_ket:
        return "".join(f'<a class="pc-nhan" href="{p["duong"]}">{e(ten_ngan(p["pc"]))}</a>' for p in ds)
    return "".join(f'<i class="pc-nhan">{e(ten_ngan(p["pc"]))}</i>' for p in ds)


def o_phong_cach(p, thuoc="", anh_thuoc=' loading="lazy"'):
    """Một ô phong cách: ảnh đại diện + tên + lời tả, bấm là sang trang phong cách. data-them: các ảnh sau để ô tự đổi (chung.js)."""
    pc, n = p["pc"], len(p["bo"])
    them = "|".join("/anh/chu-de/%s/%s-nho.jpg %d %d" % (a["cd"]["id"], a["so"], *tam_o(a)) for a in p["anh"][1:3])
    return f"""
    <a class="pc-o" href="{p['duong']}" data-pc="{pc['id']}"{thuoc}>
      <div class="pc-anh" data-them="{them}">{anh_o(p['anh'][0], ("(min-width: 861px) 34vw, 50vw", "(min-width: 861px) 64vw, 70vw"), anh_thuoc)}</div>
      <div class="pc-chu"><h2 class="pc-ten"{jt(PC_TEP, "%d.ten" % p['i'])}>{ten_pc(pc)}</h2>
        <p class="pc-mo"{jt(PC_TEP, "%d.mo" % p['i'])}>{e(pc['mo'])}</p><span class="pc-so">{n} đám cưới</span></div>
    </a>"""


def cua_phong_cach():
    """Màn hình đầu của trang Sản phẩm: câu hỏi + các phong cách cạnh nhau."""
    (t1, a1), (t2, a2) = chu("pc_tieu"), chu("pc_phu")
    o = "".join(o_phong_cach(p, anh_thuoc=' fetchpriority="high"') for p in PC_CO)
    return f"""<section class="pc-vao" id="phong-cach">
  <div class="pc-dau"><h1{a1}>{t1}</h1>
    <p{a2}>{t2}</p></div>
  <div class="pc-cua">{o}
  </div>
</section>
"""


def doan_phong_cach():
    """"Chưa chắc mình hợp phong cách nào?": mỗi phong cách góp 2 ảnh, khách chạm những tấm thích, chung.js đếm rồi gợi ý.
    Luôn đặt cuối trang Sản phẩm: mọi phần gợi ý phong cách chỉ hiện sau khi khách đã xem ảnh."""
    if len(PC_CO) < 2:
        return ""
    kho = [(p, p["anh"][3:5] if len(p["anh"]) > 4 else p["anh"][1:3]) for p in PC_CO]
    nua = len(kho) // 2
    chon = [(p, a[0]) for p, a in kho if a] + [(p, a[1]) for p, a in kho[nua:] + kho[:nua] if len(a) > 1]
    tam = "".join(f"""
    <button type="button" class="pc-tam" data-pc="{p['pc']['id']}" aria-pressed="false" aria-label="Ảnh {i} / {len(chon)}">{anh_o(a, ("(min-width: 861px) 22vw, 46vw",) * 2, ' loading="lazy"')}</button>"""
                  for i, (p, a) in enumerate(chon, 1))
    (t1, a1), (t2, a2) = chu("pc_doan_tieu"), chu("pc_doan_phu")
    return f"""<section class="pc-doan" hidden>
  <h2 class="tieu hien-dan"{a1}>{t1}</h2>
  <p class="phu-de hien-dan"{a2}>{t2}</p>
  <div class="pc-cac-tam hien-dan">{tam}
  </div>
  <p class="pc-kq" role="status"></p>
</section>
"""


def phong_cach_khac(an=None, bo=None):
    """Gợi ý phong cách khác khi xem xong. an: phong cách đang xem (ẩn đi, chung.js có thể đổi theo phong cách khách vừa đi qua);
    bo: phong cách bỏ hẳn (trang của chính nó)."""
    ds = [p for p in PC_CO if p["pc"]["id"] != bo]
    if len(ds) < (1 if bo else 2):
        return ""
    (t1, a1), (t2, a2) = chu("pc_khac_tieu"), chu("pc_khac_phu")
    o = "".join(o_phong_cach(p, " hidden" if p["pc"]["id"] == an else "") for p in ds)
    return f"""<section class="pc-khac">
  <h2 class="tieu hien-dan"{a1}>{t1}</h2>
  <p class="phu-de hien-dan"{a2}>{t2}</p>
  <div class="pc-cua hien-dan">{o}
  </div>
</section>
"""


def trang_phong_cach(p):
    """Trang của một phong cách -> (tiêu đề, mô tả, thân trang, thêm cho the_seo + sitemap)."""
    pc, anh, trong_cau = p["pc"], p["anh"], ten_trong_cau(p["pc"])
    dau = anh[0]
    ngang = next((a for a in anh if a["w"] >= a["h"]), dau)
    tep = lambda a, duoi="": "/anh/chu-de/%s/%s%s.jpg" % (a["cd"]["id"], a["so"], duoi)
    (dx, dy), (nx, ny) = tam_o(dau), tam_o(ngang)
    # màn hình dọc: ảnh đại diện (đúng ảnh khách vừa bấm); màn hình ngang: ảnh ngang. Nền = ảnh nhỏ để có hình ngay khi ảnh lớn đang tải
    img = anh_o(ngang, ("100vw", "100vw"), f' fetchpriority="high" style="--nx:{nx}%;--ny:{ny}%;--dx:{dx}%;--dy:{dy}%"').replace(
        'alt=""', f'alt="Ảnh cưới phong cách {e(trong_cau)} – Loop Production"')
    doc_ = "" if dau is ngang else (f'<source media="(max-aspect-ratio: 1/1)" srcset="{tep(dau, "-nho")} 600w, {tep(dau)} {dau["w"]}w" '
                                    f'sizes="100vw" width="{dau["w"]}" height="{dau["h"]}">')
    (t1, a1), (t2, a2), (t3, a3) = chu("pc_anh_tieu", phong_cach=trong_cau), chu("pc_bo_tieu", phong_cach=trong_cau), chu("pc_bo_phu")
    con = [a for a in anh if a is not dau and a is not ngang]
    luoi = "".join(f'<a href="{tep(a)}" data-w="{a["w"]}" data-h="{a["h"]}" data-trang="/san-pham/{a["cd"]["id"]}/" style="--r:{a["w"] / a["h"]:.3f}">'
                   f'<img src="{tep(a, "-nho")}" alt="{e(a["cd"]["ten"])}" loading="lazy" decoding="async" width="{a["w"]}" height="{a["h"]}"></a>' for a in con)
    than = (f"""<section class="pc-bia" data-pc="{pc['id']}" style="--nen-ngang:url({tep(ngang, '-nho')});--nen-doc:url({tep(dau, '-nho')})">
  <picture>{doc_}{img}</picture>
  <div class="nd"><h1 class="pc-ten"{jt(PC_TEP, "%d.ten" % p['i'])}>{ten_pc(pc)}</h1>
    <p class="pc-mo"{jt(PC_TEP, "%d.mo" % p['i'])}>{e(pc['mo'])}</p>
    <div class="vet"><a href="/">Trang chủ</a> &nbsp;/&nbsp; <a href="/san-pham/">Sản phẩm</a> &nbsp;/&nbsp; {e(ten_ngan(pc))}</div></div>
</section>
""" + (f"""<section class="tat-ca pc-kk" data-pc="{pc['id']}">
  <h2 class="tieu hien-dan"{a1}>{t1}</h2>
  <div class="luoi-tat" data-co-dinh>{luoi}</div>
</section>
""" if con else "") + the_dam_cuoi(p["bo"], (t2, a2), (t3, a3)) + phong_cach_khac(bo=pc["id"]))
    trang_pc = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Phong cách " + pc["ten"], "description": pc["mo"], "url": tuyet(p["duong"]),
                "inLanguage": "vi", "hasPart": [{"@type": "ImageGallery", "name": "Phóng sự cưới " + cd["ten"], "url": tuyet("/san-pham/%s/" % cd["id"])} for cd in p["bo"]]}
    seo = {"dang": SP, "anh": (tep(ngang), ngang["w"], ngang["h"], "Ảnh cưới phong cách " + e(trong_cau)),
           "vet": [("Sản phẩm", "/san-pham/"), (pc["ten"], p["duong"])], "them": [trang_pc], "anh_sm": [tep(a) for a in anh]}
    return ("Ảnh cưới phong cách %s · %s" % (e(trong_cau), TEN_STUDIO),
            e(pc["mo"]) + " Xem %d đám cưới phong cách %s do Loop Production chụp." % (len(p["bo"]), e(trong_cau)), than, seo)


def thong_tin_lien_he():
    cn = "".join(f"""
  <div class="o hien-dan"><h3>{c["ten"].replace("Loop Production – ", "")}</h3><p>{c["ngan"]}</p>
    <p><a href="https://www.google.com/maps/dir/?api=1&amp;destination={quote(c["map"])}" target="_blank" rel="noopener">Chỉ đường</a></p></div>""" for c in CHI_NHANH)
    return f"""<section class="thong-tin">
  <div class="o hien-dan"><h3>Zalo / Điện thoại</h3><p><a href="{ZALO}" target="_blank" rel="noopener">{dt_dep(CHI_NHANH[0]["dt"])}</a></p>
    <p><a href="/dat-lich/">Đặt lịch online</a></p></div>{cn}
  <div class="o hien-dan"><h3>Mạng xã hội</h3><p><a href="{FACEBOOK}" target="_blank" rel="noopener">Facebook</a> · <a href="{TIKTOK}" target="_blank" rel="noopener">TikTok</a></p></div>
</section>
"""


# ---------- ĐẶT LỊCH ----------
def trang_dat_lich():
    thu = ["chủ nhật", "thứ 2", "thứ 3", "thứ 4", "thứ 5", "thứ 6", "thứ 7"]
    nt = "%s – %s" % (thu[min(NGAY_THUONG)], thu[max(NGAY_THUONG)]) if NGAY_THUONG else ""
    return f"""<section class="lich-dat" id="lich-dat">
  <h2 class="tieu hien-dan"{chu("lich_tieu")[1]}>{chu("lich_tieu")[0]}</h2>
  <p class="phu-de hien-dan"{chu("lich_phu")[1]}>{chu("lich_phu")[0]}</p>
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
{BUOC_DAT[0]}"""


def dat_lich_js():
    """Cấu hình cho dat-lich.js (Firebase để trống: chưa có ngày đã đặt, yêu cầu gửi qua Zalo)."""
    cfg = {"firebase": FIREBASE, "ngay_thuong": NGAY_THUONG, "uu_dai": UU_DAI_MAC_DINH, "zalo": ZALO, "gia_lap": GIA_LAP_LICH}
    return ('<script>window.LOOP_DAT_LICH=%s;</script>\n<script src="/dat-lich.js?v=%s" defer></script>'
            % (json.dumps(cfg, ensure_ascii=False).replace("</", "<\\/"), ban("dat-lich.js")))


def ten_tr(s):
    """Tên trang dạng chữ thuần cho /admin/ (menu có thể kèm thẻ, vd "Váy cưới<small>…")."""
    return "Trang chủ" if s == "" else "Trang lỗi 404" if s == "404" else re.sub(r"<(\w+)[^>]*>.*?</\1>|<[^>]+>", "", TEN_TRANG.get(s, s))


def anh_le(co_anh, dung, cac_trang):
    """Danh sách ảnh lẻ trong anh/ cho mục "Ảnh của trang" của /admin/: tệp, có ảnh nhỏ (-nho) không, có phải vị trí
    đổi theo chủ đề (co_anh.json) không, cỡ, và trang nào dùng."""
    def ten_trang(ds):
        ds = sorted(set(ds), key=cac_trang.index)
        if len(ds) >= len(cac_trang) - 1:
            return ["Mọi trang"]
        ra, bo = [], 0
        for s in ds:
            if s.startswith(SP + "/"): bo += 1
            else: ra.append(ten_tr(s))
        return ra + (["%d trang bộ ảnh" % bo] if bo else [])
    ds = []
    for p in sorted(glob.glob(os.path.join(GOC, "anh", "*.jpg")) + glob.glob(os.path.join(GOC, "anh", "*.png"))):
        ten, duoi = os.path.splitext(os.path.basename(p))
        if ten.endswith("-nho"):
            continue
        ds.append({"ma": ten, "tep": "anh/" + ten + duoi, "nho": os.path.exists(os.path.join(GOC, "anh", ten + "-nho.jpg")),
                   "chu_de": ten in co_anh, "co": co_anh.get(ten), "dung": ten_trang(dung.get(ten, []))})
    ds.sort(key=lambda a: (not a["chu_de"], a["tep"].endswith(".png"), list(co_anh).index(a["ma"]) if a["chu_de"] else 0, a["ma"]))
    return ds


def trang_admin(anh_le_ds=(), cac_trang=()):
    """/admin/: trang quản trị (không vào sitemap, Google không đưa vào kết quả)."""
    cfg = json.dumps(FIREBASE, ensure_ascii=False).replace("</", "<\\/")
    gh = json.dumps(dict(GITHUB, v=ban("admin-anh.js"), vw=ban("admin-web.js")), ensure_ascii=False).replace("</", "<\\/")
    web = json.dumps({"trang": list(cac_trang), "bien": thay_bien(),
                      "cho_anh": [dict(c, trang=[ten_tr(s) for s in c["trang"]]) for c in CHO_ANH.values()]}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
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
    <nav class="ad-tab"><button type="button" data-tab="web" class="dang">Sửa trang web</button><button type="button" data-tab="yc">Yêu cầu đặt lịch<b id="demYc"></b></button><button type="button" data-tab="lich">Lịch &amp; ưu đãi</button><button type="button" data-tab="bo">Bộ ảnh cưới</button><button type="button" data-tab="cd">Chủ đề web</button><button type="button" data-tab="le">Ảnh của trang</button></nav>

    <div id="ghKhung">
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

    <div id="tab-web"><p class="trong">Đang tải…</p></div>
    <div id="tab-bo" hidden><p class="trong">Đang tải…</p></div>
    <div id="tab-cd" hidden><p class="trong">Đang tải…</p></div>
    <div id="tab-le" hidden><p class="trong">Đang tải…</p></div>
    <dialog class="ad-hop-thoai" id="adHopThoai"></dialog>

    <div id="tab-yc" hidden>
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
  </section>
  <p class="ad-bao" id="adBao" role="status"></p>
</main>
<script>window.LOOP_FB={cfg};window.LOOP_GH={gh};window.LOOP_ANH_LE={le};window.LOOP_WEB={web};</script>
<script type="module" src="/admin.js?v={ban("admin.js")}"></script>
</body>
</html>
"""


BUOC_DAT = [""]            # khối "Đặt lịch thế nào?" (nguon/buoc-dat-lich.html): main điền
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


# chuyển cảnh mượt giữa các trang (trình duyệt chưa hỗ trợ thì chuyển trang như thường). Phải nằm ngay đầu <head> của MỌI trang:
# để trong chung.css, hoặc thiếu ở một trang, là trình duyệt bỏ hiệu ứng và báo lỗi khi đi tới trang đó.
CHUYEN_CANH = "<style>@media (prefers-reduced-motion: no-preference) { @view-transition { navigation: auto; } }</style>"


def trang(slug, tieu_de, mo_ta, than, dang=None, cuoi="", **seo):
    """dang: mục menu được tô (mặc định = slug); cuoi: mã thêm trước </body>; seo: anh / vet / them cho the_seo.
    Mọi trang (trừ Đặt lịch, 404) kết thúc bằng dải "Đặt lịch ngày cưới" có nút Đặt lịch."""
    if slug not in ("dat-lich", "404") and 'class="dat"' not in than:
        than += DAT_KHOI[0]
    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
{CHUYEN_CANH}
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
{gan_vi_tri(an_anh(than, slug))}</main>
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
    gan_ma_nguon()
    k = {t: sua_duong(doc(t)) for t in ("bia", "gioi-thieu", "chuyen", "noi-bat", "gallery", "dich-vu", "bang-gia", "anh-cuoi", "dat",
                                        "lien-he", "dich-vu-chi-tiet", "buoc-anh-cuoi", "buoc-dat-lich", "vay-cuoi",
                                        "cta-trang-chu", "cta-dich-vu")}
    co_anh = json.load(open(os.path.join(GOC, "anh", "co_anh.json")))
    DAT_KHOI[0] = k["dat"]
    BUOC_DAT[0] = k["buoc-dat-lich"]
    VI_TRI.update(co_anh)
    ds_chu_de, dam_cuoi = doc_chu_de(co_anh)
    theo_ma = {cd["id"]: cd for cd in dam_cuoi}
    for ma in BAI_CU:              # bộ ảnh cùng mã đã xoá thì về trang Sản phẩm
        CHUYEN["bai-viet/" + ma] = ("/%s/%s/" % (SP, ma), e(theo_ma[ma]["ten"])) if ma in theo_ma else CHUYEN["bai-viet"]
    ghi_chu_de_js(ds_chu_de)
    ANH_DN[:] = ["/anh/chu-de/%s/%s.jpg" % (cd["id"], anh_bia(cd)[0]) for cd in dam_cuoi]
    # chữ mô tả ảnh (alt) lấy từ các khối nguon/: Google Hình ảnh đọc chữ này, ảnh nào chưa có thì dùng câu chung
    mo_ta_anh = {}
    for khoi in k.values():
        for ma, alt in re.findall(r'src="/anh/([\w-]+?)(?:-nho)?\.jpg"[^>]*?alt="([^"]+)"', khoi):
            mo_ta_anh.setdefault(ma, alt)
    TRANG = {}
    so_bo = len(dam_cuoi)

    def td(slug):           # tiêu đề + mô tả Google của trang tĩnh (trang.json)
        t = TR["trang"][khoa_tr(slug)]
        return t["tieu_de"].replace("{so_bo}", str(so_bo)), t["mo_ta"].replace("{so_bo}", str(so_bo))

    # ---------- Trang chủ: như HayDay, mỗi khối là phần mở đầu và dẫn sang trang riêng ----------
    TRANG[""] = (*td(""),
                 k["bia"] + them_truoc_dong(re.sub(   # trang chủ: tiêu đề này là H1 (hiện ra, có từ khoá)
                     r'<h2 data-s="[^"]*" class="chu-ky">Loop Production</h2>',
                     '<h1 class="chu-ky">Loop Production<small>Phóng sự cưới · Chụp ảnh &amp; quay phim cưới TP.HCM</small></h1>', k["gioi-thieu"], 1), "")
                 + k["chuyen"]
                 + them_truoc_dong(k["noi-bat"], nut("Xem tất cả sản phẩm", "/san-pham/"))
                 + k["dich-vu"]
                 + k["cta-trang-chu"]
                 + them_truoc_dong(k["anh-cuoi"].split('<form class="mo-album')[0] + "</section>\n", nut("Mở album ảnh cưới", "/anh-cuoi/"))
                 + k["dat"] + k["lien-he"] + ban_do(),
                 {"anh_sm": [ANH_CHIA_SE] + ANH_DN})

    # ---------- Váy cưới: tính năng sắp ra mắt ----------
    TRANG["vay-cuoi"] = (*td("vay-cuoi"), banner_tr("vay-cuoi") + k["vay-cuoi"])

    # ---------- Sản phẩm: bộ ảnh cưới (trước đây /album/) ----------
    PC_CO[:] = cac_phong_cach(dam_cuoi)
    TRANG[SP] = (*td(SP),
        cua_phong_cach() + the_dam_cuoi(thu_tu_hien(dam_cuoi), chu("bo_anh_tieu"), chu("bo_anh_phu", so_bo=so_bo), id_="bo-anh") + doan_phong_cach(),
        {"anh_sm": list(ANH_DN)})

    # ---------- Mỗi phong cách một trang: /phong-cach/<duong>/ ----------
    for p in PC_CO:
        TEN_TRANG[p["duong"].strip("/")] = "Phong cách " + p["pc"]["ten"]
        TRANG[p["duong"].strip("/")] = trang_phong_cach(p)

    # ---------- Mỗi đám cưới một trang: /san-pham/<mã>/ ----------
    for cd in dam_cuoi:
        TRANG[SP + "/" + cd["id"]] = trang_dam_cuoi(cd, dam_cuoi)

    # ---------- Đặt lịch: lịch trống / đã đặt, ưu đãi ngày thường, gửi yêu cầu ----------
    TRANG["dat-lich"] = (*td("dat-lich"), banner_tr("dat-lich") + trang_dat_lich(), {"cuoi": dat_lich_js()})

    # ---------- Dịch vụ ----------
    TRANG["dich-vu"] = (*td("dich-vu"), banner_tr("dich-vu") + k["dich-vu-chi-tiet"] + k["cta-dich-vu"])

    # ---------- Bảng giá ----------
    TRANG["bang-gia"] = (*td("bang-gia"), banner_tr("bang-gia") + k["bang-gia"])

    # ---------- Ảnh cưới (dịch vụ trang khách) ----------
    TRANG["anh-cuoi"] = (*td("anh-cuoi"), banner_tr("anh-cuoi") + k["anh-cuoi"] + k["buoc-anh-cuoi"])

    # ---------- Liên hệ ----------
    TRANG["lien-he"] = (*td("lien-he"), banner_tr("lien-he") + thong_tin_lien_he()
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

    # xoá trang của đám cưới đã bỏ (thư mục anh/chu-de/<mã>/ đã xoá), của phong cách đã bỏ + trang /album/<mã>/ cũ
    for thu_muc in (SP, PC, "album"):
        for d in glob.glob(os.path.join(GOC, thu_muc, "*", "index.html")):
            ma = os.path.basename(os.path.dirname(d))
            if thu_muc + "/" + ma not in TRANG or thu_muc == "album":
                os.remove(d)
                try:
                    os.rmdir(os.path.dirname(d))
                except OSError:
                    pass
                print("đã xoá /%s/%s/" % (thu_muc, ma))
    # trang đã bỏ (/album/, /gioi-thieu/, /video/, /bai-viet/): chuyển hướng (link cũ vẫn dùng được, Google không đưa trang cũ vào kết quả)
    for cu_, (moi_, ten_) in CHUYEN.items():
        ghi(os.path.join(cu_, "index.html"), """<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8"><title>%s · Loop Production</title>
<meta name="robots" content="noindex"><link rel="canonical" href="%s">
<meta http-equiv="refresh" content="0; url=%s"></head>
<body><p>Trang này đã chuyển sang <a href="%s">%s</a>.</p></body></html>
""" % (ten_, tuyet(moi_.split("#")[0]), moi_, moi_, ten_))

    # trang 404 (Google không đưa vào kết quả tìm kiếm)
    cac_trang = [{"slug": s_, "ten": re.sub(r"\s*·\s*Loop Production$", "", html_lib.unescape(v[0]))} for s_, v in TRANG.items()]
    ghi(os.path.join("admin", "index.html"), trang_admin(anh_le(co_anh, dung_anh, list(TRANG)), cac_trang))

    ghi("404.html", phien_ban_anh(trang("404", *td("404"),
        banner_tr("404")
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
