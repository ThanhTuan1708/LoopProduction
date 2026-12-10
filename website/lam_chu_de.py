#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""TẠO MỘT CHỦ ĐỀ ẢNH cho trang web: mỗi bộ ảnh cưới = một chủ đề (ảnh toàn trang + màu nhấn lấy từ ảnh).
Mỗi lượt khách vào web, trang chọn ngẫu nhiên một chủ đề (xem nguon/chu-de.js).

  python lam_chu_de.py <thư mục bài> <mã> "<tên>"            ví dụ:
  python lam_chu_de.py D:\\downloadfber\\downloads\\100089653790220\\2026-09-24_1559732676168154 tu-thoi-hong-phuc "Tứ Thời & Hồng Phúc"
  rồi chạy: python xay.py

<thư mục bài> là một thư mục do tool tải ảnh Facebook tạo ra (có các .jpg, noi-dung.txt, dep-nhat/), hoặc bất kỳ
thư mục ảnh nào. Có dep-nhat/ thì lấy ảnh theo thứ tự điểm trong đó trước, thiếu ảnh dọc / ngang thì lấy thêm từ cả bài.
Kết quả: anh/chu-de/<mã>/01.jpg, 01-nho.jpg, … và chu-de.json (tên, nguồn, danh sách ảnh, phân bố sắc màu "sac").
Màu của chủ đề do xay.py tự chọn từ "sac". Muốn ép màu bằng tay: thêm vào chu-de.json, ví dụ "chinh": 200, "nhan": 30
(sắc màu theo độ, 0 đỏ – 120 xanh lá – 240 xanh dương) rồi chạy lại xay.py. Bỏ chủ đề: xoá thư mục anh/chu-de/<mã>/.
"""
import argparse
import colorsys
import glob
import json
import os
import re
import shutil
import sys

from PIL import Image, ImageFilter, ImageOps, ImageStat

GOC = os.path.dirname(os.path.abspath(__file__))
CAN_NGANG, CAN_DOC = 9, 8        # số vị trí ảnh ngang / dọc trên web (theo anh/co_anh.json): thiếu thì lấy thêm
CO_LON, CO_NHO = 2000, 900       # cạnh dài ảnh lớn / ảnh nhỏ, giống bộ ảnh mẫu


# ---------- chọn ảnh ----------
def mo(tep):
    im = Image.open(tep)
    return ImageOps.exif_transpose(im).convert("RGB")


def dhash(im):
    """Dấu vân tay 64 bit: hai ảnh gần trùng (chụp liên tiếp) có dấu gần giống nhau."""
    g = im.convert("L").resize((9, 8), Image.LANCZOS)
    p = list(g.getdata())
    return sum(1 << i for i in range(64) if p[(i // 8) * 9 + i % 8] > p[(i // 8) * 9 + i % 8 + 1])


def do_net(im):
    g = im.convert("L")
    g.thumbnail((512, 512))
    return ImageStat.Stat(g.filter(ImageFilter.FIND_EDGES)).var[0]


def chon_anh(thu_muc, so):
    dep = sorted(glob.glob(os.path.join(thu_muc, "dep-nhat", "*.jpg")))
    con = sorted(glob.glob(os.path.join(thu_muc, "*.jpg")))
    du_phong = sorted(con, key=lambda t: -do_net(mo(t)))       # ảnh còn lại của bài: nét nhất trước
    chon, dau, du = [], [], []                                  # đã chọn (tệp, ngang?), dấu vân tay, dự phòng
    for t in dep + du_phong:
        im = mo(t)
        h = dhash(im)
        if any(bin(h ^ x).count("1") <= 6 for x in dau):
            continue                          # trùng / gần trùng ảnh đã chọn
        (chon if len(chon) < so else du).append((t, im.size[0] >= im.size[1]))
        dau.append(h)
    # đủ ảnh dọc / ngang cho các vị trí trên web
    for ngang, can in ((False, CAN_DOC), (True, CAN_NGANG)):
        thieu = can - sum(1 for _, n in chon if n == ngang)
        for x in [x for x in du if x[1] == ngang][:max(0, thieu)]:
            chon.append(x)
    return [t for t, _ in chon]


# ---------- màu ----------
def sac_mau(anh):
    """Phân bố sắc màu của bộ ảnh: 24 ô, mỗi ô 15° (0° đỏ, 120° xanh lá, 240° xanh dương), đơn vị %.
    xay.py dùng để chọn màu chủ đạo + màu nhấn cho chủ đề (sao cho các chủ đề khác màu nhau)."""
    o = [0.0] * 24
    for im in anh:
        nho = im.copy()
        nho.thumbnail((64, 64))
        for r, g, b in nho.getdata():
            h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
            if s < 0.18 or l < 0.12 or l > 0.88:       # bỏ màu xám, quá tối, quá sáng
                continue
            o[int(h * 24) % 24] += s * (1 - abs(l - 0.5) * 2)
    t = sum(o) or 1
    return [round(x / t * 100, 1) for x in o]


# ---------- chữ của bài ----------
GIU_LAI = ("bai", "dia_diem", "chinh", "nhan")   # khoá studio tự thêm vào chu-de.json


def doc_noi_dung(thu_muc):
    """noi-dung.txt của tool tải ảnh: vài dòng đầu "Link: …", "Ngày đăng: …", rồi một dòng trống, rồi chữ của bài.
    -> (link bài, ngày đăng d/m/yyyy, câu chuyện)."""
    nguon, ngay, loi = "", "", ""
    nd = os.path.join(thu_muc, "noi-dung.txt")
    if os.path.exists(nd):
        with open(nd, encoding="utf-8") as f:
            dau, _, than = f.read().partition("\n\n")
        for dong in dau.splitlines():
            if dong.startswith("Link:"): nguon = dong[5:].strip()
            if dong.startswith("Ngày đăng:"): ngay = dong.split()[-1]
        loi = "\n".join(d.strip() for d in than.strip().splitlines() if not re.fullmatch(r"(#\S+\s*)+", d.strip()))   # bỏ dòng toàn hashtag
    return nguon, ngay, loi


# ---------- chạy ----------
def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")   # cửa sổ lệnh Windows: in được tiếng Việt
    except AttributeError:
        pass
    ap = argparse.ArgumentParser(description="Tạo một chủ đề ảnh cho trang web Loop Production.")
    ap.add_argument("thu_muc", help="thư mục ảnh của một bài (do tool tải ảnh Facebook tạo)")
    ap.add_argument("ma", help="mã chủ đề: chữ thường không dấu, nối bằng gạch, ví dụ tu-thoi-hong-phuc")
    ap.add_argument("ten", help='tên hiển thị trong chú thích ảnh, ví dụ "Tứ Thời & Hồng Phúc"')
    ap.add_argument("-n", "--so", type=int, default=30, help="số ảnh lấy (mặc định 30)")
    a = ap.parse_args()
    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", a.ma) or a.ma == "mau":
        sys.exit("Mã chủ đề chỉ gồm chữ thường không dấu, số và dấu gạch (không dùng 'mau').")
    if not os.path.isdir(a.thu_muc):
        sys.exit("Không thấy thư mục: " + a.thu_muc)

    tep = chon_anh(a.thu_muc, a.so)
    if len(tep) < 4:
        sys.exit("Thư mục có quá ít ảnh (%d) để làm chủ đề." % len(tep))
    ra = os.path.join(GOC, "anh", "chu-de", a.ma)
    giu = {}                                   # chạy lại: giữ phần studio tự viết / ép màu trong chu-de.json cũ
    if os.path.exists(os.path.join(ra, "chu-de.json")):
        with open(os.path.join(ra, "chu-de.json"), encoding="utf-8") as f:
            cu = json.load(f)
        giu = {k: cu[k] for k in GIU_LAI if k in cu}
    if os.path.isdir(ra):
        shutil.rmtree(ra)
    os.makedirs(ra)

    ds, nho_ds = [], []
    for i, t in enumerate(tep, 1):
        im = mo(t)
        ten = "%02d" % i
        lon = im.copy(); lon.thumbnail((CO_LON, CO_LON), Image.LANCZOS)
        lon.save(os.path.join(ra, ten + ".jpg"), quality=82, optimize=True, progressive=True)
        nho = im.copy(); nho.thumbnail((CO_NHO, CO_NHO), Image.LANCZOS)
        nho.save(os.path.join(ra, ten + "-nho.jpg"), quality=80, optimize=True, progressive=True)
        ds.append([ten, lon.size[0], lon.size[1]])
        nho_ds.append(nho)

    sac = sac_mau(nho_ds)
    nguon, ngay, loi = doc_noi_dung(a.thu_muc)
    du_lieu = {"id": a.ma, "ten": a.ten, "nguon": nguon, "ngay": ngay, "loi": loi}
    du_lieu.update(giu)
    du_lieu.update({"anh": ds, "sac": sac})
    with open(os.path.join(ra, "chu-de.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(du_lieu, f, ensure_ascii=False, indent=1)
    doc = sum(1 for _, w, hh in ds if hh > w)
    print("Chủ đề %s: %d ảnh (%d ngang, %d dọc)" % (a.ma, len(ds), len(ds) - doc, doc))
    print("-> chạy python xay.py để đưa chủ đề vào trang")


if __name__ == "__main__":
    main()
