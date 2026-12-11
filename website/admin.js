/* TRANG QUẢN TRỊ /admin/ (Firebase): đăng nhập email + mật khẩu, chỉ tài khoản có tài liệu quan_tri/<uid> mới sửa được.
   - Yêu cầu đặt lịch (yeu_cau): duyệt (ngày đó thành "đã kín lịch"), từ chối, xoá.
   - Lịch & ưu đãi (cong_khai/lich): bật / tắt ngày đã kín lịch, ưu đãi riêng từng ngày, ưu đãi ngày thường.
   - Video (cong_khai/video): thêm, xoá, đổi thứ tự video hiện ở trang Sản phẩm.
   - Sửa trang web: admin-web.js (trang web thật trong khung, bấm vào chữ để sửa, thêm / xoá mục, thay ảnh; ghi vào repo GitHub).
   - Bộ ảnh cưới, Ảnh của trang: admin-anh.js (ghi ảnh vào repo GitHub).
   Mọi chữ khách gửi chỉ được gắn dạng text (không innerHTML) để tránh chèn mã. */
const C = window.LOOP_FB || {};
const $ = (id) => document.getElementById(id);
const THU = ['CN', 'T2', 'T3', 'T4', 'T5', 'T6', 'T7'];
const THU_DAI = ['Chủ nhật', 'Thứ 2', 'Thứ 3', 'Thứ 4', 'Thứ 5', 'Thứ 6', 'Thứ 7'];
const SDK = 'https://www.gstatic.com/firebasejs/12.6.0/';

const el = (tag, thuoc, ...con) => {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(thuoc || {})) {
    if (v == null || v === false) continue;
    if (k.startsWith('on')) e.addEventListener(k.slice(2), v);
    else if (k === 'text') e.textContent = v;
    else e.setAttribute(k, v === true ? '' : v);
  }
  for (const c of con.flat()) if (c != null && c !== false) e.append(c);
  return e;
};
const ma = (d) => d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0');
const tuMa = (k) => { const [y, m, d] = k.split('-').map(Number); return new Date(y, m - 1, d); };
const dep = (k) => { const d = tuMa(k); return THU_DAI[d.getDay()] + ', ' + d.getDate() + '/' + (d.getMonth() + 1) + '/' + d.getFullYear(); };
let henBao;
const bao = (chu, loi) => {
  const b = $('adBao'); b.textContent = chu; b.className = 'ad-bao hien' + (loi ? ' loi' : '');
  clearTimeout(henBao); henBao = setTimeout(() => b.classList.remove('hien'), 3500);
};
const hien = (id) => ['chuaCauHinh', 'dangNhap', 'khongQuyen', 'bang'].forEach((x) => ($(x).hidden = x !== id));

if (!C.projectId || !C.apiKey) hien('chuaCauHinh');
else chay().catch((e) => { hien('dangNhap'); bao('Không tải được Firebase: ' + e.message, true); });

async function chay() {
  const [{ initializeApp }, A, F] = await Promise.all([
    import(SDK + 'firebase-app.js'), import(SDK + 'firebase-auth.js'), import(SDK + 'firebase-firestore.js'),
  ]);
  const app = initializeApp(C);
  const auth = A.getAuth(app);
  const db = F.getFirestore(app);
  const refLich = F.doc(db, 'cong_khai', 'lich');
  const refVideo = F.doc(db, 'cong_khai', 'video');
  let huy = [];

  /* ---------- đăng nhập ---------- */
  $('formDN').addEventListener('submit', async (ev) => {
    ev.preventDefault();
    const f = ev.target;
    $('baoDN').textContent = 'Đang đăng nhập…';
    try {
      await A.signInWithEmailAndPassword(auth, f.email.value.trim(), f.mk.value);
      f.mk.value = '';
      $('baoDN').textContent = '';
    } catch (e) {
      $('baoDN').textContent = /invalid-credential|wrong-password|user-not-found/.test(e.code) ? 'Sai email hoặc mật khẩu.'
        : /too-many-requests/.test(e.code) ? 'Thử sai nhiều lần, đợi vài phút rồi thử lại.' : 'Lỗi: ' + e.code;
    }
  });
  $('quenMk').onclick = async () => {
    const email = $('formDN').email.value.trim();
    if (!email) { $('baoDN').textContent = 'Nhập email trước rồi bấm "Quên mật khẩu".'; return; }
    try { await A.sendPasswordResetEmail(auth, email); $('baoDN').textContent = 'Đã gửi thư đặt lại mật khẩu (nếu email có tài khoản).'; }
    catch (e) { $('baoDN').textContent = 'Lỗi: ' + e.code; }
  };
  $('adThoat').onclick = () => A.signOut(auth);

  A.onAuthStateChanged(auth, async (u) => {
    huy.forEach((f) => f()); huy = [];
    $('adEmail').textContent = u ? u.email : '';
    $('adThoat').hidden = !u;
    if (!u) { hien('dangNhap'); return; }
    let laAdmin = false;
    try { laAdmin = (await F.getDoc(F.doc(db, 'quan_tri', u.uid))).exists(); } catch (e) { /* không có quyền đọc = không phải admin */ }
    if (!laAdmin) { $('adUid').textContent = u.uid; hien('khongQuyen'); return; }
    hien('bang');
    batDau();
    const dang = document.querySelector('.ad-tab button.dang');
    if (dang && dang.dataset.tab === 'web') moWeb();
  });

  /* ---------- tab ---------- */
  document.querySelectorAll('.ad-tab button').forEach((b) => (b.onclick = () => {
    document.querySelectorAll('.ad-tab button').forEach((x) => x.classList.toggle('dang', x === b));
    ['web', 'yc', 'lich', 'video', 'bo', 'le'].forEach((t) => ($('tab-' + t).hidden = t !== b.dataset.tab));
    const anh = b.dataset.tab === 'bo' || b.dataset.tab === 'le';
    $('ghKhung').hidden = !anh && b.dataset.tab !== 'web';
    document.body.classList.toggle('ad-rong', b.dataset.tab === 'web');
    if (anh) moAnh(b.dataset.tab);
    if (b.dataset.tab === 'web') moWeb();
  }));

  /* ---------- ảnh (bộ ảnh cưới, ảnh của trang): admin-anh.js, chỉ tải khi mở tab ---------- */
  let modAnh = null;
  let modAnhGoc = null;
  const napAnh = () => {
    if (!modAnhGoc) modAnhGoc = import('/admin-anh.js?v=' + ((window.LOOP_GH || {}).v || ''));
    if (!modAnh) modAnh = modAnhGoc.then((m) => m.batDau({ db, F, bao, el, $, auth }));
    return modAnh;
  };
  async function moAnh(tab) {
    try { (await napAnh()).mo(tab); } catch (e) { modAnh = modAnhGoc = null; bao('Không mở được mục ảnh: ' + e.message, true); }
  }

  /* ---------- sửa trang web: admin-web.js ---------- */
  let modWeb = null;
  async function moWeb() {
    try {
      await napAnh();
      const goc = await modAnhGoc;
      if (!modWeb) modWeb = import('/admin-web.js?v=' + ((window.LOOP_GH || {}).vw || '')).then((m) => m.batDau({ dv: goc.dv, bao, el, $ }));
      (await modWeb).mo();
    } catch (e) { modWeb = null; bao('Không mở được trình sửa trang: ' + e.message, true); }
  }

  /* ---------- dữ liệu ---------- */
  let L = { da_dat: [], uu_dai: { giam: '', qua: '' }, ngay_thuong: [1, 2, 3, 4], rieng: {} };
  let YC = [], VD = [];

  function batDau() {
    huy.push(F.onSnapshot(refLich, (s) => {
      if (!s.exists()) { F.setDoc(refLich, L).catch((e) => bao('Không tạo được dữ liệu lịch: ' + e.code, true)); return; }
      L = Object.assign({ da_dat: [], uu_dai: { giam: '', qua: '' }, ngay_thuong: [1, 2, 3, 4], rieng: {} }, s.data());
      veLich(); veUuDai(); if (ngayChon) chonNgay(ngayChon); veYc();
    }, (e) => bao('Lỗi đọc lịch: ' + e.code, true)));
    huy.push(F.onSnapshot(F.query(F.collection(db, 'yeu_cau'), F.orderBy('tao_luc', 'desc')), (s) => {
      YC = s.docs.map((d) => ({ id: d.id, ...d.data() }));
      veYc();
    }, (e) => bao('Lỗi đọc yêu cầu: ' + e.code, true)));
    huy.push(F.onSnapshot(refVideo, (s) => { VD = (s.exists() && s.data().ds) || []; veVideo(); }, (e) => bao('Lỗi đọc video: ' + e.code, true)));
  }
  const ghi = async (viec, xong) => { try { await viec(); if (xong) bao(xong); } catch (e) { bao('Không lưu được: ' + (e.code || e.message), true); } };

  /* ---------- yêu cầu đặt lịch ---------- */
  $('locYc').onchange = () => veYc();
  const TT = { cho: 'Chờ duyệt', duyet: 'Đã duyệt', tu_choi: 'Từ chối' };
  function veYc() {
    const loc = $('locYc').value, o = $('dsYc');
    const cho = YC.filter((y) => y.trang_thai === 'cho').length;
    $('demYc').textContent = cho ? String(cho) : '';
    const ds = YC.filter((y) => !loc || y.trang_thai === loc);
    o.replaceChildren(...(ds.length ? ds.map((y) => {
      const kin = (L.da_dat || []).includes(y.ngay);
      const tao = y.tao_luc && y.tao_luc.toDate ? y.tao_luc.toDate().toLocaleString('vi-VN') : '';
      const dt = String(y.dt || '');
      return el('article', { class: 'yc ' + (y.trang_thai || '') },
        el('div', { class: 'yc-dau' },
          el('strong', { text: y.ngay ? dep(y.ngay) : '(không có ngày)' }),
          el('span', { class: 'nhan ' + (y.trang_thai || ''), text: TT[y.trang_thai] || y.trang_thai || '' }),
          kin && y.trang_thai !== 'duyet' ? el('span', { class: 'nhan kin', text: 'Ngày đã kín lịch' }) : null),
        el('p', {}, el('b', { text: y.ten || '' }), ' · ', el('a', { href: 'tel:' + dt, text: dt }), ' · ',
          el('a', { href: 'https://zalo.me/' + dt.replace(/^\+84/, '0'), target: '_blank', rel: 'noopener', text: 'Zalo' })),
        el('p', { class: 'yc-phu', text: [y.goi && 'Gói: ' + y.goi, y.chi_nhanh && 'Chi nhánh: ' + y.chi_nhanh, tao && 'Gửi lúc ' + tao].filter(Boolean).join(' · ') }),
        y.ghi ? el('p', { class: 'yc-ghi', text: y.ghi }) : null,
        el('div', { class: 'yc-nut' },
          y.trang_thai !== 'duyet' ? el('button', { class: 'ad-nut', onclick: () => duyet(y, kin), text: 'Duyệt (giữ ngày)' }) : null,
          y.trang_thai === 'cho' ? el('button', { class: 'ad-nut phu', onclick: () => ghi(() => F.updateDoc(F.doc(db, 'yeu_cau', y.id), { trang_thai: 'tu_choi' }), 'Đã từ chối'), text: 'Từ chối' }) : null,
          y.trang_thai === 'duyet' ? el('button', { class: 'ad-nut phu', onclick: () => boDuyet(y), text: 'Huỷ duyệt' }) : null,
          el('button', { class: 'ad-nut xoa', onclick: () => xoaYc(y), text: 'Xoá' })));
    }) : [el('p', { class: 'trong', text: 'Không có yêu cầu nào.' })]));
  }
  function duyet(y, kin) {
    if (kin && !confirm(dep(y.ngay) + ' đã kín lịch. Vẫn duyệt thêm yêu cầu này?')) return;
    ghi(async () => {
      const lo = F.writeBatch(db);
      lo.update(F.doc(db, 'yeu_cau', y.id), { trang_thai: 'duyet' });
      lo.update(refLich, { da_dat: F.arrayUnion(y.ngay) });
      await lo.commit();
    }, 'Đã duyệt: ' + dep(y.ngay) + ' hiện "đã kín lịch" trên web');
  }
  function boDuyet(y) {
    const khac = YC.some((x) => x.id !== y.id && x.ngay === y.ngay && x.trang_thai === 'duyet');
    if (!confirm('Huỷ duyệt yêu cầu của ' + (y.ten || '') + '?' + (khac ? '' : ' Ngày ' + dep(y.ngay) + ' sẽ trống lại trên web.'))) return;
    ghi(async () => {
      const lo = F.writeBatch(db);
      lo.update(F.doc(db, 'yeu_cau', y.id), { trang_thai: 'cho' });
      if (!khac) lo.update(refLich, { da_dat: F.arrayRemove(y.ngay) });
      await lo.commit();
    }, 'Đã huỷ duyệt');
  }
  function xoaYc(y) {
    if (!confirm('Xoá hẳn yêu cầu của ' + (y.ten || '') + ' (' + (y.ngay || '') + ')? Không khôi phục được. Lịch đã kín (nếu có) giữ nguyên.')) return;
    ghi(() => F.deleteDoc(F.doc(db, 'yeu_cau', y.id)), 'Đã xoá yêu cầu');
  }

  /* ---------- lịch: bấm ngày để bật / tắt kín lịch + ưu đãi riêng ---------- */
  const homNay = new Date(); homNay.setHours(0, 0, 0, 0);
  let thang = new Date(homNay.getFullYear(), homNay.getMonth(), 1), ngayChon = null;
  $('adLui').onclick = () => { thang = new Date(thang.getFullYear(), thang.getMonth() - 1, 1); veLich(); };
  $('adToi').onclick = () => { thang = new Date(thang.getFullYear(), thang.getMonth() + 1, 1); veLich(); };
  function veLich() {
    $('adThang').textContent = 'Tháng ' + (thang.getMonth() + 1) + ' / ' + thang.getFullYear();
    const o = $('adNgay'), con = [];
    for (let i = 0; i < (thang.getDay() + 6) % 7; i++) con.push(el('span'));
    const so = new Date(thang.getFullYear(), thang.getMonth() + 1, 0).getDate();
    for (let n = 1; n <= so; n++) {
      const d = new Date(thang.getFullYear(), thang.getMonth(), n), k = ma(d);
      const kin = (L.da_dat || []).includes(k), r = (L.rieng || {})[k], thuong = (L.ngay_thuong || []).includes(d.getDay());
      const cho = YC.filter((y) => y.ngay === k && y.trang_thai === 'cho').length;
      con.push(el('button', { type: 'button', class: [kin && 'kin', r && 'rieng', thuong && 'thuong', d < homNay && 'qua-khu', k === ngayChon && 'chon'].filter(Boolean).join(' '), onclick: () => chonNgay(k) },
        el('b', { text: String(n) }),
        kin ? el('small', { text: 'Kín lịch' }) : null,
        r ? el('small', { text: 'Ưu đãi riêng' }) : null,
        cho ? el('small', { class: 'cho', text: cho + ' yêu cầu' }) : null));
    }
    o.replaceChildren(...con);
  }
  function chonNgay(k) {
    ngayChon = k; veLich();
    $('adNgayChon').textContent = dep(k);
    $('adNgayForm').hidden = false;
    $('adKin').checked = (L.da_dat || []).includes(k);
    const r = (L.rieng || {})[k] || {};
    $('adGiamR').value = r.giam || ''; $('adQuaR').value = r.qua || '';
    const yc = YC.filter((y) => y.ngay === k);
    $('adNgayYc').textContent = yc.length ? yc.length + ' yêu cầu cho ngày này: ' + yc.map((y) => (y.ten || '') + ' (' + (TT[y.trang_thai] || '') + ')').join(', ') : '';
  }
  $('adLuuNgay').onclick = () => {
    const k = ngayChon; if (!k) return;
    const giam = $('adGiamR').value.trim().slice(0, 60), qua = $('adQuaR').value.trim().slice(0, 60);
    ghi(() => F.updateDoc(refLich,
      'da_dat', $('adKin').checked ? F.arrayUnion(k) : F.arrayRemove(k),
      new F.FieldPath('rieng', k), giam || qua ? { giam, qua } : F.deleteField()), 'Đã lưu ' + dep(k));
  };

  /* ---------- ưu đãi ngày thường ---------- */
  $('adThu').replaceChildren(...[1, 2, 3, 4, 5, 6, 0].map((t) => el('label', {}, el('input', { type: 'checkbox', value: String(t) }), ' ' + THU[t])));
  function veUuDai() {
    $('adThu').querySelectorAll('input').forEach((c) => (c.checked = (L.ngay_thuong || []).includes(+c.value)));
    if (document.activeElement !== $('adGiam')) $('adGiam').value = (L.uu_dai || {}).giam || '';
    if (document.activeElement !== $('adQua')) $('adQua').value = (L.uu_dai || {}).qua || '';
  }
  $('adLuuUu').onclick = () => {
    const thu = [...$('adThu').querySelectorAll('input:checked')].map((c) => +c.value).sort();
    ghi(() => F.updateDoc(refLich, { ngay_thuong: thu, uu_dai: { giam: $('adGiam').value.trim().slice(0, 60), qua: $('adQua').value.trim().slice(0, 60) } }), 'Đã lưu ưu đãi ngày thường');
  };

  /* ---------- video ---------- */
  const luuVideo = (ds, xong) => ghi(() => F.setDoc(refVideo, { ds }), xong);
  $('formVd').addEventListener('submit', (ev) => {
    ev.preventDefault();
    const f = ev.target, url = f.url.value.trim();
    if (!/^https:\/\/([\w-]+\.)*(tiktok\.com|facebook\.com|fb\.watch|youtube\.com|youtu\.be)\//.test(url)) { bao('Link cần là video TikTok, Facebook hoặc YouTube (bắt đầu bằng https://).', true); return; }
    luuVideo([{ url, ten: f.ten.value.trim().slice(0, 100) }, ...VD], 'Đã thêm video (hiện đầu tiên ở trang Sản phẩm)');
    f.reset();
  });
  function veVideo() {
    const o = $('dsVd');
    o.replaceChildren(...(VD.length ? VD.map((v, i) => el('li', {},
      el('div', {}, el('b', { text: v.ten || '(chưa đặt tên)' }), el('br'), el('a', { href: v.url, target: '_blank', rel: 'noopener', text: v.url })),
      el('div', { class: 'yc-nut' },
        el('button', { class: 'ad-nut phu', disabled: i === 0, 'aria-label': 'Lên trên', onclick: () => { const d = [...VD]; [d[i - 1], d[i]] = [d[i], d[i - 1]]; luuVideo(d); }, text: '↑' }),
        el('button', { class: 'ad-nut phu', disabled: i === VD.length - 1, 'aria-label': 'Xuống dưới', onclick: () => { const d = [...VD]; [d[i + 1], d[i]] = [d[i], d[i + 1]]; luuVideo(d); }, text: '↓' }),
        el('button', { class: 'ad-nut xoa', onclick: () => { if (confirm('Xoá video "' + (v.ten || v.url) + '" khỏi trang Sản phẩm?')) luuVideo(VD.filter((_, j) => j !== i), 'Đã xoá video'); }, text: 'Xoá' }))))
      : [el('li', { class: 'trong', text: 'Chưa có video. Dán link video TikTok / Facebook / YouTube ở trên để thêm.' })]));
  }
}
