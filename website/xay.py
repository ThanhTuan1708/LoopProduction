#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""DỰNG TRANG WEB STUDIO (nhiều trang như haydaymedia.vn): ghép khối trong nguon/ thành từng trang.
  python xay.py        -> index.html + gioi-thieu/ album/ dich-vu/ bang-gia/ anh-cuoi/ lien-he/ (mỗi thư mục một index.html)
Sửa nội dung: sửa tệp trong nguon/ (hoặc phần TRANG bên dưới) rồi chạy lại. CSS chung: chung.css, JS chung: chung.js.
Mọi đường dẫn đều tuyệt đối (/anh/..., /chung.css) để trang con trong thư mục vẫn đúng."""
import hashlib
import json
import os
import re

GOC = os.path.dirname(os.path.abspath(__file__))
N = os.path.join(GOC, "nguon")

MENU_TRAI = [("gioi-thieu", "Giới thiệu"), ("album", "Album"), ("dich-vu", "Dịch vụ")]
MENU_PHAI = [("bang-gia", "Bảng giá"), ("anh-cuoi", "Ảnh cưới"), ("lien-he", "Liên hệ")]


def ban(tep):
    """Mã phiên bản theo nội dung tệp: sửa CSS / JS là đường dẫn đổi, trình duyệt lấy bản mới ngay."""
    with open(os.path.join(GOC, tep), "rb") as f:
        return hashlib.sha1(f.read()).hexdigest()[:10]


def doc(ten):
    with open(os.path.join(N, ten + ".html"), encoding="utf-8") as f:
        return f.read()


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
  <button class="moMenu" id="moMenu" type="button" aria-label="Mở menu"><i></i><i></i><i></i></button>
  <nav class="menu" aria-label="Menu trái">{menu(MENU_TRAI)}</nav>
  <a class="logo" href="/" aria-label="Loop Production – trang chủ"><b>Loop Production</b><i>Particular Loop</i></a>
  <nav class="menu phai" aria-label="Menu phải">{menu(MENU_PHAI)}</nav>
  <span></span>
</header>
<nav class="menuDt" id="menuDt" aria-label="Menu">
  <button class="dong" id="dongMenu" type="button" aria-label="Đóng menu">×</button>
  {dt}
</nav>
"""


CHAN = """<footer>
  <div class="lg"><a href="/"><img src="/anh/logo-den.png" alt="Particular Loop – Loop Production"></a></div>
  <div><b>Địa chỉ</b>: <a href="https://www.google.com/maps/search/?api=1&amp;query=510+Kinh+D%C6%B0%C6%A1ng+V%C6%B0%C6%A1ng+An+L%E1%BA%A1c+B%C3%ACnh+T%C3%A2n" target="_blank" rel="noopener">510 Kinh Dương Vương, An Lạc, Bình Tân, TP.HCM</a><br>
    <b>Điện thoại / Zalo</b>: <a href="tel:0989022432">0989 022 432</a></div>
  <div class="cot"><a href="/gioi-thieu/">Giới thiệu</a><a href="/album/">Album</a><a href="/dich-vu/">Dịch vụ</a></div>
  <div class="cot"><a href="/bang-gia/">Bảng giá</a><a href="/anh-cuoi/">Ảnh cưới</a><a href="/lien-he/">Liên hệ</a></div>
  <div class="ban-quyen">© Loop Production · Chuyên phóng sự cưới</div>
</footer>
"""


def banner(tieu, phu, anh, slug):
    return f"""<section class="banner">
  <img src="/anh/{anh}.jpg" alt="">
  <div class="nd hien-dan"><h1>{tieu}</h1>{f'<p>{phu}</p>' if phu else ''}
    <div class="vet"><a href="/">Trang chủ</a> &nbsp;/&nbsp; {tieu}</div></div>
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


def trang(slug, tieu_de, mo_ta, than):
    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{tieu_de}</title>
<meta name="description" content="{mo_ta}">
<meta name="theme-color" content="#FFFFFF">
<link rel="icon" href="/anh/logo-bieu-tuong.png">
<link rel="stylesheet" href="/phong.css?v={ban("phong.css")}">
<link rel="stylesheet" href="/chung.css?v={ban("chung.css")}">
</head>
<body>

{dau_trang(slug)}
{than}
{CHAN}
{doc("noi")}
<script src="/chung.js?v={ban("chung.js")}"></script>
</body>
</html>
"""


def main():
    k = {t: sua_duong(doc(t)) for t in ("bia", "gioi-thieu", "chuyen", "noi-bat", "gallery", "dich-vu", "bang-gia",
                                         "anh-cuoi", "dat", "lien-he")}
    co_anh = json.load(open(os.path.join(GOC, "anh", "co_anh.json")))
    ten = " · Loop Production"
    TRANG = {}

    # ---------- Trang chủ: như HayDay, mỗi khối là phần mở đầu và dẫn sang trang riêng ----------
    TRANG[""] = ("Loop Production · Phóng sự cưới – Chụp ảnh & quay phim cưới",
                 "Loop Production – phóng sự cưới: chụp ảnh và quay phim ngày cưới, Same Day Edit, Photobooth. 510 Kinh Dương Vương, Bình Tân. Zalo 0989 022 432.",
                 k["bia"] + them_truoc_dong(k["gioi-thieu"].replace('<p>', '<p>', 1), "")
                 .replace("</p>\n  </div>", "</p>\n    " + nut("Về Loop Production", "/gioi-thieu/").replace('class="giua hien-dan"', 'class="giua"') + "\n  </div>", 1)
                 + k["chuyen"]
                 + them_truoc_dong(k["noi-bat"], nut("Xem tất cả album", "/album/"))
                 + k["dich-vu"].replace('href="/bang-gia/">Xem bảng giá', 'href="/dich-vu/">Xem chi tiết dịch vụ')
                 + dai_cta("Bảng giá phóng sự cưới", "Bốn gói từ 8.000.000đ, giá trọn gói cho Lễ &amp; Tiệc. Xem chi tiết từng gói và các dịch vụ thêm.", "Xem bảng giá", "/bang-gia/")
                 + them_truoc_dong(k["anh-cuoi"].split('<form class="mo-album')[0] + "</section>\n", nut("Mở album ảnh cưới", "/anh-cuoi/"))
                 + k["dat"] + k["lien-he"])

    # ---------- Giới thiệu ----------
    TRANG["gioi-thieu"] = ("Giới thiệu" + ten, "Câu chuyện và cách làm việc của Loop Production – chuyên phóng sự cưới.",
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
    tat = "".join(f'<a href="/anh/{a}.jpg"><img src="/anh/{a}-nho.jpg" alt="Ảnh cưới Loop Production" loading="lazy" width="{w}" height="{h}"></a>'
                  for a, (w, h) in co_anh.items() if a != "bia-hon")
    TRANG["album"] = ("Album" + ten, "Album ảnh cưới phóng sự của Loop Production.",
        banner("Album", "Những đám cưới Loop đã đồng hành", "377A0805", "album")
        + k["noi-bat"] + them_truoc_dong(k["gallery"].replace('<div class="giua hien-dan"><a class="nut" href="/lien-he/">Xem thêm album</a></div>', ""), "")
        + f"""<section class="tat-ca" id="tat-ca">
  <h2 class="tieu hien-dan">Tất cả khoảnh khắc</h2>
  <p class="phu-de hien-dan">Chạm vào ảnh để xem cỡ lớn.</p>
  <div class="luoi-tat">{tat}</div>
</section>
""" + dai_cta("Ngày cưới của hai bạn", "Loop muốn được kể câu chuyện tiếp theo. Nhắn ngày cưới để giữ lịch nhé.", "Liên hệ đặt lịch", "/lien-he/"))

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
    TRANG["dich-vu"] = ("Dịch vụ" + ten, "Dịch vụ phóng sự cưới, Same Day Edit, Photobooth, Flycam, album của Loop Production.",
        banner("Dịch vụ", "Kể câu chuyện tình yêu bằng những thước phim và bức ảnh chân thật", "377A0086", "dich-vu")
        + dv + dai_cta("Chọn gói phù hợp", "Xem bảng giá bốn gói phóng sự cưới và các dịch vụ thêm.", "Xem bảng giá", "/bang-gia/"))

    # ---------- Bảng giá ----------
    TRANG["bang-gia"] = ("Bảng giá" + ten, "Bảng giá phóng sự cưới Loop Production: Basic, Standard, Premium, Signature và dịch vụ thêm.",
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
    TRANG["lien-he"] = ("Liên hệ" + ten, "Liên hệ đặt lịch phóng sự cưới Loop Production: Zalo 0989 022 432, 510 Kinh Dương Vương, Bình Tân.",
        banner("Liên hệ", "Loop Production luôn sẵn sàng lắng nghe hai bạn", "377A0008", "lien-he")
        + """<section class="thong-tin">
  <div class="o hien-dan"><h3>Zalo / Điện thoại</h3><p><a href="https://zalo.me/0989022432" target="_blank" rel="noopener">0989 022 432</a></p></div>
  <div class="o hien-dan"><h3>Địa chỉ</h3><p>510 Kinh Dương Vương, An Lạc, Bình Tân, TP.HCM</p></div>
  <div class="o hien-dan"><h3>Bản đồ</h3><p><a href="https://www.google.com/maps/search/?api=1&amp;query=510+Kinh+D%C6%B0%C6%A1ng+V%C6%B0%C6%A1ng+An+L%E1%BA%A1c+B%C3%ACnh+T%C3%A2n" target="_blank" rel="noopener">Mở Google Maps</a></p></div>
</section>
<section class="ban-do" aria-label="Bản đồ đường đến Loop Production">
  <iframe src="https://maps.google.com/maps?q=510%20Kinh%20D%C6%B0%C6%A1ng%20V%C6%B0%C6%A1ng%2C%20An%20L%E1%BA%A1c%2C%20B%C3%ACnh%20T%C3%A2n%2C%20H%E1%BB%93%20Ch%C3%AD%20Minh&amp;z=16&amp;hl=vi&amp;output=embed"
          title="Bản đồ: 510 Kinh Dương Vương, An Lạc, Bình Tân" loading="lazy" referrerpolicy="no-referrer-when-downgrade" allowfullscreen></iframe>
  <div class="mo"><a href="https://www.google.com/maps/dir/?api=1&amp;destination=510+Kinh+D%C6%B0%C6%A1ng+V%C6%B0%C6%A1ng+An+L%E1%BA%A1c+B%C3%ACnh+T%C3%A2n" target="_blank" rel="noopener">Chỉ đường bằng Google Maps</a></div>
</section>
""" + k["lien-he"])

    for slug, (tieu, mo_ta, than) in TRANG.items():
        p = os.path.join(GOC, slug, "index.html") if slug else os.path.join(GOC, "index.html")
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p + ".tam", "w", encoding="utf-8", newline="\n") as f:
            f.write(trang(slug, tieu, mo_ta, than))
        os.replace(p + ".tam", p)
        print("đã dựng", "/" + (slug + "/" if slug else ""))


if __name__ == "__main__":
    main()
