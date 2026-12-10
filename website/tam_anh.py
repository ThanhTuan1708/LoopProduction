"""Tìm "tâm" (vùng khuôn mặt) của mọi ảnh trong anh/ để web cắt ảnh (object-fit: cover) mà không mất mặt người.

Chạy:  python tam_anh.py          (chỉ tính ảnh mới)
       python tam_anh.py --lai    (tính lại tất cả)
Kết quả: nguon/tam-anh.json  {"anh/377A0805": [x, y], "anh/chu-de/<mã>/01": [x, y], ...}  (x, y: % theo bề ngang / bề dọc).
Ảnh không thấy mặt thì không ghi (web để giữa ảnh như cũ). Ép tay một ảnh: sửa số trong tam-anh.json, thêm "tay": true
ở dạng [x, y, "tay"] để lần chạy sau không ghi đè.
xay.py đọc tệp này: ảnh trong HTML được thêm style="object-position: x% y%", ảnh đổi theo chủ đề do chu-de.js gắn.
Dò mặt bằng bộ dò có sẵn của Windows (Windows.Media.FaceAnalysis, qua nguon/do-mat.ps1): chạy trên Windows 10/11.
"""
import glob
import json
import os
import subprocess
import sys
import tempfile

GOC = os.path.dirname(os.path.abspath(__file__))
TEP = os.path.join(GOC, "nguon", "tam-anh.json")
PS1 = os.path.join(GOC, "nguon", "do-mat.ps1")


def do_mat(ds):
    """ds: đường dẫn ảnh -> {đường dẫn: (w, h, [[x, y, w, h], ...])}"""
    with tempfile.TemporaryDirectory() as tm:
        vao, ra = os.path.join(tm, "ds.txt"), os.path.join(tm, "ra.jsonl")
        with open(vao, "w", encoding="utf-8") as f:
            f.write("\n".join(ds))
        subprocess.run(["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", PS1, "-DsTep", vao, "-Ra", ra], check=True)
        kq = {}
        with open(ra, encoding="utf-8-sig") as f:
            for dong in f:
                d = json.loads(dong)
                if "loi" in d:
                    print("  lỗi", d["p"], d["loi"][:120])
                else:
                    kq[d["p"]] = (d["w"], d["h"], d["mat"])
        return kq


def tam(w, h, mat):
    if not mat:
        return None
    lon = max(r[2] * r[3] for r in mat)
    mat = [r for r in mat if r[2] * r[3] >= lon * 0.25]          # bỏ mặt quá nhỏ ở hậu cảnh
    x0 = min(r[0] for r in mat); x1 = max(r[0] + r[2] for r in mat)
    y0 = min(r[1] for r in mat); y1 = max(r[1] + r[3] for r in mat)
    return [round((x0 + x1) / 2 / w * 100), round((y0 + y1) / 2 / h * 100)]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    lai = "--lai" in sys.argv
    cu = {}
    if os.path.exists(TEP):
        with open(TEP, encoding="utf-8") as f:
            cu = json.load(f)
    ds = sorted(glob.glob(os.path.join(GOC, "anh", "*.jpg")) + glob.glob(os.path.join(GOC, "anh", "chu-de", "*", "[0-9]*.jpg")))
    ds = [d for d in ds if not d.endswith("-nho.jpg")]
    moi, can = {}, []
    for d in ds:
        ma = os.path.relpath(d, GOC).replace("\\", "/")[:-4]
        if ma in cu and (len(cu[ma]) > 2 or not lai):
            moi[ma] = cu[ma]                    # ép tay, hoặc đã tính
        elif ma + "#khong" in cu and not lai:
            moi[ma + "#khong"] = 1
        else:
            can.append((ma, d))
    if can:
        kq = do_mat([d for _, d in can])
        for ma, d in can:
            t = tam(*kq[d]) if d in kq else None
            if t:
                moi[ma] = t
            else:
                moi[ma + "#khong"] = 1          # đã xét, không thấy mặt
    with open(TEP, "w", encoding="utf-8", newline="\n") as f:
        json.dump(moi, f, ensure_ascii=False, separators=(",", ":"), sort_keys=True)
    print("tam-anh.json: %d ảnh có mặt người, %d ảnh không thấy mặt" % (sum(1 for k in moi if "#" not in k), sum(1 for k in moi if "#" in k)))


if __name__ == "__main__":
    main()
