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

MENU_TRAI = [("gioi-thieu", "Giới thiệu"), ("album", "Album"), ("dich-vu", "Dịch vụ")]
MENU_PHAI = [("bang-gia", "Bảng giá"), ("anh-cuoi", "Ảnh cưới"), ("lien-he", "Liên hệ")]

# ---------- SEO ----------
# TÊN MIỀN của trang khi đưa lên mạng, KHÔNG có "/" cuối, ví dụ "https://loopproduction.vn".
# Để trống: vẫn có tiêu đề, mô tả, Open Graph, dữ liệu doanh nghiệp; điền vào rồi chạy lại xay.py để có thêm
# thẻ canonical, og:url, sitemap.xml (Google cần đường dẫn đầy đủ cho các phần này).
TEN_MIEN = "https://loopproduction.vn"
TEN_STUDIO = "Loop Production"
DIEN_THOAI = "+84989022432"
ANH_CHIA_SE = "/anh/chia-se.jpg"          # ảnh hiện khi gửi link qua Zalo / Facebook (1200x630, cắt từ bộ Tứ Thời & Hồng Phúc)
FACEBOOK = "https://www.facebook.com/loopproduction.vn"
ANH_DN = []                                # ảnh của studio cho dữ liệu doanh nghiệp (main điền: ảnh bìa các đám cưới)
# viết đúng kiểu Google Maps ghi ("Đ." + "Việt Nam") thì bản đồ mới cắm ghim đỏ đúng số nhà; viết khác chỉ ra con đường
DIA_CHI_MAP = "510 Đ. Kinh Dương Vương, An Lạc, Bình Tân, Thành phố Hồ Chí Minh, Việt Nam"
Q_MAP = quote(DIA_CHI_MAP)

# ---------- CHỦ ĐỀ ẢNH ----------
# Mỗi bộ ảnh trong anh/chu-de/<mã>/ (tạo bằng lam_chu_de.py) là một chủ đề: ảnh toàn trang + màu lấy từ ảnh.
# Mỗi lượt vào web chọn ngẫu nhiên một chủ đề, giữ nguyên khi chuyển trang; rời web quá số phút dưới đây thì lượt sau đổi chủ đề.
DOI_CHU_DE_SAU_PHUT = 30
GIU_BO_MAU = True          # True: bộ ảnh mẫu trong anh/ (màu xanh lá gốc) cũng là một chủ đề; False: chỉ dùng anh/chu-de/
SAC_GOC = 141              # sắc của màu xanh lá gốc #295338 (độ): các chủ đề khác chọn màu tránh xa màu này


def tuyet(duong):
    """Đường dẫn đầy đủ khi đã có tên miền (Google, Facebook, Zalo cần dạng này)."""
    return (TEN_MIEN.rstrip("/") + duong) if TEN_MIEN else duong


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
        "address": {"@type": "PostalAddress", "streetAddress": "510 Kinh Dương Vương", "addressLocality": "Phường An Lạc, Quận Bình Tân",
                    "addressRegion": "Thành phố Hồ Chí Minh", "addressCountry": "VN"},
        "hasMap": "https://www.google.com/maps/search/?api=1&query=" + Q_MAP,
        "areaServed": {"@type": "City", "name": "Thành phố Hồ Chí Minh"},
        "sameAs": [FACEBOOK, "https://zalo.me/0989022432"],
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
        ds.append({"id": "mau", "ten": "Bộ ảnh mẫu", "goc": "/anh/", "o": {m: m for m in co_anh}})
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
                   "tat": cd["anh"], "alt": "Ảnh cưới phóng sự · %s – Loop Production" % cd["ten"], "mau": bang_mau(h, h2)})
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
    for neo, trang in (("#gioi-thieu", "/gioi-thieu/"), ("#album", "/album/"), ("#gallery", "/album/#gallery"),
                       ("#dich-vu", "/dich-vu/"), ("#bang-gia", "/bang-gia/"), ("#anh-cuoi", "/anh-cuoi/"),
                       ("#lien-he", "/lien-he/")):
        h = h.replace('href="%s"' % neo, 'href="%s"' % trang)
    return h


def dau_trang(dang):
    def menu(ds):
        return "".join('<a href="/%s/"%s>%s</a>' % (s, ' class="dang" aria-current="page"' if s == dang else "", t) for s, t in ds)
    dt = '<a href="/"%s>Trang chủ</a>' % (' class="dang"' if dang == "" else "") + menu(MENU_TRAI + MENU_PHAI)
    return f"""<header class="top" id="top">
  <a class="logo" href="/" aria-label="Loop Production – trang chủ"><b>Loop Production</b><i>Wedding Journalism</i></a>
  <nav class="menu" aria-label="Menu chính">{menu(MENU_TRAI + MENU_PHAI)}</nav>
  <button class="moMenu" id="moMenu" type="button" aria-label="Mở menu" aria-controls="menuDt" aria-expanded="false"><i></i><i></i><i></i></button>
</header>
<nav class="menuDt" id="menuDt" aria-label="Menu">
  <button class="dong" id="dongMenu" type="button" aria-label="Đóng menu">×</button>
  {dt}
</nav>
"""


CHAN = """<footer>
  <div class="lg"><a href="/"><img src="/anh/logo-den.png" alt="Particular Loop – Loop Production"></a></div>
  <div><b>Địa chỉ</b>: <a href="https://www.google.com/maps/search/?api=1&amp;query=510+Kinh+D%C6%B0%C6%A1ng+V%C6%B0%C6%A1ng+An+L%E1%BA%A1c+B%C3%ACnh+T%C3%A2n" target="_blank" rel="noopener">510 Kinh Dương Vương, An Lạc, Bình Tân, TP.HCM</a><br>
    <b>Điện thoại / Zalo</b>: <a href="tel:0989022432">0989 022 432</a><br>
    <b>Facebook</b>: <a href="https://www.facebook.com/loopproduction.vn" target="_blank" rel="noopener">fb.com/loopproduction.vn</a></div>
  <div class="cot"><a href="/gioi-thieu/">Giới thiệu</a><a href="/album/">Album</a><a href="/dich-vu/">Dịch vụ</a></div>
  <div class="cot"><a href="/bang-gia/">Bảng giá</a><a href="/anh-cuoi/">Ảnh cưới</a><a href="/lien-he/">Liên hệ</a></div>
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


TEN_TRANG = {"": "Trang chủ", **dict(MENU_TRAI + MENU_PHAI)}


# ---------- TRANG RIÊNG CHO TỪNG ĐÁM CƯỚI (/album/<mã>/): mỗi trang một cơ hội lên Google ----------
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


def the_dam_cuoi(cac, tieu, phu, bo=None):
    """Khối thẻ dẫn sang trang từng đám cưới (mới nhất trước)."""
    the = ""
    for cd in reversed(cac):
        if cd["id"] == bo:
            continue
        b = anh_bia(cd)
        the += f"""
    <a class="dc hien-dan" href="/album/{cd['id']}/"><div class="o-anh"><img src="/anh/chu-de/{cd['id']}/{b[0]}-nho.jpg" alt="Phóng sự cưới {e(cd['ten'])}" loading="lazy" decoding="async" width="{b[1]}" height="{b[2]}"></div>
      <h3>{e(cd['ten'])}</h3><p>{e(rut_gon(cd.get('loi', ''), 110))}</p><span>Xem album {len(cd['anh'])} ảnh</span></a>"""
    if not the:
        return ""
    return f"""<section class="dam-cuoi">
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
    duong = "/album/%s/" % ma
    b = anh_bia(cd)
    loi = cd.get("loi", "").strip()
    doan = "".join("<p>%s</p>" % e(" ".join(x.split())) for x in [loi] + cd.get("bai", "").split("\n\n") if x.strip())
    if cd.get("dia_diem"):
        doan += '<p class="dia-diem"><b>Địa điểm</b>: %s</p>' % e(cd["dia_diem"])
    if cd.get("nguon"):
        doan += f'<p class="nguon"><a href="{e(cd["nguon"])}" target="_blank" rel="noopener">Xem bài đăng trên Facebook Loop Production</a></p>'
    luoi = "".join(f'<a href="/anh/chu-de/{ma}/{a}.jpg" data-w="{w}" data-h="{h}"><img src="/anh/chu-de/{ma}/{a}-nho.jpg" alt="Phóng sự cưới {e(ten)} – ảnh {i} – Loop Production" loading="lazy" decoding="async" width="{w}" height="{h}"></a>'
                   for i, (a, w, h) in enumerate(anh, 1))
    than = (banner(e(ten), "Album phóng sự cưới · %d ảnh" % len(anh), "chu-de/%s/%s" % (ma, b[0]), ma, vet=[("Album", "/album/")])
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
""" + the_dam_cuoi(cac, "Những đám cưới khác", "Mỗi bộ ảnh là một câu chuyện Loop đã được đồng hành.", bo=ma)
            + dai_cta("Ngày cưới của hai bạn", "Loop muốn được kể câu chuyện tiếp theo. Nhắn ngày cưới để giữ lịch nhé.", "Liên hệ đặt lịch", "/lien-he/"))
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
    seo = {"dang": "album", "anh": ("/anh/chu-de/%s/%s.jpg" % (ma, b[0]), b[1], b[2], "Phóng sự cưới " + e(ten)),
           "vet": [("Album", "/album/"), (ten, duong)], "them": [bo_anh],
           "anh_sm": ["/anh/chu-de/%s/%s.jpg" % (ma, a[0]) for a in anh]}
    return tieu_de, mo_ta, than, seo


def ban_do():
    """Bản đồ Google (không cần khoá API) + nút chỉ đường. Dùng ở trang chủ và trang Liên hệ."""
    return f"""<section class="ban-do" aria-label="Bản đồ đường đến Loop Production">
  <h2 class="tieu hien-dan">Đường đến Loop</h2>
  <p class="phu-de hien-dan">510 Kinh Dương Vương, phường An Lạc, quận Bình Tân, TP.HCM</p>
  <div class="khung hien-dan"><iframe src="https://maps.google.com/maps?q={Q_MAP}&amp;z=17&amp;hl=vi&amp;output=embed"
          title="Bản đồ Google: 510 Kinh Dương Vương, An Lạc, Bình Tân, TP.HCM" loading="lazy" referrerpolicy="no-referrer-when-downgrade" allowfullscreen></iframe></div>
  <div class="mo"><a class="nut" href="https://www.google.com/maps/dir/?api=1&amp;destination={Q_MAP}" target="_blank" rel="noopener">Chỉ đường bằng Google Maps</a></div>
</section>
"""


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


def trang(slug, tieu_de, mo_ta, than, dang=None, **seo):
    """dang: mục menu được tô (mặc định = slug); seo: anh / vet / them cho the_seo."""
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
{CHAN}
{doc("noi")}
<script src="/chung.js?v={ban("chung.js")}"></script>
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
    VI_TRI.update(co_anh)
    ds_chu_de, dam_cuoi = doc_chu_de(co_anh)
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
                 + them_truoc_dong(k["noi-bat"], nut("Xem tất cả album", "/album/"))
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

    # ---------- Album ----------
    tat = "".join(f'<a href="/anh/{a}.jpg" data-w="{w}" data-h="{h}"><img src="/anh/{a}-nho.jpg" alt="{mo_ta_anh.get(a, "Khoảnh khắc ngày cưới")} – Loop Production" loading="lazy" decoding="async" width="{w}" height="{h}"></a>'
                  for a, (w, h) in co_anh.items() if a != "bia-hon")
    TRANG["album"] = ("Album ảnh cưới phóng sự" + ten, "Album ảnh cưới phóng sự của Loop Production: lễ gia tiên, rước dâu, tiệc cưới tại TP.HCM. Xem những khoảnh khắc thật của các cặp đôi.",
        banner("Album", "Những đám cưới Loop đã đồng hành", "377A0805", "album")
        + the_dam_cuoi(dam_cuoi, "Các đám cưới Loop đã chụp", "Chọn một đám cưới để xem câu chuyện và trọn bộ ảnh phóng sự.")
        + k["noi-bat"] + them_truoc_dong(k["gallery"].replace('<div class="giua hien-dan"><a class="nut" href="/lien-he/">Xem thêm album</a></div>', ""), "")
        + f"""<section class="tat-ca" id="tat-ca">
  <h2 class="tieu hien-dan">Tất cả khoảnh khắc</h2>
  <p class="phu-de hien-dan">Chạm vào ảnh để xem cỡ lớn.</p>
  <div class="luoi-tat">{tat}</div>
</section>
""" + dai_cta("Ngày cưới của hai bạn", "Loop muốn được kể câu chuyện tiếp theo. Nhắn ngày cưới để giữ lịch nhé.", "Liên hệ đặt lịch", "/lien-he/"),
        {"anh_sm": list(ANH_DN)})

    # ---------- Mỗi đám cưới một trang: /album/<mã>/ ----------
    for cd in dam_cuoi:
        TRANG["album/" + cd["id"]] = trang_dam_cuoi(cd, dam_cuoi)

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
        + k["bang-gia"] + dai_cta("Giữ lịch ngày cưới", "Ngày đẹp thường kín lịch sớm. Nhắn Loop để được tư vấn gói phù hợp.", "Liên hệ ngay", "/lien-he/"))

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
    TRANG["lien-he"] = ("Liên hệ đặt lịch chụp cưới" + ten, "Liên hệ đặt lịch phóng sự cưới Loop Production: Zalo 0989 022 432, 510 Kinh Dương Vương, An Lạc, Bình Tân, TP.HCM. Xem bản đồ và chỉ đường.",
        banner("Liên hệ", "Loop Production luôn sẵn sàng lắng nghe hai bạn", "377A0008", "lien-he")
        + """<section class="thong-tin">
  <div class="o hien-dan"><h3>Zalo / Điện thoại</h3><p><a href="https://zalo.me/0989022432" target="_blank" rel="noopener">0989 022 432</a></p></div>
  <div class="o hien-dan"><h3>Địa chỉ</h3><p>510 Kinh Dương Vương, An Lạc, Bình Tân, TP.HCM</p></div>
  <div class="o hien-dan"><h3>Bản đồ</h3><p><a href="#ban-do">Xem bản đồ bên dưới</a></p></div>
</section>
""" + ban_do().replace('<section class="ban-do"', '<section class="ban-do" id="ban-do"', 1) + k["lien-he"])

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
    for slug, (tieu, mo_ta, than, *them) in TRANG.items():
        seo = dict(them[0]) if them else {}
        anh_sm[slug] = seo.pop("anh_sm", [])
        tep = os.path.join(slug, "index.html") if slug else "index.html"
        moi = trang(slug, tieu, mo_ta, than, **seo)
        cu = None
        if os.path.exists(os.path.join(GOC, tep)):
            with open(os.path.join(GOC, tep), encoding="utf-8") as f:
                cu = f.read()
        loc = tuyet("/" + (slug + "/" if slug else ""))
        ngay_sua[slug] = ngay_cu.get(loc, hom_nay) if cu == moi else hom_nay
        ghi(tep, moi)
        print("đã dựng", "/" + (slug + "/" if slug else ""))

    # xoá trang của đám cưới đã bỏ (thư mục anh/chu-de/<mã>/ đã xoá)
    for d in glob.glob(os.path.join(GOC, "album", "*", "index.html")):
        ma = os.path.basename(os.path.dirname(d))
        if "album/" + ma not in TRANG:
            os.remove(d)
            try:
                os.rmdir(os.path.dirname(d))
            except OSError:
                pass
            print("đã xoá /album/%s/ (không còn chủ đề này)" % ma)

    # trang 404 (Google không đưa vào kết quả tìm kiếm)
    ghi("404.html", trang("404", "Không tìm thấy trang" + ten, "Trang bạn tìm không còn hoặc đã đổi địa chỉ.",
        banner("Không tìm thấy trang", "Trang bạn tìm không còn hoặc đã đổi địa chỉ.", "377A0805", "404")
        + nut("Về trang chủ", "/").replace('<div class="giua hien-dan">', '<div class="giua hien-dan" style="margin:60px 0">')))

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
