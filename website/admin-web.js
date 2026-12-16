/* SỬA TRANG WEB TRỰC TIẾP trong /admin/ (tab "Sửa trang web"): trang web thật hiện trong khung, admin bấm vào chữ để sửa,
   thêm / xoá mục (thẻ dịch vụ, gói giá, dòng danh sách), thay ảnh, sửa tiêu đề Google, liên hệ.
   Bấm "Lưu" là MỘT commit lên GitHub (dùng mã GitHub + hàm ghi của admin-anh.js), GitHub dựng lại web sau 2–3 phút.
   Chữ ở đâu thì ghi về đó (xay.py gắn sẵn các thuộc tính):
   - data-s="<tệp>-<số>"  chữ trong nguon/<tệp>.html (tìm lại đúng thẻ theo mã, thay phần bên trong thẻ)
   - data-l="<tệp>-<số>"  mục lặp lại trong nguon/<tệp>.html: nhân bản (mã mới cho mọi thẻ con) / xoá
   - data-a="<tệp>-a<số>" một vị trí ảnh trong nguon/<tệp>.html (banner: "banner-<trang>"): xoá / hiện lại qua nguon/anh-an.json
   - data-jh="tệp|đường"  chữ có định dạng trong tệp JSON (nguon/trang.json); data-thay="{bien}=giá trị" đổi ngược số đã điền
   - data-j="tệp|đường"   chữ thuần trong tệp JSON (bộ ảnh cưới, phong cách); "bai#2" = đoạn thứ 2 của trường "bai" (cách bằng dòng trống)
   Chữ admin gõ đi qua bộ lọc: chỉ giữ b / i / em / strong / small / br / span / a (href) / u / sup / sub, nên không chèn được mã. */
let D;                          // { dv (admin-anh.js), bao, el, $ }
let el;
const W = window.LOOP_WEB || { trang: [], bien: {} };
const CHO_PHEP = new Set(['B', 'STRONG', 'I', 'EM', 'SMALL', 'BR', 'SPAN', 'A', 'U', 'SUP', 'SUB', 'S', 'MARK']);
const THUOC_TINH = { A: ['href', 'target', 'rel', 'class'], SPAN: ['class'], I: ['class'], B: ['class'] };
const CHUA = (x) => x.matches('[data-s],[data-j],[data-jh]');

let ops = [];                   // thay đổi chưa lưu
let khung, frame, doc, cheDo = 'sua', dangSua = null, thanhMuc = null, thanhAnh = null, slugHien = '';
const anhMoi = new Map();       // mã ảnh của trang -> ảnh vừa thay (xem trước trong khung cho tới khi web dựng xong)

export function batDau(ctx) {
  D = ctx; el = ctx.el;
  window.addEventListener('beforeunload', (ev) => { if (ops.length) { ev.preventDefault(); ev.returnValue = ''; } });
  return { mo };
}

/* ---------- khung ---------- */
async function mo() {
  document.body.classList.add('ad-rong');
  khung = D.$('tab-web');
  const san = await D.dv.san();                  // mỗi lần mở tab: admin-anh.js biết đang ở tab nào (khoá / mở nút đúng tab khi lưu)
  if (frame) { if (san && doc && doc.body) boAnhAn(); demLai(); return; }      // có thể vừa xoá ảnh ở tab khác
  if (!san) { khung.replaceChildren(el('p', { class: 'trong', text: 'Cần kết nối GitHub (ô phía trên) để lưu thay đổi lên web.' })); return; }
  const chon = el('select', { class: 'web-trang', 'aria-label': 'Trang', onchange: () => den(chon.value) },
    W.trang.map((t) => el('option', { value: t.slug, text: (t.slug ? '/' + t.slug + '/' : 'Trang chủ') + ' · ' + t.ten })));
  const nutLuu = el('button', { type: 'button', class: 'ad-nut', id: 'webLuu', onclick: luu, disabled: true, text: 'Lưu lên web' });
  const nutBo = el('button', { type: 'button', class: 'ad-nut phu', id: 'webBo', onclick: boHet, disabled: true, text: 'Bỏ thay đổi' });
  const cd = el('div', { class: 'web-che-do', role: 'group', 'aria-label': 'Chế độ' },
    el('button', { type: 'button', class: 'dang', 'data-c': 'sua', onclick: () => doiCheDo('sua'), text: 'Sửa' }),
    el('button', { type: 'button', 'data-c': 'xem', onclick: () => doiCheDo('xem'), text: 'Xem (bấm link được)' }));
  const may = el('div', { class: 'web-che-do', role: 'group', 'aria-label': 'Màn hình' },
    el('button', { type: 'button', class: 'dang', 'data-m': '', onclick: (ev) => doiMay(ev, ''), text: 'Máy tính' }),
    el('button', { type: 'button', 'data-m': 'dt', onclick: (ev) => doiMay(ev, 'dt'), text: 'Điện thoại' }));
  frame = el('iframe', { class: 'web-frame', title: 'Trang web (chế độ sửa)' });
  frame.addEventListener('load', napTrang);
  khung.replaceChildren(
    el('div', { class: 'web-thanh' }, chon, cd, may,
      el('button', { type: 'button', class: 'ad-nut phu', onclick: suaSeo, text: 'Tiêu đề Google' }),
      el('button', { type: 'button', class: 'ad-nut phu', onclick: suaLienHe, text: 'Liên hệ & chi nhánh' }),
      el('button', { type: 'button', class: 'ad-nut phu', id: 'webAn', title: 'Xem và hiện lại những ảnh đã xoá khỏi trang', onclick: hienLaiAnh, text: 'Ảnh đã xoá' }),
      el('span', { class: 'web-dem', id: 'webDem' }), nutBo, nutLuu),
    el('p', { class: 'ad-ghi web-huong-dan', text: 'Bấm vào chữ để sửa (Enter: xong, Shift+Enter: xuống dòng, Esc: huỷ). Rê chuột lên một mục để thêm (＋) hoặc xoá cả mục (✕ Xoá mục), lên thẻ bộ ảnh ở trang Sản phẩm để đổi thứ tự hoặc phong cách, lên ảnh của một phong cách để chọn ảnh khác; trang của từng bộ ảnh có mục Phim cưới để tải video từ máy lên; lên ảnh để thay, chọn tâm hoặc xoá ảnh (xoá nhầm thì bấm "Ảnh đã xoá" để hiện lại); ảnh của bộ ảnh cưới còn thêm ảnh, làm bìa (ảnh lưu ngay). Sửa xong bấm "Lưu lên web": web cập nhật sau khoảng 2–3 phút. Chữ đổi màu xanh là đã sửa, chưa lưu.' }),
    el('div', { class: 'web-khung' }, frame));
  demLai();
  den('');
}

function den(slug) {
  slugHien = slug;
  const s = D.$('tab-web').querySelector('.web-trang'); if (s) s.value = slug;
  frame.src = '/' + (slug ? slug + '/' : '') + '?chu-de=mau';      // bộ ảnh mẫu: ảnh trong khung là đúng tệp anh/... sẽ thay
}

function doiCheDo(c) {
  cheDo = c;
  khung.querySelectorAll('[data-c]').forEach((b) => b.classList.toggle('dang', b.dataset.c === c));
  if (doc) { ketThucSua(true); doc.body.classList.toggle('sua-bat', c === 'sua'); veOPc(); anThanh(); }
}
const veOPc = () => { if (cheDo === 'sua') doc.querySelectorAll('.pc-anh img.hien').forEach((i) => i.classList.remove('hien')); };   // ô phong cách đang đổi ảnh: về lại ảnh đại diện khi sửa
function doiMay(ev, m) {
  khung.querySelectorAll('[data-m]').forEach((b) => b.classList.toggle('dang', b.dataset.m === m));
  frame.classList.toggle('dt', m === 'dt');
  setTimeout(datBia, 350);                       // chờ khung co giãn xong
}
/* ảnh bìa trang chủ theo hướng màn hình của khung: dọc dùng ảnh dọc (data-dt-o), ngang dùng ảnh ngang (data-o), như web thật */
function datBia() {
  const w = doc && doc.defaultView;
  if (!w || !w.CHU_DE || !w.CHU_DE.duong) return;
  anThanh();
  doc.querySelectorAll('#bia img[data-dt-o]').forEach((i) => {
    i._ma = null;
    i.src = w.CHU_DE.duong(i.getAttribute(w.innerHeight > w.innerWidth ? 'data-dt-o' : 'data-o'));
    if (w.LOOP_TAM) w.LOOP_TAM(i, i.src);
  });
  veAnhMoi();
}

const demLai = () => {
  const n = ops.length;
  D.$('webDem').textContent = n ? n + ' thay đổi chưa lưu' : '';
  D.$('webLuu').disabled = D.$('webBo').disabled = !n;
  const an = D.dv.anhAn().length;
  D.$('webAn').textContent = 'Ảnh đã xoá' + (an ? ' (' + an + ')' : '');
};

/* ---------- gắn chế độ sửa vào trang trong khung ---------- */
function napTrang() {
  try { doc = frame.contentDocument; } catch (e) { doc = null; }
  if (!doc || !doc.body) return;
  const p = frame.contentWindow.location.pathname.replace(/^\/|\/$/g, '');
  slugHien = p; const s = khung.querySelector('.web-trang'); if (s && [...s.options].some((o) => o.value === p)) s.value = p;
  dangSua = null;
  const st = doc.createElement('style');
  st.textContent = `
    @view-transition { navigation: none; }       /* khung sửa: chuyển trang ngay, không chờ hiệu ứng */
    .hien-dan { opacity: 1 !important; transform: none !important; transition: none !important; }
    body.sua-bat [data-s], body.sua-bat [data-j], body.sua-bat [data-jh] { cursor: text; outline: 1px dashed transparent; outline-offset: 4px; }
    body.sua-bat [data-s]:hover, body.sua-bat [data-j]:hover, body.sua-bat [data-jh]:hover { outline-color: #C8452E; }
    .sua-dang { outline: 2px solid #C8452E !important; outline-offset: 4px; }
    .sua-doi { outline: 2px solid #2E7D32 !important; outline-offset: 4px; }
    .sua-xoa { opacity: .25 !important; outline: 2px dashed #C8452E !important; pointer-events: none; }
    .sua-thanh { position: absolute; z-index: 99999; display: flex; flex-wrap: wrap; max-width: calc(100vw - 8px); gap: 4px; font: 600 13px/1 system-ui, sans-serif; }
    .sua-thanh button { padding: 7px 10px; border: 0; border-radius: 3px; background: #1d1d1d; color: #fff; cursor: pointer; box-shadow: 0 2px 8px rgba(0,0,0,.35); font: inherit; }
    .sua-thanh button:hover { background: #C8452E; }
    .sua-thanh[hidden] { display: none; }
    .sua-bang { position: fixed; z-index: 99999; display: flex; gap: 2px; padding: 4px; background: #1d1d1d; border-radius: 4px; box-shadow: 0 4px 14px rgba(0,0,0,.35); }
    .sua-bang button { min-width: 32px; padding: 6px 9px; border: 0; background: none; color: #fff; cursor: pointer; font: 600 14px/1 system-ui, sans-serif; }
    .sua-bang button:hover { background: #444; }
  `;
  doc.head.append(st);
  ganPhim();
  const bia = doc.querySelector('#bia'); if (bia) bia._tat = [...bia.querySelectorAll('figure')];      // thứ tự gốc, khớp với các nút chấm
  boAnhAn();
  veAnhMoi();
  veOPc();
  doc.querySelectorAll('.hien-dan').forEach((x) => x.classList.add('thay'));
  doc.body.classList.toggle('sua-bat', cheDo === 'sua');
  // đánh dấu lại phần đã sửa / đã xoá trên trang này (thay đổi chưa lưu vẫn giữ khi chuyển trang)
  for (const o of ops) {
    if (o.loai === 'chu' || o.loai === 'jchu') { const x = timTrongTrang(o); if (x) { x.innerHTML = o.html; x.classList.add('sua-doi'); } }
    if (o.loai === 'xoa') { const x = timTrongTrang(o); if (x) x.classList.add('sua-xoa'); }
  }
  thanhMuc = doc.createElement('div'); thanhMuc.className = 'sua-thanh'; thanhMuc.hidden = true;
  thanhAnh = doc.createElement('div'); thanhAnh.className = 'sua-thanh'; thanhAnh.hidden = true;
  doc.body.append(thanhMuc, thanhAnh);
  doc.addEventListener('click', bam, true);
  doc.addEventListener('submit', (ev) => { if (cheDo === 'sua') ev.preventDefault(); }, true);
  doc.addEventListener('mouseover', re, true);
  doc.addEventListener('mousemove', (ev) => { if (thanhAnh.hidden && thanhMuc.hidden) re(ev); }, true);   // cuộn trang làm ẩn thanh nút: rê tiếp thì hiện lại
  doc.addEventListener('keydown', phim, true);
  doc.addEventListener('paste', dan, true);
  doc.defaultView.addEventListener('scroll', anThanh, { passive: true });
}

function timTrongTrang(o) {
  const sel = o.loai === 'chu' ? `[data-s="${o.id}"]` : o.loai === 'xoa' ? `[data-l="${o.id}"]`
    : `[${o.kieu}="${o.tep}|${o.duong}"]`;
  return doc.querySelector(sel);
}

function anThanh() { if (thanhMuc) thanhMuc.hidden = true; if (thanhAnh) thanhAnh.hidden = true; }

function datThanh(t, muc, ben) {               // đặt thanh nút ở góc trên (phải / trái) của phần tử
  const r = muc.getBoundingClientRect(), w = doc.defaultView;
  t.hidden = false;
  t.style.left = '0';                            // đo bề ngang thật, không bị mép phải ép lại
  const tw = t.offsetWidth, rong = doc.documentElement.clientWidth;
  const che = Math.max(0, khung.querySelector('.web-thanh').getBoundingClientRect().bottom - frame.getBoundingClientRect().top);   // thanh công cụ admin đè lên mép trên khung
  t.style.top = Math.max(w.scrollY + che + 4, r.top + w.scrollY - (ben === 'trai' ? -6 : 30)) + 'px';
  t.style.left = Math.max(4, Math.min(ben === 'trai' ? r.left + 6 : r.right - tw, rong - tw - 4)) + w.scrollX + 'px';
  if (t === thanhAnh && !thanhMuc.hidden) {      // màn hình hẹp: hai thanh trùng chỗ thì thanh ảnh xuống dưới
    const a = t.getBoundingClientRect(), m = thanhMuc.getBoundingClientRect();
    if (a.left < m.right && a.right > m.left && a.top < m.bottom && a.bottom > m.top) t.style.top = m.bottom + w.scrollY + 4 + 'px';
  }
}

function nut(chu, title, f) {
  const b = doc.createElement('button'); b.type = 'button'; b.textContent = chu; b.title = title;
  b.addEventListener('click', (ev) => { ev.preventDefault(); ev.stopPropagation(); f(); });
  return b;
}

/* rê chuột: thanh ＋ ✕ cho mục lặp lại, nút "Thay ảnh" cho ảnh */
function re(ev) {
  if (cheDo !== 'sua' || ev.target.closest('.sua-thanh, .sua-bang')) return;
  const the = ev.target.closest('.dam-cuoi a[data-bo]');        // thẻ bộ ảnh cưới: đổi phong cách, ở trang Sản phẩm thì đổi cả thứ tự
  const muc = !the && ev.target.closest('[data-l]');
  if (the) {
    thanhMuc.replaceChildren(...(the.closest('#bo-anh') ? [nut('◀ Lên trước', 'Đưa bộ ảnh này lên trước một bậc', () => xepBo(the, -1)),
      nut('⇤ Lên đầu', 'Đưa bộ ảnh này lên đầu danh sách', () => xepBo(the, 'dau')), nut('Ra sau ▶', 'Đưa bộ ảnh này ra sau một bậc', () => xepBo(the, 1))] : []),
      nut('✦ Phong cách', 'Chọn phong cách của bộ ảnh (bộ ảnh hiện ở trang của phong cách được chọn)', async () => {
        anThanh();
        try { if (await D.dv.suaPhongCachBo(the.dataset.bo)) D.bao('Đã lưu phong cách. Web cập nhật sau khoảng 2–3 phút.'); } catch (e) { D.bao(e.message, true); }
      }));
    datThanh(thanhMuc, the, 'phai');
  } else if (muc && !muc.classList.contains('sua-xoa')) {
    thanhMuc.replaceChildren(nut('＋ Thêm', 'Thêm một mục giống mục này ngay sau nó', () => themMuc(muc)), nut('✕ Xoá mục', 'Xoá cả mục này (ảnh và chữ)', () => xoaMuc(muc)));
    datThanh(thanhMuc, muc, 'phai');
  } else if (!ev.target.closest('.sua-thanh')) thanhMuc.hidden = true;
  const img = anhTai(ev);
  if (img) veThanhAnh(img); else thanhAnh.hidden = true;
}

/* ảnh dưới con trỏ, kể cả ảnh nằm dưới lớp phủ (banner, khối Câu chuyện) hoặc chữ đè lên.
   Ảnh bìa trang chủ: các slide chồng lên nhau (slide ẩn chỉ trong suốt) nên phải lấy đúng slide đang hiện. */
function anhTai(ev) {
  const t = ev.target;
  if (!t.closest || t.closest('header, footer, .noi, dialog')) return null;
  const bia = t.closest('#bia');
  if (bia) return bia.querySelector('figure.hien img');
  const gan = t.closest('img') || (t.closest('figure, .o-anh, .anh, a[data-o]') || { querySelector: () => null }).querySelector('img');
  if (gan && maAnh(gan)) return gan;
  return doc.elementsFromPoint(ev.clientX, ev.clientY).find((x) => x.tagName === 'IMG' && maAnh(x)) || null;
}

function veThanhAnh(img) {
  const ma = maAnh(img);
  const pc = img.closest('[data-pc]:not(.dc)');   // ảnh của một phong cách: chọn, xếp, bỏ khỏi phong cách; không có nút xoá ảnh của bộ ảnh cưới
  if (ma && pc) {
    thanhAnh.replaceChildren(nut('✦ Ảnh phong cách', 'Đổi ảnh đại diện, thêm, xếp hoặc bỏ ảnh của phong cách này', () => anhPc(pc.dataset.pc)),
      nut('◎ Tâm', 'Chọn chỗ giữ lại khi web cắt ảnh (khuôn mặt)', () => anhBo(ma, 'tam', img)));
    datThanh(thanhAnh, img, 'trai');
  } else if (ma) {
    const bia = img.closest('#bia'), slide = bia ? [...bia.querySelectorAll('figure')] : [];
    const i = slide.indexOf(img.closest('figure'));
    const sang = (j) => { hienSlide(bia, slide[(j + slide.length) % slide.length]); veThanhAnh(bia.querySelector('figure.hien img')); };
    const chuyen = slide.length > 1 ? [nut('‹', 'Ảnh bìa trước', () => sang(i - 1)), nut(`Ảnh bìa ${i + 1}/${slide.length} ›`, 'Ảnh bìa kế tiếp', () => sang(i + 1))] : [];
    const cho = img.dataset.a;                   // vị trí ảnh của trang: xoá là bỏ ảnh ở đúng chỗ này, không đụng tệp ảnh / bộ ảnh
    const nutXoa = cho ? nut('✕ Xoá ảnh', 'Xoá ảnh này khỏi trang (hiện lại được)', () => xoaAnhTrang(img)) : '';
    if (ma.bo) {
      thanhAnh.replaceChildren(...chuyen,
        nut('Thay ảnh', 'Thay ảnh ' + ma.ten + ' của bộ ' + ma.bo, () => anhBo(ma, 'thay', img)),
        nut('＋ Thêm ảnh', 'Thêm ảnh vào bộ, ngay sau ảnh này', () => anhBo(ma, 'them', img)),
        nut('★ Bìa', 'Làm ảnh bìa của bộ (ảnh ngang)', () => anhBo(ma, 'bia', img)),
        nut('◎ Tâm', 'Chọn chỗ giữ lại khi web cắt ảnh (khuôn mặt)', () => anhBo(ma, 'tam', img)),
        nutXoa || nut('✕ Xoá ảnh', 'Xoá hẳn ảnh khỏi bộ ảnh cưới', () => anhBo(ma, 'xoa', img)));
    } else {
      thanhAnh.replaceChildren(...chuyen, nut('Thay ảnh', 'Thay ảnh ' + ma.ma, () => thayAnh(ma)),
        ma.ma.startsWith('logo') ? '' : nut('◎ Tâm', 'Chọn chỗ giữ lại khi web cắt ảnh (khuôn mặt)', async () => { anThanh(); try { await D.dv.tamAnhMa(ma.ma); } catch (e) { D.bao(e.message, true); } }), nutXoa);
    }
    datThanh(thanhAnh, bia || img, 'trai');        // ảnh bìa phóng to dần (tràn khung): đặt theo khung
  } else thanhAnh.hidden = true;
}

/* ảnh lẻ { ma } (anh/<mã>.jpg) | ảnh bộ ảnh cưới { bo, ten }. Xét theo ảnh ĐANG HIỆN (src), không theo vị trí (data-o):
   màn hình điện thoại hiện ảnh bìa dọc, web không dùng bộ ảnh mẫu thì vị trí đó hiện ảnh của một bộ ảnh cưới. */
function maAnh(img) {
  if (img.closest('header, footer, .noi')) return null;
  if (img._ma) return img._ma;                  // vừa thay: src là ảnh xem trước
  const s = (img.closest('picture') && img.currentSrc ? new URL(img.currentSrc, doc.baseURI).pathname : img.getAttribute('src') || '').split('?')[0];   // <picture>: ảnh ngang / dọc đang hiện
  let m = /^\/anh\/([\w-]+?)(?:-nho)?\.(?:jpg|png)$/.exec(s);
  if (m) return { ma: m[1] };
  m = /^\/anh\/chu-de\/([\w-]+)\/(\w+?)(?:-nho)?\.jpg$/.exec(s);
  return m ? { bo: m[1], ten: m[2] } : null;
}

function veAnhMoi() {                           // gắn ảnh vừa thay vào mọi chỗ dùng ảnh đó trên trang trong khung
  if (!anhMoi.size) return;
  doc.querySelectorAll('img').forEach((i) => {
    const ma = maAnh(i), url = ma && ma.ma && anhMoi.get(ma.ma);
    if (!url) return;
    i._ma = ma; i.removeAttribute('srcset'); i.style.objectPosition = ''; i.src = url;
  });
}

/* XOÁ ẢNH khỏi một vị trí của trang (nguon/anh-an.json): lưu ngay, hiện lại được bằng nút "Ảnh đã xoá" */
function hienSlide(bia, fig) {
  const i = (bia._tat || []).indexOf(fig), nutCham = bia.querySelectorAll('#dot button');
  if (i >= 0 && nutCham[i]) nutCham[i].onclick();
}
function boKhoiTrang(img) {                      // bỏ ảnh trong khung giống hệt cách xay.py bỏ khi dựng web
  const cha = img.parentElement, bia = img.closest('#bia'), cot = img.closest('.cot');
  const fig = bia && img.closest('figure');
  (['FIGURE', 'A', 'DIV'].includes(cha.tagName) && cha.children.length === 1 && !cha.textContent.trim() ? cha : img).remove();
  if (cot && !cot.children.length) cot.remove();
  if (fig) {
    const cham = bia.querySelectorAll('#dot button')[(bia._tat || []).indexOf(fig)];
    if (cham) cham.style.display = 'none';
    if (fig.classList.contains('hien')) hienSlide(bia, bia.querySelector('figure'));
  }
}
function boAnhAn() {                             // web chưa dựng xong: trang trong khung còn ảnh vừa xoá -> bỏ luôn cho khớp
  const an = new Set(D.dv.anhAn());
  if (!an.size) return;
  doc.querySelectorAll('img[data-a]').forEach((i) => {
    if (an.has(i.dataset.a) && !(i.closest('#bia') && doc.querySelectorAll('#bia figure').length < 2)) boKhoiTrang(i);
  });
}
async function xoaAnhTrang(img) {
  anThanh(); ketThucSua();
  const id = img.dataset.a;
  if (ops.some((o) => o.loai === 'them' && Object.values(o.doi).includes(id))) { D.bao('Mục này vừa thêm, chưa lưu: bấm "Lưu lên web" trước rồi xoá ảnh.', true); return; }
  if (img.closest('#bia') && doc.querySelectorAll('#bia figure').length < 2) { D.bao('Trang chủ cần ít nhất một ảnh bìa: hãy thay ảnh này thay vì xoá.', true); return; }
  try {
    if (await D.dv.xoaAnhCho(id, img.currentSrc || img.src, (maAnh(img) || {}).ma)) doc.querySelectorAll(`img[data-a="${id}"]`).forEach(boKhoiTrang);
  } catch (e) { D.bao(e.message, true); }
  finally { demLai(); }
}
async function hienLaiAnh() {
  anThanh(); ketThucSua();
  try {
    if (await D.dv.hienLaiAnh() && !ops.length) frame.contentWindow.location.reload();
  } catch (e) { D.bao(e.message, true); }
  finally { demLai(); }
}

/* ảnh của bộ ảnh cưới: thay / thêm / làm bìa / tâm ảnh / xoá, lưu ngay (một commit) */
async function anhBo(ma, loai, img) {
  anThanh(); ketThucSua();
  const viec = { loai, ten: ma.ten };
  if (loai === 'thay') { viec.file = await chonTep('image/jpeg,image/png,image/webp'); if (!viec.file) return; }
  if (loai === 'them') { viec.files = await chonTep('image/jpeg,image/png,image/webp', true); if (!viec.files.length) return; }
  try {
    const ok = await D.dv.suaAnhBo(ma.bo, viec);
    if (!ok) return;
    const o = img.closest('a[href*="/anh/chu-de/"], figure') || img;
    if (loai === 'thay') { img.src = URL.createObjectURL(viec.file); img.removeAttribute('srcset'); img.style.objectPosition = ''; img._ma = { bo: ma.bo, ten: ok.ten }; }
    if (loai === 'xoa') o.style.display = 'none';
    if (loai === 'them') D.bao('Đã thêm ' + viec.files.length + ' ảnh. Web cập nhật sau khoảng 2–3 phút (tải lại khung để thấy).');
  } catch (e) { D.bao(e.message, true); }
  finally { demLai(); }
}

/* ảnh của một phong cách: chọn trong hộp thoại (lưu ngay, một commit), rồi xem trước ảnh đại diện và ảnh đầu trang trong khung */
async function anhPc(id) {
  anThanh(); ketThucSua();
  try {
    const kq = await D.dv.suaAnhPc(id);
    if (!kq) return;
    const dat = (i, a) => { i._ma = { bo: a.bo, ten: a.ten }; i.removeAttribute('srcset'); i.style.objectPosition = ''; i.src = a.url; };
    doc.querySelectorAll(`.pc-o[data-pc="${id}"] .pc-anh img:first-child`).forEach((i) => dat(i, kq.dau));
    doc.querySelectorAll(`.pc-bia[data-pc="${id}"] picture`).forEach((p) => {
      p.querySelectorAll('source').forEach((x) => x.remove());
      dat(p.querySelector('img'), doc.defaultView.innerWidth > doc.defaultView.innerHeight ? kq.ngang : kq.dau);
    });
  } catch (e) { D.bao(e.message, true); }
  finally { demLai(); }
}

async function thayAnh(ma) {
  anThanh();
  const f = await chonTep(ma.ma.startsWith('logo') ? 'image/png' : 'image/jpeg,image/png,image/webp');
  if (!f) return;
  try {
    const url = await D.dv.thayAnhMa(ma.ma, f);  // null: huỷ hoặc không lưu được -> giữ ảnh cũ trong khung
    if (url) { anhMoi.set(ma.ma, url); veAnhMoi(); }
  } catch (e) { D.bao(e.message, true); }
  finally { demLai(); }
}
function chonTep(accept, nhieu) {             // -> File | [File] (nhieu); huỷ: null | []
  return new Promise((ok) => {
    const i = el('input', { type: 'file', accept, multiple: !!nhieu, hidden: true });
    i.addEventListener('change', () => { ok(nhieu ? [...i.files] : i.files[0] || null); i.remove(); });
    i.addEventListener('cancel', () => { ok(nhieu ? [] : null); i.remove(); });
    document.body.append(i);                     // phải nằm trong trang: Safari / iPhone bỏ qua ô chọn tệp rời
    i.click();
  });
}

/* ---------- sửa chữ ---------- */
function bam(ev) {
  if (cheDo !== 'sua') return;
  if (ev.target.closest('.sua-thanh, .sua-bang, .phim-trong')) return;      // .phim-trong: nút lớn "Tải video từ máy lên"
  const x = ev.target.closest('[data-s], [data-j], [data-jh]');
  if (ev.target.closest('a, button, label, summary, img') || x) { ev.preventDefault(); ev.stopPropagation(); }   // không mở link / hộp xem ảnh khi đang sửa
  if (!x || x.classList.contains('sua-xoa') || x.closest('.sua-xoa')) { if (dangSua && !ev.target.closest('.sua-dang')) ketThucSua(); return; }
  if (dangSua === x) return;
  ketThucSua();
  batDauSua(x);
}

function batDauSua(x) {
  dangSua = x;
  x.dataset.goc = x.innerHTML;
  x.dataset.chuan = x.hasAttribute('data-j') ? chuThuan(x) : loc(x);
  x.contentEditable = x.hasAttribute('data-j') ? 'plaintext-only' : 'true';
  if (x.contentEditable !== 'plaintext-only' && x.hasAttribute('data-j')) x.contentEditable = 'true';
  x.classList.add('sua-dang');
  x.focus();
  if (!x.hasAttribute('data-j')) hienBang(x);
}

function hienBang(x) {                          // B, I, link cho chữ có định dạng
  const b = doc.createElement('div'); b.className = 'sua-bang';
  const lenh = (chu, title, f) => { const n = doc.createElement('button'); n.type = 'button'; n.innerHTML = chu; n.title = title; n.addEventListener('mousedown', (ev) => { ev.preventDefault(); f(); }); return n; };
  b.append(lenh('<b>B</b>', 'Đậm', () => doc.execCommand('bold')), lenh('<i>I</i>', 'Nghiêng', () => doc.execCommand('italic')),
    lenh('Link', 'Sửa / thêm đường dẫn', () => suaLink(x)), lenh('✓', 'Xong', () => ketThucSua()));
  doc.body.append(b);
  const r = x.getBoundingClientRect();
  b.style.top = Math.max(4, r.top - 44) + 'px'; b.style.left = Math.max(4, r.left) + 'px';
  x._bang = b;
}

async function suaLink(x) {
  const sel = doc.getSelection();
  const a = sel.anchorNode && (sel.anchorNode.nodeType === 1 ? sel.anchorNode : sel.anchorNode.parentElement).closest('a');
  const coChon = sel.rangeCount && !sel.isCollapsed;
  const vung = coChon ? sel.getRangeAt(0).cloneRange() : null;
  const o = el('input', { type: 'text', value: a && x.contains(a) ? a.getAttribute('href') : '', placeholder: '/bang-gia/  hoặc  https://…' });
  const v = await D.dv.hoi([el('h3', { text: a ? 'Sửa đường dẫn' : 'Thêm đường dẫn' }),
    el('p', { class: 'ad-ghi', text: a ? 'Đường dẫn của chữ đang chọn. Để trống rồi bấm Lưu để bỏ link.' : 'Bôi đen chữ cần gắn link trước khi bấm "Link".' }), o],
  [['Lưu', () => o.value.trim()], ['Huỷ', undefined, 'phu']]);
  if (v === undefined) return;
  if (a && x.contains(a)) {
    if (!v) a.replaceWith(...a.childNodes); else { a.setAttribute('href', v); if (/^https?:/.test(v)) { a.target = '_blank'; a.rel = 'noopener'; } else { a.removeAttribute('target'); a.removeAttribute('rel'); } }
  } else if (v && vung) {
    sel.removeAllRanges(); sel.addRange(vung);
    doc.execCommand('createLink', false, v);
  }
  x.focus();
}

function phim(ev) {
  if (!dangSua || !dangSua.contains(ev.target)) return;
  if (ev.key === 'Escape') { ev.preventDefault(); dangSua.innerHTML = dangSua.dataset.goc; ketThucSua(true); }
  else if (ev.key === 'Enter' && (!ev.shiftKey || dangSua.hasAttribute('data-j'))) { ev.preventDefault(); ketThucSua(); }
  else if (ev.key === 'Enter') { ev.preventDefault(); doc.execCommand('insertLineBreak'); }
}
function dan(ev) {
  if (!dangSua || !dangSua.contains(ev.target)) return;
  ev.preventDefault();
  doc.execCommand('insertText', false, (ev.clipboardData.getData('text/plain') || '').replace(/\s*\n\s*/g, ' '));
}

function ketThucSua(boQua) {
  const x = dangSua;
  if (!x) return;
  dangSua = null;
  x.removeAttribute('contenteditable'); x.classList.remove('sua-dang');
  if (x._bang) { x._bang.remove(); x._bang = null; }
  if (boQua) return;
  const thuan = x.hasAttribute('data-j');
  const moi = thuan ? chuThuan(x) : loc(x);
  if (moi === x.dataset.chuan) { x.innerHTML = x.dataset.goc; return; }
  if (thuan) x.textContent = moi; else x.innerHTML = moi;
  ghiChu(x, moi);
  x.classList.add('sua-doi');
}

function ghiChu(x, moi) {
  let o;
  if (x.hasAttribute('data-s')) o = { loai: 'chu', id: x.dataset.s, tep: tepCua(x.dataset.s), html: moi, ghi: veToken(moi) };
  else {
    const kieu = x.hasAttribute('data-j') ? 'data-j' : 'data-jh';
    const [tep, duong] = x.getAttribute(kieu).split('|');
    let gia = moi;
    if (kieu === 'data-jh' && x.dataset.thay) for (const cap of x.dataset.thay.split(';')) { const [k, v] = cap.split('='); gia = gia.replace(v, k); }
    o = { loai: 'jchu', kieu, tep, duong, html: x.innerHTML, gia };
  }
  ops = ops.filter((c) => !(c.loai === o.loai && (o.id ? c.id === o.id : c.tep === o.tep && c.duong === o.duong)));
  ops.push(o);
  demLai();
}

const tepCua = (id) => 'nguon/' + id.replace(/-[^-]+$/, '') + '.html';
const veToken = (h) => Object.entries(W.bien).sort((a, b) => b[1].length - a[1].length).reduce((s, [k, v]) => (v ? s.split(v).join(k) : s), h);
const chuThuan = (x) => x.textContent.replace(/\s+/g, ' ').trim();       // textContent: không theo CSS (chữ HOA vẫn giữ chữ gốc)

/* chữ có định dạng -> HTML sạch (chỉ thẻ chữ được phép), viết như nguồn: & < > thành &amp; &lt; &gt; */
function loc(x) {
  const thoat = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  const ra = (n) => {
    let s = '';
    for (const c of n.childNodes) {
      if (c.nodeType === 3) s += thoat(c.nodeValue.replace(/ /g, ' '));
      else if (c.nodeType === 1) {
        if (c.classList && (c.classList.contains('sua-bang') || c.classList.contains('sua-thanh'))) continue;
        const t = c.tagName;
        if (t === 'DIV' || t === 'P') { s += (s ? '<br>' : '') + ra(c); continue; }
        if (!CHO_PHEP.has(t)) { s += ra(c); continue; }
        if (t === 'BR') { s += '<br>'; continue; }
        const tt = [...c.attributes].filter((a) => (THUOC_TINH[t] || []).includes(a.name) && !(a.name === 'href' && /^\s*javascript:/i.test(a.value)))
          .map((a) => ` ${a.name}="${a.value.replace(/&/g, '&amp;').replace(/"/g, '&quot;')}"`).join('');     // giữ thứ tự thuộc tính như nguồn
        const tag = t.toLowerCase(), con = ra(c);
        if (!con && t !== 'A') continue;
        s += `<${tag}${tt}>${con}</${tag}>`;
      }
    }
    return s;
  };
  return ra(x).replace(/([^\n ]) {2,}/g, '$1 ').replace(/(<br>)+$/, '').trim();   // giữ thụt đầu dòng như nguồn
}

/* ---------- thêm / xoá mục ---------- */
const ngauNhien = () => 'x' + Math.random().toString(36).slice(2, 7);

function themMuc(muc) {
  anThanh(); ketThucSua();
  const ban = muc.cloneNode(true);
  ban.classList.remove('sua-doi', 'sua-dang');
  ban.querySelectorAll('.sua-doi').forEach((x) => x.classList.remove('sua-doi'));
  const doi = {};
  for (const x of [ban, ...ban.querySelectorAll('[data-s], [data-l], [data-a]')]) {
    for (const a of ['s', 'l', 'a']) {
      const cu = x.dataset[a];
      if (!cu) continue;
      const moi = cu.replace(/-[^-]+$/, '') + '-' + ngauNhien();
      doi[cu] = moi; x.dataset[a] = moi;
    }
  }
  muc.after(ban);
  ops.push({ loai: 'them', tep: tepCua(muc.dataset.l), sau: muc.dataset.l, goc: Object.keys(doi).find((k) => doi[k] === ban.dataset.l), doi });
  ban.classList.add('sua-doi');
  demLai();
}

function xoaMuc(muc) {
  anThanh(); ketThucSua();
  const id = muc.dataset.l;
  const them = ops.find((o) => o.loai === 'them' && o.doi[o.goc] === id);
  if (them) { ops = ops.filter((o) => o !== them && !(o.loai === 'chu' && Object.values(them.doi).includes(o.id))); muc.remove(); }
  else { ops.push({ loai: 'xoa', id, tep: tepCua(id) }); muc.classList.add('sua-xoa'); }
  demLai();
}

/* PHIM CƯỚI của bộ ảnh (trang /san-pham/<mã>/): luôn hiện khối, video đã có thì hiện trình phát luôn;
   nút tải video từ máy lên / đổi / xoá (lưu ngay, một commit) */
function ganPhim() {
  const sec = doc.querySelector('.phim-cuoi[data-bo]');
  if (!sec) return;
  const khungP = sec.querySelector('.phim-khung');
  const bia = (sec.querySelector('.phim-bia img') || {}).src || '';
  const hien = (src) => {                       // trình phát ngay trong khung (tệp video), hoặc giữ ảnh bìa (link mạng xã hội)
    khungP.querySelectorAll('.phim-trong').forEach((x) => x.remove());
    if (!src) {
      const o = doc.createElement('div'); o.className = 'phim-trong';
      const b = nut('＋ Tải video từ máy lên', 'Chọn tệp video (.mp4) trong máy', () => taiLen()); b.className = 'phim-nut-lon';
      o.append(Object.assign(doc.createElement('b'), { textContent: 'Bộ ảnh này chưa có phim cưới' }), b,
        Object.assign(doc.createElement('span'), { textContent: 'Tệp .mp4, tối đa 70 MB (nên dưới 40 MB). Khách chỉ thấy mục này khi đã có video.' }));
      khungP.append(o); return;
    }
    if (/\.(mp4|webm)(\?|$)/i.test(src) || src.startsWith('blob:')) {
      const v = doc.createElement('video'); v.src = src; v.controls = true; v.playsInline = true; v.preload = 'metadata'; if (bia) v.poster = bia;
      khungP.replaceChildren(v); khungP.classList.add('dang-phat');
    }
  };
  const thanh = () => {
    sec.querySelectorAll('.sua-thanh.phim-sua').forEach((x) => x.remove());
    const t = doc.createElement('div'); t.className = 'sua-thanh phim-sua';
    const co = !!khungP.dataset.video;
    t.append(nut(co ? '⟳ Đổi video' : '＋ Tải video lên', 'Chọn tệp video (.mp4) trong máy', taiLen));
    if (co) t.append(nut('✕ Xoá video', 'Bỏ video khỏi bộ ảnh này', xoa));
    khungP.before(t);
  };
  const xong = (kq, src) => {
    if (kq === undefined) return;
    khungP.dataset.video = kq || '';
    if (!kq) { khungP.replaceChildren(); khungP.classList.remove('dang-phat'); }
    hien(kq ? src : ''); thanh();
    D.bao(kq ? 'Đã lưu phim cưới. Web cập nhật sau khoảng 2–3 phút.' : 'Đã xoá phim cưới của bộ ảnh.');
  };
  const taiLen = async () => {
    const f = await chonTep('video/mp4,video/webm,.mp4,.webm');
    if (!f) return;
    try { xong(await D.dv.suaVideoBo(sec.dataset.bo, { file: f }), URL.createObjectURL(f)); } catch (e) { D.bao(e.message, true); }
  };
  const xoa = async () => {
    try { xong(await D.dv.suaVideoBo(sec.dataset.bo, { xoa: true })); } catch (e) { D.bao(e.message, true); }
  };
  const st = doc.createElement('style');
  st.textContent = `.sua-thanh.phim-sua { position: static; justify-content: center; align-items: center; gap: 10px; margin: 34px 0 -16px; }
    .phim-trong { position: absolute; inset: 0; z-index: 3; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 16px; padding: 30px; background: rgba(0,0,0,.6); color: #fff; font: 400 15px/1.5 system-ui, sans-serif; text-align: center; }
    .phim-trong b { font-size: 22px; font-weight: 600; }
    .phim-khung:has(.phim-trong) .phim-phat, .phim-khung:has(.phim-trong) .phim-chu { display: none; }
    .phim-nut-lon { padding: 16px 30px; border: 0; border-radius: 4px; background: #C8452E; color: #fff; font: 700 18px/1 system-ui, sans-serif; cursor: pointer; box-shadow: 0 6px 20px rgba(0,0,0,.35); }
    .phim-nut-lon:hover { background: #a8361f; }`;
  doc.head.append(st);
  sec.hidden = false;
  hien(khungP.dataset.video);
  thanh();
}

/* thứ tự bộ ảnh cưới (nguon/thu-tu-bo-anh.json): lấy theo thứ tự thẻ trong mục Bộ ảnh cưới của trang Sản phẩm */
function xepBo(the, buoc) {
  anThanh(); ketThucSua();
  const cha = the.parentElement;
  if (buoc === 'dau') cha.prepend(the);
  else if (buoc < 0 && the.previousElementSibling) the.previousElementSibling.before(the);
  else if (buoc > 0 && the.nextElementSibling) the.nextElementSibling.after(the);
  the.classList.add('sua-doi');
  const ma = [...cha.querySelectorAll('a[data-bo]')].map((a) => a.dataset.bo);
  ops = ops.filter((o) => !(o.loai === 'jfn' && o.tep === 'nguon/thu-tu-bo-anh.json'));
  ops.push({ loai: 'jfn', tep: 'nguon/thu-tu-bo-anh.json', fn: (o) => { o.length = 0; o.push(...ma); } });
  demLai();
}

function boHet() {
  ops = []; demLai();
  frame.contentWindow.location.reload();
}

/* ---------- áp thay đổi vào mã nguồn ---------- */
function timThe(src, thuoc, id) {               // vị trí thẻ có thuoc="id": s (đầu thẻ mở), a (sau thẻ mở), b (trước thẻ đóng), e (sau thẻ đóng)
  const k = src.indexOf(`${thuoc}="${id}"`);
  if (k < 0) return null;
  const s = src.lastIndexOf('<', k);
  const tag = /^<([a-zA-Z0-9]+)/.exec(src.slice(s))[1];
  const a = src.indexOf('>', k) + 1;
  const re = new RegExp(`<(/?)${tag}\\b[^>]*>`, 'gi');
  re.lastIndex = a;
  let sau = 1, m;
  while ((m = re.exec(src))) {
    if (m[1]) { if (--sau === 0) return { s, a, b: m.index, e: m.index + m[0].length }; }
    else if (!m[0].endsWith('/>')) sau++;
  }
  return null;
}

function apMau(src, cac, canh) {                // nguon/*.html
  for (const o of cac.filter((o) => o.loai === 'them')) {
    const v = timThe(src, 'data-l', o.sau), g = timThe(src, 'data-l', o.goc);
    if (!v || !g) { canh.push(o); continue; }
    let doan = src.slice(g.s, g.e);
    for (const [cu, moi] of Object.entries(o.doi)) doan = doan.split(`data-s="${cu}"`).join(`data-s="${moi}"`).split(`data-l="${cu}"`).join(`data-l="${moi}"`).split(`data-a="${cu}"`).join(`data-a="${moi}"`);
    // ảnh trong bản nhân bản mà trang trong khung chưa có mã: gắn mã mới (không trùng ảnh gốc). Ảnh đã xoá thì giữ mã cũ: bản mới cũng không có ảnh, đúng như khung đang hiện
    const coMa = new Set(Object.values(o.doi)), an = new Set(D.dv.anhAn());
    doan = doan.replace(/data-a="([^"]+)"/g, (m, x) => (coMa.has(x) || an.has(x) ? m : `data-a="${x.replace(/-[^-]+$/, '')}-${ngauNhien()}"`));
    const dauDong = src.lastIndexOf('\n', v.s - 1) + 1, thut = src.slice(dauDong, v.s);
    const rieng = !thut.trim() && (src[v.e] === '\n' || v.e === src.length);
    src = src.slice(0, v.e) + (rieng ? '\n' + thut + doan : doan) + src.slice(v.e);
  }
  for (const o of cac.filter((o) => o.loai === 'chu')) {
    const v = timThe(src, 'data-s', o.id);
    if (!v) { canh.push(o); continue; }
    src = src.slice(0, v.a) + o.ghi + src.slice(v.b);
  }
  for (const o of cac.filter((o) => o.loai === 'xoa')) {
    const v = timThe(src, 'data-l', o.id);
    if (!v) { canh.push(o); continue; }
    const dauDong = src.lastIndexOf('\n', v.s - 1) + 1;
    if (!src.slice(dauDong, v.s).trim() && src[v.e] === '\n') src = src.slice(0, dauDong) + src.slice(v.e + 1);
    else src = src.slice(0, v.s) + src.slice(v.e);
  }
  return src;
}

function apJson(src, cac, canh) {               // tệp JSON: giữ cách thụt dòng của tệp
  const obj = JSON.parse(src);
  const thut = (/\n( +)\S/.exec(src) || [, ' '])[1].length;
  const lay = (duong) => { const ps = duong.split('.'); const k = ps.pop(); let o = obj; for (const p of ps) { if (o == null) return [null, k]; o = o[p]; } return [o, k]; };
  for (const o of cac.filter((o) => o.loai === 'jchu')) {
    const [cha, k] = lay(o.duong.split('#')[0]);
    if (!cha || !(k in cha) && !o.duong.includes('#')) { canh.push(o); continue; }
    if (o.duong.includes('#')) {
      const so = +o.duong.split('#')[1], ds = String(cha[k] || '').split('\n\n');
      ds[so] = o.gia; cha[k] = ds.join('\n\n');
    } else cha[k] = o.gia;
  }
  for (const o of cac.filter((o) => o.loai === 'jfn')) o.fn(obj);
  return JSON.stringify(obj, null, thut) + (src.endsWith('\n') ? '\n' : '');
}

async function luu() {
  ketThucSua();
  if (!ops.length) return;
  const cacTep = [...new Set(ops.map((o) => o.tep))];
  const canh = [], n = ops.length, gui = ops;
  const thay = cacTep.map((tep) => ({ p: tep, suaChu: (cu) => {
    if (cu == null) throw new Error('Không thấy tệp ' + tep + ' trên GitHub');
    const cac = gui.filter((o) => o.tep === tep);
    return tep.endsWith('.json') ? apJson(cu, cac, canh) : apMau(cu, cac, canh);
  } }));
  const ok = await D.dv.ghiLen(`Admin: sửa nội dung web (${n} thay đổi)`, thay);
  if (!ok) return;
  ops = ops.filter((o) => !gui.includes(o)); demLai();
  if (doc) doc.querySelectorAll('.sua-doi').forEach((x) => x.classList.remove('sua-doi'));
  if (doc) doc.querySelectorAll('.sua-xoa').forEach((x) => x.remove());
  if (canh.length) D.bao(`Đã lưu, nhưng ${canh.length} chỗ không còn trong mã nguồn (có thể vừa có người sửa) nên bỏ qua.`, true);
}

/* ---------- tiêu đề Google, liên hệ (sửa qua hộp thoại) ---------- */
function themViec(o) { ops.push(o); demLai(); D.bao('Đã ghi lại thay đổi: bấm "Lưu lên web" để đưa lên.'); }

async function docJson(p) { return JSON.parse(await D.dv.docChu(p)); }

async function suaSeo() {
  const slug = slugHien;
  if (slug.startsWith('phong-cach/')) { D.bao('Tiêu đề Google của trang này lấy từ tên và lời giới thiệu của phong cách: bấm vào chữ trên ảnh đầu trang để sửa.'); return; }
  if (slug.includes('/')) { D.bao('Tiêu đề Google của bộ ảnh lấy từ tên bộ ảnh: bấm vào tên trên banner để sửa.'); return; }
  const tr = await docJson('nguon/trang.json');
  const t = tr.trang[slug];
  if (!t) { D.bao('Trang này chưa có trong nguon/trang.json.', true); return; }
  const td = el('input', { type: 'text', value: t.tieu_de, maxlength: 120 }), mt = el('textarea', { rows: 4, maxlength: 300 });
  mt.value = t.mo_ta;
  const dem = el('small', { class: 'ad-ghi' });
  const capNhat = () => { dem.textContent = `Tiêu đề ${td.value.length} ký tự (nên dưới 65) · mô tả ${mt.value.length} ký tự (nên 120–160).`; };
  td.oninput = mt.oninput = capNhat; capNhat();
  const ok = await D.dv.hoi([el('h3', { text: 'Tiêu đề Google · ' + (slug ? '/' + slug + '/' : 'Trang chủ') }),
    el('p', { class: 'ad-ghi', text: 'Chữ hiện trên kết quả tìm kiếm Google và khi gửi link qua Zalo / Facebook. {so_bo} = số bộ ảnh cưới (web tự điền).' }),
    el('label', { class: 'bo-truong' }, el('span', { text: 'Tiêu đề' }), td), el('label', { class: 'bo-truong' }, el('span', { text: 'Mô tả' }), mt), dem],
  [['Ghi lại', true], ['Huỷ', false, 'phu']]);
  if (!ok) return;
  const v = { tieu_de: td.value.trim(), mo_ta: mt.value.trim() };
  themViec({ loai: 'jfn', tep: 'nguon/trang.json', fn: (o) => Object.assign(o.trang[slug], v) });
}

async function suaLienHe() {
  const cd = await docJson('nguon/cai-dat.json');
  const o = (v, ph) => el('input', { type: 'text', value: v || '', placeholder: ph || '' });
  const f = { dien_thoai: o(cd.dien_thoai, '0989022432'), zalo: o(cd.zalo), facebook: o(cd.facebook), tiktok: o(cd.tiktok), youtube: o(cd.youtube), ban_quyen: o(cd.ban_quyen) };
  const nhan = { dien_thoai: 'Số điện thoại (viết liền)', zalo: 'Link Zalo', facebook: 'Link Facebook', tiktok: 'Link TikTok', youtube: 'Link YouTube', ban_quyen: 'Dòng cuối chân trang' };
  const ds = el('div', { class: 'web-cn' });
  const theCn = (c) => {
    const x = { ten: o(c.ten, 'Loop Production – Chi nhánh …'), ngan: o(c.ngan, 'Địa chỉ ngắn hiện trên web'), map: o(c.map, 'Địa chỉ đúng như Google Maps ghi'), dt: o(c.dt, '0989022432'),
      duong: o((c.dc || {}).streetAddress, 'Số nhà, đường'), khu: o((c.dc || {}).addressLocality, 'Phường / quận / huyện'), tinh: o((c.dc || {}).addressRegion, 'Tỉnh / thành phố') };
    const the = el('div', { class: 'ad-khoi web-cn-the' },
      el('label', { class: 'bo-truong' }, el('span', { text: 'Tên chi nhánh' }), x.ten),
      el('label', { class: 'bo-truong' }, el('span', { text: 'Địa chỉ hiện trên web' }), x.ngan),
      el('label', { class: 'bo-truong' }, el('span', { text: 'Địa chỉ cho bản đồ' }), x.map, el('small', { text: 'Chép đúng địa chỉ Google Maps hiện (có "Đ." và "Việt Nam") để bản đồ cắm ghim đúng số nhà.' })),
      el('label', { class: 'bo-truong' }, el('span', { text: 'Số điện thoại' }), x.dt),
      el('div', { class: 'bo-hai' }, el('label', { class: 'bo-truong' }, el('span', { text: 'Số nhà, đường (cho Google)' }), x.duong),
        el('label', { class: 'bo-truong' }, el('span', { text: 'Phường / quận' }), x.khu), el('label', { class: 'bo-truong' }, el('span', { text: 'Tỉnh / thành' }), x.tinh)),
      el('button', { type: 'button', class: 'ad-nut phu', onclick: () => { if (ds.children.length > 1) the.remove(); else D.bao('Cần ít nhất một chi nhánh.', true); }, text: 'Xoá chi nhánh này' }));
    the._lay = () => ({ ...c, ma: c.ma || x.ten.value.normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[đĐ]/g, 'd').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, ''),
      ten: x.ten.value.trim(), ngan: x.ngan.value.trim(), map: x.map.value.trim(), dt: x.dt.value.replace(/\D/g, ''),
      dc: { ...(c.dc || { addressCountry: 'VN' }), streetAddress: x.duong.value.trim(), addressLocality: x.khu.value.trim(), addressRegion: x.tinh.value.trim() } });
    return the;
  };
  cd.chi_nhanh.forEach((c) => ds.append(theCn(c)));
  const ok = await D.dv.hoi([el('h3', { text: 'Liên hệ & chi nhánh' }),
    el('p', { class: 'ad-ghi', text: 'Số điện thoại, Zalo, mạng xã hội dùng ở chân trang, nút nổi, trang Liên hệ, bản đồ và dữ liệu cho Google.' }),
    ...Object.keys(f).map((k) => el('label', { class: 'bo-truong' }, el('span', { text: nhan[k] }), f[k])),
    el('h3', { text: 'Chi nhánh' }), ds,
    el('button', { type: 'button', class: 'ad-nut phu', onclick: () => ds.append(theCn({ dc: { addressCountry: 'VN' } })), text: '+ Thêm chi nhánh' })],
  [['Ghi lại', true], ['Huỷ', false, 'phu']]);
  if (!ok) return;
  const moi = Object.fromEntries(Object.entries(f).map(([k, x]) => [k, x.value.trim()]));
  moi.dien_thoai = moi.dien_thoai.replace(/\D/g, '');
  if (!/^0\d{9,10}$/.test(moi.dien_thoai)) { D.bao('Số điện thoại chưa đúng (VD 0989022432).', true); return; }
  const cn = [...ds.children].map((t) => t._lay());
  if (cn.some((c) => !c.ten || !c.ngan || !c.map)) { D.bao('Chi nhánh cần đủ tên, địa chỉ và địa chỉ bản đồ.', true); return; }
  themViec({ loai: 'jfn', tep: 'nguon/cai-dat.json', fn: (o) => { Object.assign(o, moi); o.chi_nhanh = cn; } });
}
