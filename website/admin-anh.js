/* QUẢN LÝ ẢNH CỦA WEB trong /admin/ (tab "Bộ ảnh cưới" và "Ảnh của trang"), admin.js tải tệp này khi mở tab.
   Ảnh nằm trong repo GitHub (website/anh/), nên mỗi lần "Lưu" là MỘT commit lên nhánh chính qua GitHub API;
   GitHub Actions (.github/workflows/pages.yml) chạy xay.py rồi đưa web lên, khoảng 2–3 phút.
   Mã GitHub (fine-grained token, chỉ quyền Contents của repo) lưu ở Firestore bi_mat/github: chỉ admin đọc được.
   - Bộ ảnh cưới (anh/chu-de/<mã>/ + chu-de.json): tạo bộ mới, sửa chữ, thêm / xoá / đổi thứ tự ảnh, ảnh bìa, tâm ảnh, xoá cả bộ.
     Ảnh mới luôn nhận số chưa từng dùng (so_cuoi trong chu-de.json) để bộ nhớ đệm không giữ ảnh cũ cùng tên.
   - Ảnh của trang (anh/*.jpg|png): thay ảnh (ảnh JPG được cắt đúng tỉ lệ ảnh cũ để không vỡ bố cục), chọn tâm ảnh.
   Ảnh thu nhỏ ngay trong trình duyệt như lam_chu_de.py: ảnh lớn cạnh dài 2000px, ảnh nhỏ (-nho) 900px.
   Tâm ảnh (vùng khuôn mặt giữ lại khi web cắt ảnh) ghi vào nguon/tam-anh.json dạng [x, y, "tay"] như tam_anh.py.
   Chữ người dùng nhập chỉ gắn dạng text (không innerHTML). */
const G = window.LOOP_GH || {};
const LE = window.LOOP_ANH_LE || [];
const API = 'https://api.github.com';
const GOC = (G.thu_muc || 'website') + '/';
const R = '/repos/' + G.owner + '/' + G.repo;
const CO_LON = 2000, CO_NHO = 900, NEN_TOI_DA = 60, IT_NHAT = 4;
const TAM_TEP = 'nguon/tam-anh.json', CO_ANH_TEP = 'anh/co_anh.json', THU_TU_TEP = 'nguon/thu-tu-bo-anh.json';
const PC_TEP = 'nguon/phong-cach.json', CHU_DE_TEP = 'nguon/chu-de-cai-dat.json', AN_TEP = 'nguon/anh-an.json';

let X;                 // từ admin.js: db, F, bao, el, $, auth
let el;
let ma = '';           // mã GitHub
let S = null;          // repo: { sha, tep: Map(đường dẫn trong website/ -> sha), coAnh, tam, bo: [chu-de.json] }
let E = null;          // bộ ảnh đang sửa
let tabMo = 'bo', napDo = null, dangLuu = false, keo = null;
let anCuoi = [];        // ảnh đã xoá khỏi trang (nguon/anh-an.json), bản đọc gần nhất
let xepBo = null;      // thứ tự bộ ảnh đang xếp (chưa lưu): [mã]

export async function batDau(ctx) {
  X = ctx; el = ctx.el;
  X.$('ghRepo').textContent = X.$('ghRepo2').textContent = G.owner + '/' + G.repo;
  X.$('ghForm').addEventListener('submit', luuMa);
  window.addEventListener('beforeunload', (ev) => { if ((E && E.doi) || dangLuu) { ev.preventDefault(); ev.returnValue = ''; } });
  return { mo };
}

const khung = (tab) => X.$('tab-' + tab);
const trangThai = (chu) => { X.$('ghTrangThai').replaceChildren(...[].concat(chu || [])); };

async function mo(tab) {
  tabMo = tab;
  if (!G.owner || !G.repo) { khung(tab).replaceChildren(el('p', { class: 'trong', text: 'Chưa cấu hình GITHUB trong website/xay.py.' })); return; }
  if (!ma) {
    try { const s = await X.F.getDoc(X.F.doc(X.db, 'bi_mat', 'github')); ma = (s.exists() && s.data().token) || ''; }
    catch (e) { X.bao('Không đọc được mã GitHub: ' + (e.code || e.message) + ' (đã dán luật Firestore mới chưa?)', true); }
  }
  X.$('ghKetNoi').hidden = !!ma;
  if (!ma) { khung('bo').replaceChildren(); khung('le').replaceChildren(); khung('cd').replaceChildren(); return; }
  if (!S) {
    if (tab !== 'web') khung(tab).replaceChildren(el('p', { class: 'trong', text: 'Đang đọc ảnh từ GitHub…' }));
    try { await taiLai(); } catch (e) { loiGh(e); if (tab !== 'web') khung(tab).replaceChildren(el('p', { class: 'trong', text: 'Không đọc được repo GitHub.' })); return; }
  }
  ve();
}
const ve = () => (tabMo === 'bo' ? veBo() : tabMo === 'le' ? veLe() : tabMo === 'cd' ? veCd() : null);

/* cho admin-web.js (tab "Sửa trang web"): dùng chung mã GitHub, hàm ghi, hộp thoại, thay ảnh lẻ */
export const dv = {
  async san() { await mo('web'); return !!(ma && S); },
  ghiLen: (thongDiep, thay) => ghiLen(thongDiep, thay),
  docChu: async (p) => { const t = await docChu(p, G.nhanh); if (t == null) throw new Error('Không thấy tệp ' + p + ' trên GitHub'); return t; },
  hoi: (con, nut) => hoi(con, nut),
  async thayAnhMa(maAnh, file) {
    if (!S) await taiLai();
    const a = LE.find((x) => x.ma === maAnh);
    if (!a || !S.tep.has(a.tep)) throw new Error('Ảnh ' + maAnh + ' không nằm trong danh sách ảnh của trang (tab "Ảnh của trang").');
    return thayAnh(a, file);
  },
  async tamAnhMa(maAnh) {
    if (!S) await taiLai();
    const a = LE.find((x) => x.ma === maAnh);
    if (!a || !S.tep.has(a.tep) || a.tep.endsWith('.png')) throw new Error('Ảnh này không chọn tâm được.');
    const xem = a.nho ? `anh/${a.ma}-nho.jpg` : a.tep;
    await suaTamLe(a, raw(xem), tamCu('anh/' + a.ma));
  },
  anhAn: () => anCuoi.map((x) => x.id),
  xoaAnhCho: async (id, xem, maAnh) => { if (!S) await taiLai(); return xoaCho([id], xem, maAnh); },
  hienLaiAnh,
  suaAnhBo,
  suaVideoBo,
  laVideo,
  suaPhongCachBo,
  suaAnhPc,
};

/* đổi phong cách của một bộ ảnh từ trang sửa web (thẻ bộ ảnh ở trang Sản phẩm) -> true nếu đã lưu */
async function suaPhongCachBo(boId) {
  if (E && E.doi) throw new Error('Đang sửa dở một bộ ảnh ở tab "Bộ ảnh cưới": lưu hoặc huỷ ở đó trước.');
  if (!S) await taiLai();
  const cd = S.bo.find((b) => b.id === boId);
  if (!cd) throw new Error('Không thấy bộ ảnh "' + boId + '" trên GitHub.');
  const chon = [...(cd.phong_cach || [])];
  const ok = await hoi([el('h3', { text: 'Phong cách · ' + (cd.ten || cd.id) }),
    el('p', { class: 'ad-ghi', text: 'Bộ ảnh hiện ở trang của những phong cách được chọn. Chọn một hoặc nhiều phong cách hợp với đám cưới này.' }),
    oPhongCach(chon)], [['Lưu lên web', true], ['Huỷ', false, 'phu']]);
  if (!ok || chon.join() === (cd.phong_cach || []).join()) return false;
  moSuaNgam(cd);
  E.phong_cach = chon; E.doi = true;
  try { return !!(await luuBo()); } finally { E = null; }
}

/* ảnh của một phong cách (trường "anh" trong nguon/phong-cach.json), từ trang sửa web: tấm đầu là ảnh đại diện, tấm ngang đầu tiên là
   ảnh lớn đầu trang phong cách trên máy tính, các tấm còn lại hiện ở mục Khoảnh khắc. Chỉ chọn và xếp, không đụng tới ảnh của bộ ảnh cưới.
   -> { dau, ngang } (mỗi ảnh { url, bo, ten } để xem trước) nếu đã lưu, null nếu huỷ */
const PC_TOI_DA = 20;
async function suaAnhPc(pcId) {
  if (E && E.doi) throw new Error('Đang sửa dở một bộ ảnh ở tab "Bộ ảnh cưới": lưu hoặc huỷ ở đó trước.');
  if (!S) await taiLai();
  const pc = S.pc.find((x) => x.id === pcId);
  if (!pc) throw new Error('Không thấy phong cách này trên GitHub.');
  const bo = thuTuBo(S.thuTu).filter((cd) => (cd.phong_cach || []).includes(pcId));
  if (!bo.length) throw new Error('Phong cách này chưa có bộ ảnh cưới nào: rê chuột lên một thẻ bộ ảnh, bấm "✦ Phong cách" để gắn trước.');
  const co = new Map(bo.flatMap((cd) => (cd.anh || []).map(([ten, w, h]) => [cd.id + '/' + ten, { ngang: w >= h, bo: cd.ten || cd.id }])));
  const cu = (pc.anh || []).filter((m) => co.has(m)), ds = [...cu], kho = new Map();      // ảnh đã xoá / thuộc bộ không còn phong cách này: bỏ qua như xay.py
  let boMo = bo[0].id;
  const xem = (m) => { if (!kho.has(m)) kho.set(m, hinh(`anh/chu-de/${m}-nho.jpg`)); return kho.get(m); };
  const hop = el('div');
  const ve = () => {
    const ngang = ds.findIndex((m) => co.get(m).ngang);
    const doi = (i, j) => { const [x] = ds.splice(i, 1); ds.splice(j, 0, x); ve(); };
    const nutO = (chu, ten, tat, f, lop) => el('button', { type: 'button', title: ten, 'aria-label': ten, disabled: tat, class: lop || '', onclick: f, text: chu });
    const chonBo = el('select', { 'aria-label': 'Lấy ảnh từ bộ' }, bo.map((cd) => el('option', { value: cd.id, text: cd.ten || cd.id })));
    chonBo.value = boMo;
    chonBo.addEventListener('change', () => { boMo = chonBo.value; ve(); });
    const con = [...co.keys()].filter((m) => m.startsWith(boMo + '/') && !ds.includes(m));
    hop.replaceChildren(
      el('div', { class: 'bo-o' }, ds.map((m, i) => el('div', { class: 'bo-tam pc-tam-ad' + (i ? '' : ' la-bia'), title: co.get(m).bo }, xem(m),
        el('div', { class: 'o-nhan' }, i ? null : el('span', { text: 'Đại diện' }), i === ngang ? el('span', { text: 'Đầu trang' }) : null),
        el('div', { class: 'o-nut' }, nutO('◀', 'Sang trái', i === 0, () => doi(i, i - 1)), nutO('▶', 'Sang phải', i === ds.length - 1, () => doi(i, i + 1)),
          nutO('★', 'Làm ảnh đại diện', i === 0, () => doi(i, 0)), nutO('✕', 'Bỏ khỏi phong cách (ảnh vẫn còn trong bộ ảnh cưới)', ds.length < 2, () => { ds.splice(i, 1); ve(); }, 'xoa'))))),
      el('div', { class: 'bo-dau pc-lay' }, el('b', { text: 'Thêm ảnh từ bộ' }), chonBo, el('span', { class: 'ad-ghi', text: 'Bấm một ảnh để thêm vào cuối danh sách trên.' })),
      el('div', { class: 'bo-o pc-kho' }, con.map((m) => el('button', { type: 'button', class: 'bo-tam', 'aria-label': 'Thêm ảnh ' + m, onclick: () => {
        if (ds.length >= PC_TOI_DA) { X.bao('Mỗi phong cách tối đa ' + PC_TOI_DA + ' ảnh cho trang tải nhanh: bỏ bớt một tấm trước.', true); return; }
        ds.push(m); ve();
      } }, xem(m)))));
  };
  ve();
  const ok = await hoi([el('h3', { text: 'Ảnh của phong cách · ' + pc.ten }),
    el('p', { class: 'ad-ghi', text: 'Tấm đầu tiên là ảnh đại diện của phong cách. Tấm ngang đầu tiên là ảnh lớn đầu trang phong cách trên máy tính. Các tấm còn lại hiện ở mục Khoảnh khắc. Nên chọn từ 6 ảnh trở lên, ít hơn thì web tự lấy thêm từ các bộ ảnh của phong cách. Bỏ ảnh ở đây không xoá ảnh khỏi bộ ảnh cưới.' }), hop],
  [['Lưu lên web', true], ['Huỷ', false, 'phu']]);
  if (!ok || ds.join() === cu.join()) return null;
  const tep = (m) => ({ url: raw(`anh/chu-de/${m}-nho.jpg`), bo: m.split('/')[0], ten: m.split('/')[1] });
  const kq = { dau: tep(ds[0]), ngang: tep(ds.find((m) => co.get(m).ngang) || ds[0]) };
  const luu = await ghiLen(`Admin: ảnh của phong cách "${pc.ten}"`, [{ p: PC_TEP, sua: (o) => {
    const x = (o || []).find((y) => y.id === pcId);
    if (x) x.anh = ds;
    return JSON.stringify(o, null, 1) + '\n';
  } }]);
  return luu ? kq : null;
}
/* ảnh của bộ ảnh cưới đổi số hoặc bị xoá: phong cách đang dùng ảnh đó đổi theo trong cùng lần lưu. doi: Map("bộ/số cũ" -> "bộ/số mới" | null) */
function pcTheoAnh(doi) {
  if (!S.pc.some((pc) => (pc.anh || []).some((m) => doi.has(m)))) return [];
  return [{ p: PC_TEP, sua: (o) => {
    for (const pc of o || []) if (pc.anh) pc.anh = pc.anh.map((m) => (doi.has(m) ? doi.get(m) : m)).filter(Boolean);
    return JSON.stringify(o, null, 1) + '\n';
  } }];
}

function laVideo(url) {
  if (/^\/anh\/chu-de\/[\w-]+\/phim-\d+\.(mp4|webm)$/.test(url)) return true;   // video đã tải lên từ trang sửa
  return /^https:\/\/\S+$/.test(url) && (/(facebook\.com|fb\.watch)\//.test(url)
    || /tiktok\.com\/.*\/video\/\d+/.test(url) || /\.(mp4|webm)(\?|$)/i.test(url));
}

/* phim cưới của một bộ ảnh (trường "video" trong chu-de.json), từ trang sửa web.
   viec = { file } : tải tệp video lên (anh/chu-de/<bộ>/phim-N.mp4, tên mới mỗi lần để khách không xem bản cũ trong bộ nhớ đệm)
        | { xoa: true } : bỏ video.  -> đường dẫn video mới | null (đã xoá) | undefined (huỷ) */
const VIDEO_TOI_DA = 70 * 1024 * 1024, VIDEO_NANG = 40 * 1024 * 1024;
async function suaVideoBo(boId, viec) {
  if (E && E.doi) throw new Error('Đang sửa dở một bộ ảnh ở tab "Bộ ảnh cưới": lưu hoặc huỷ ở đó trước.');
  if (!S) await taiLai();
  const cd = S.bo.find((b) => b.id === boId);
  if (!cd) throw new Error('Không thấy bộ ảnh "' + boId + '" trên GitHub (bộ ảnh mới tạo cần chờ web cập nhật).');
  const thu = `anh/chu-de/${boId}/`;
  const cu = (cd.video || '').startsWith('/' + thu) ? cd.video.slice(1) : null;      // tệp video cũ trong repo (để xoá)
  const ten = cd.ten || cd.id, thay = [];
  let link;
  if (viec.xoa) {
    const ok = await hoi([el('h3', { text: 'Xoá phim cưới · ' + ten }), el('p', { class: 'ad-ghi', text: 'Bỏ video khỏi trang bộ ảnh này?' })],
      [['Xoá video', true, 'xoa'], ['Huỷ', false, 'phu']]);
    if (!ok) return undefined;
    link = '';
  } else {
    const f = viec.file;
    if (!/\.(mp4|webm)$/i.test(f.name) && !/^video\/(mp4|webm)$/.test(f.type)) throw new Error('Chọn tệp video .mp4 (hoặc .webm). Tệp .mov từ iPhone cần xuất lại sang .mp4.');
    if (f.size > VIDEO_TOI_DA) throw new Error(`Video nặng ${(f.size / 1048576).toFixed(0)} MB, quá giới hạn 70 MB của GitHub. Hãy nén video nhỏ lại (VD: xuất 1080p, khoảng 4–6 Mbps) rồi tải lên lại.`);
    const url = URL.createObjectURL(f);
    try {
      const ok = await hoi([el('h3', { text: 'Phim cưới · ' + ten }),
        el('video', { src: url, controls: true, playsinline: true, style: 'display:block;width:100%;max-height:52vh;background:#000' }),
        el('p', { class: 'ad-ghi', text: `${f.name} · ${(f.size / 1048576).toFixed(1)} MB. Video hiện ở mục "Phim cưới" trên trang bộ ảnh, ảnh bìa là ảnh bìa của bộ, khách bấm mới tải video.` }),
        f.size > VIDEO_NANG ? el('p', { class: 'bo-canh', text: 'Video khá nặng: khách dùng 4G sẽ chờ lâu. Nên nén còn dưới 40 MB nếu được.' }) : null],
        [['Lưu lên web', true], ['Huỷ', false, 'phu']]);
      if (!ok) return undefined;
    } finally { URL.revokeObjectURL(url); }
    const duoi = /\.webm$/i.test(f.name) || f.type === 'video/webm' ? 'webm' : 'mp4';
    let n = 1;
    while ([...S.tep.keys()].some((k) => k.startsWith(thu + 'phim-' + n + '.'))) n++;
    const p = `${thu}phim-${n}.${duoi}`;
    thay.push({ p, blob: f });
    link = '/' + p;
  }
  if (cu && cu !== link.slice(1) && S.tep.has(cu)) thay.push({ p: cu, xoa: true });
  thay.push({ p: thu + 'chu-de.json', suaChu: (txt) => {
    const goc = JSON.parse(txt), json = {};
    for (const k of Object.keys(goc)) {
      if (k === 'video') continue;
      if (['chinh', 'nhan', 'anh', 'sac', 'so_cuoi'].includes(k) && link && !('video' in json)) json.video = link;
      json[k] = goc[k];
    }
    if (link && !('video' in json)) json.video = link;
    return JSON.stringify(json, null, 1);
  } });
  const ok = await ghiLen(`Admin: ${link ? 'đổi' : 'xoá'} phim cưới bộ ảnh "${ten}"`, thay);
  if (!ok) return undefined;
  cd.video = link || undefined;
  return link || null;
}

/* sửa ảnh của một bộ ảnh cưới ngay từ trang web (admin-web.js): viec = { loai: 'thay' | 'xoa' | 'them' | 'bia' | 'tam', ten (số ảnh), file / files }
   -> true nếu đã lưu ('thay': { ten: số ảnh mới }). Dùng lại luuBo (cùng kiểm tra, cùng cách đánh số ảnh mới). */
async function suaAnhBo(boId, viec) {
  if (E && E.doi) throw new Error('Đang sửa dở một bộ ảnh ở tab "Bộ ảnh cưới": lưu hoặc huỷ ở đó trước.');
  if (!S) await taiLai();
  const cd = S.bo.find((b) => b.id === boId);
  if (!cd) throw new Error('Không thấy bộ ảnh "' + boId + '" trên GitHub (bộ ảnh mới tạo cần chờ web cập nhật).');
  moSuaNgam(cd);
  const i = E.anh.findIndex((a) => a.ten === viec.ten);
  if (viec.loai !== 'them' && i < 0) { E = null; throw new Error('Ảnh này không còn trong bộ ảnh (có thể vừa được sửa).'); }
  const tieu = (t) => el('h3', { text: t + ' · ' + (cd.ten || cd.id) });
  try {
    if (viec.loai === 'thay') {
      const kq = await xuLyAnhBo(viec.file);
      const cu = E.anh[i];
      const ok = await hoi([tieu('Thay ảnh ' + cu.ten),
        el('p', { class: 'ad-ghi', text: `Ảnh mới ${kq.w}×${kq.h} thay vào đúng vị trí ảnh cũ (${cu.w}×${cu.h}). Ảnh mới nhận số mới để khách không thấy ảnh cũ do bộ nhớ đệm.` }),
        i === Math.max(0, E.anh.findIndex((a) => a.w >= a.h)) && kq.w < kq.h ? el('p', { class: 'bo-canh', text: 'Ảnh cũ đang là ảnh bìa; ảnh mới là ảnh dọc nên ảnh ngang kế tiếp sẽ thành ảnh bìa.' }) : null,
        el('div', { class: 'le-xem' }, el('img', { src: kq.url, alt: '' }))], [['Lưu lên web', true], ['Huỷ', false, 'phu']]);
      if (!ok) { URL.revokeObjectURL(kq.url); return false; }
      E.xoa.push(cu.ten);
      const moi = E.anh[i] = { ten: null, w: kq.w, h: kq.h, moi: kq, thayCho: cu.ten };
      E.doi = true;
      return (await luuBo()) ? { ten: moi.ten } : false;      // luuBo đặt số mới cho ảnh
    } else if (viec.loai === 'xoa') {
      const ok = await hoi([tieu('Xoá ảnh ' + viec.ten),
        el('p', { class: 'bo-canh', text: 'Ảnh này thuộc bộ ảnh cưới "' + (cd.ten || cd.id) + '": xoá là bỏ hẳn khỏi bộ, ở mọi trang (trang bộ ảnh, thẻ ở trang Sản phẩm).' }),
        el('p', { class: 'ad-ghi', text: 'Không hiện lại được bằng nút "Ảnh đã xoá". Cần lấy lại thì tải ảnh lên lại, hoặc lấy trong lịch sử GitHub.' }),
        el('div', { class: 'le-xem' }, el('img', { src: raw(`anh/chu-de/${boId}/${viec.ten}-nho.jpg`), alt: '', class: 'xa-xem' }))],
        [['Xoá ảnh', true, 'xoa'], ['Huỷ', false, 'phu']]);
      if (!ok) return false;
      E.xoa.push(E.anh[i].ten); E.anh.splice(i, 1);
    } else if (viec.loai === 'them') {
      const files = viec.files.filter((f) => /^image\//.test(f.type) || /\.(jpe?g|png|webp)$/i.test(f.name));
      if (!files.length) return false;
      const moi = [];
      for (let k = 0; k < files.length; k++) { trangThai('Đang thu nhỏ ảnh ' + (k + 1) + '/' + files.length + '…'); const kq = await xuLyAnhBo(files[k]); moi.push({ ten: null, w: kq.w, h: kq.h, moi: kq }); }
      trangThai('');
      const ok = await hoi([tieu('Thêm ' + moi.length + ' ảnh'), el('p', { class: 'ad-ghi', text: i >= 0 ? 'Ảnh mới được chèn ngay sau ảnh ' + viec.ten + '.' : 'Ảnh mới được thêm vào cuối bộ.' }),
        el('div', { class: 'bo-o' }, moi.map((a) => el('div', { class: 'bo-tam' }, el('img', { src: a.moi.url, alt: '' }))))], [['Lưu lên web', true], ['Huỷ', false, 'phu']]);
      if (!ok) { moi.forEach((a) => URL.revokeObjectURL(a.moi.url)); return false; }
      E.anh.splice(i >= 0 ? i + 1 : E.anh.length, 0, ...moi);
    } else if (viec.loai === 'bia') {
      const a = E.anh[i];
      if (a.w < a.h) throw new Error('Ảnh bìa phải là ảnh ngang.');
      E.anh.splice(i, 1); E.anh.unshift(a);
    } else if (viec.loai === 'tam') {
      const a = E.anh[i];
      const v = await chonTam(raw(`anh/chu-de/${boId}/${a.ten}-nho.jpg`), tamCu(`anh/chu-de/${boId}/${a.ten}`));
      if (v === undefined) return false;
      a.tam = v;
    }
    E.doi = true;
    return !!(await luuBo());
  } finally { if (E) { E.anh.forEach((a) => a.moi && URL.revokeObjectURL(a.moi.url)); E = null; } }
}

async function luuMa(ev) {
  ev.preventDefault();
  const v = ev.target.ma.value.trim();
  if (!/^(github_pat_|ghp_)\w+$/.test(v)) { X.bao('Mã GitHub bắt đầu bằng github_pat_ (chép cả mã, không có dấu cách).', true); return; }
  const cu = ma; ma = v;
  try { await gh(`${R}/git/ref/heads/${G.nhanh}`); }
  catch (e) { ma = cu; X.bao(e.status === 401 ? 'Mã GitHub không đúng hoặc đã hết hạn.' : 'Không dùng được mã này: ' + e.message, true); return; }
  try { await X.F.setDoc(X.F.doc(X.db, 'bi_mat', 'github'), { token: v, luc: X.F.serverTimestamp(), boi: (X.auth.currentUser || {}).email || '' }); }
  catch (e) { X.bao('Không lưu được mã vào Firestore: ' + (e.code || e.message), true); return; }
  ev.target.reset(); X.bao('Đã lưu mã GitHub'); S = null; mo(tabMo);
}

/* ---------- GitHub API ---------- */
async function gh(duong, opt = {}) {
  const r = await fetch(API + duong, {
    method: opt.method || 'GET', body: opt.body, cache: 'no-store',
    headers: { Authorization: 'Bearer ' + ma, Accept: 'application/vnd.github+json', 'X-GitHub-Api-Version': '2022-11-28',
      ...(opt.body ? { 'Content-Type': 'application/json' } : {}), ...(opt.headers || {}) },
  });
  if (!r.ok) {
    let m = ''; try { m = (await r.json()).message; } catch (e) { /* không có JSON */ }
    const e = new Error(m || 'HTTP ' + r.status); e.status = r.status; throw e;
  }
  return opt.raw ? r : r.status === 204 ? null : r.json();
}
const tuB64 = (s) => Uint8Array.from(atob(s.replace(/\s/g, '')), (c) => c.charCodeAt(0));
const sangB64 = (blob) => new Promise((ok, loi) => { const f = new FileReader(); f.onload = () => ok(String(f.result).split(',')[1]); f.onerror = () => loi(f.error); f.readAsDataURL(blob); });
const docBlob = async (sha) => new TextDecoder().decode(tuB64((await gh(`${R}/git/blobs/${sha}`)).content));
async function docTep(p, ref) {              // JSON của một tệp ở commit ref (null nếu chưa có)
  try { return JSON.parse(await (await gh(`${R}/contents/${GOC}${p}?ref=${ref}`, { raw: true, headers: { Accept: 'application/vnd.github.raw+json' } })).text()); }
  catch (e) { if (e.status === 404) return null; throw e; }
}
async function docChu(p, ref) {              // chữ của một tệp ở ref (null nếu chưa có)
  try { return await (await gh(`${R}/contents/${GOC}${p}?ref=${ref}`, { raw: true, headers: { Accept: 'application/vnd.github.raw+json' } })).text(); }
  catch (e) { if (e.status === 404) return null; throw e; }
}
async function songSong(ds, n, f) {
  let i = 0;
  await Promise.all(Array.from({ length: Math.min(n, ds.length) }, async () => { while (i < ds.length) await f(ds[i++]); }));
}

async function napKho(shaMoi) {             // shaMoi: commit vừa ghi (GitHub có khi trả nhánh cũ trong vài giây sau khi ghi)
  const sha = shaMoi || (await gh(`${R}/git/ref/heads/${G.nhanh}`)).object.sha;
  const cay = await gh(`${R}/git/trees/${(await gh(`${R}/git/commits/${sha}`)).tree.sha}?recursive=1`);
  if (cay.truncated) throw new Error('Repo quá lớn, GitHub không trả đủ danh sách tệp');
  const tep = new Map();
  for (const x of cay.tree) {
    if (x.type !== 'blob' || !x.path.startsWith(GOC)) continue;
    const p = x.path.slice(GOC.length);
    if (p.startsWith('anh/') || [TAM_TEP, THU_TU_TEP, PC_TEP, CHU_DE_TEP, AN_TEP].includes(p)) tep.set(p, x.sha);
  }
  const json = (p) => (tep.has(p) ? docBlob(tep.get(p)).then(JSON.parse) : Promise.resolve(null));
  const cacBo = [...tep.keys()].filter((p) => /^anh\/chu-de\/[\w-]+\/chu-de\.json$/.test(p));
  const [coAnh, tam, thuTu, pc, cdCai, an, ...bo] = await Promise.all([json(CO_ANH_TEP), json(TAM_TEP), json(THU_TU_TEP), json(PC_TEP), json(CHU_DE_TEP), json(AN_TEP), ...cacBo.map(json)]);
  bo.sort((a, b) => ngaySo(b) - ngaySo(a));
  anCuoi = Array.isArray(an) ? an : [];
  return { sha, tep, coAnh: coAnh || {}, tam: tam || {}, thuTu: Array.isArray(thuTu) ? thuTu : [], pc: Array.isArray(pc) ? pc : [], cdCai: cdCai || {}, bo };
}
async function taiLai(shaMoi) {
  if (!napDo || shaMoi) napDo = napKho(shaMoi).finally(() => (napDo = null));
  S = await napDo;
}

/* Một commit: thay = [{p, blob} ảnh mới | {p, xoa: true} | {p, sua: (nội dung cũ) => chữ mới} tệp JSON].
   Tệp JSON được sửa trên bản mới nhất của repo (người khác vừa lưu cũng không mất phần của họ). */
async function commit(thongDiep, thay, tienDo) {
  const anh = thay.filter((x) => x.blob);
  let xong = 0;
  await songSong(anh, 3, async (x) => {
    x.sha = (await gh(`${R}/git/blobs`, { method: 'POST', body: JSON.stringify({ content: await sangB64(x.blob), encoding: 'base64' }) })).sha;
    if (tienDo) tienDo(++xong, anh.length);
  });
  for (let lan = 0; ; lan++) {
    const dau = (await gh(`${R}/git/ref/heads/${G.nhanh}`)).object.sha;
    const goc = (await gh(`${R}/git/commits/${dau}`)).tree.sha;
    const muc = [];
    for (const x of thay) {
      if (x.suaChu) muc.push({ path: GOC + x.p, mode: '100644', type: 'blob', content: x.suaChu(await docChu(x.p, dau)) });
      else if (x.sua) muc.push({ path: GOC + x.p, mode: '100644', type: 'blob', content: x.sua(await docTep(x.p, dau)) });
      else muc.push({ path: GOC + x.p, mode: '100644', type: 'blob', sha: x.xoa ? null : x.sha });
    }
    const cay = await gh(`${R}/git/trees`, { method: 'POST', body: JSON.stringify({ base_tree: goc, tree: muc }) });
    const cm = await gh(`${R}/git/commits`, { method: 'POST', body: JSON.stringify({ message: thongDiep, tree: cay.sha, parents: [dau] }) });
    try { await gh(`${R}/git/refs/heads/${G.nhanh}`, { method: 'PATCH', body: JSON.stringify({ sha: cm.sha }) }); return cm.sha; }
    catch (e) { if (e.status !== 422 || lan >= 4) throw e; }      // repo vừa có commit khác: làm lại trên bản mới
    await new Promise((r) => setTimeout(r, 700 * (lan + 1)));      // lưu liên tiếp: chờ GitHub cập nhật nhánh rồi mới thử lại
  }
}

function loiGh(e) {
  if (e.status === 401) { ma = ''; X.$('ghKetNoi').hidden = false; X.bao('Mã GitHub sai hoặc đã hết hạn: tạo mã mới và dán lại.', true); return; }
  if (/rate limit/i.test(e.message)) { X.bao('GitHub tạm giới hạn số lần gọi: đợi vài phút rồi thử lại.', true); return; }
  if (e.status === 403 || e.status === 404) { X.bao('Mã GitHub chưa có quyền ghi vào repo (cần Contents: Read and write). ' + e.message, true); return; }
  X.bao('Lỗi GitHub: ' + e.message, true);
}

async function ghiLen(thongDiep, thay, sauKhi) {
  if (dangLuu) { X.bao('Đang lưu thay đổi trước: đợi vài giây rồi thử lại.', true); return false; }
  dangLuu = true;
  const noi = tabMo;                                // admin có thể chuyển tab trong lúc lưu
  khung(noi).querySelectorAll('button, input, textarea').forEach((b) => (b.disabled = true));
  try {
    const sha = await commit(thongDiep, thay, (i, n) => trangThai(`Đang tải tệp lên GitHub ${i}/${n}…`));
    if (sauKhi) sauKhi();
    trangThai('Đã lưu vào GitHub. Đang chờ dựng lại web…');
    X.bao('Đã lưu. Web tự cập nhật sau khoảng 2–3 phút.');
    S = null;
    try { await taiLai(sha); } catch (e) { /* ĐÃ lưu xong, chỉ chưa đọc lại được (rớt mạng): vẫn là lưu thành công, lần sau tự đọc lại */ }
    theoDoi(sha);
    return true;
  } catch (e) { trangThai(''); loiGh(e); return false; }
  finally {
    dangLuu = false;
    if (noi === 'web') khung('web').querySelectorAll('button, input, textarea, select').forEach((b) => (b.disabled = false));
    if (tabMo === 'web') { /* khung trang web giữ nguyên */ }
    else if (S) ve();
    else khung(tabMo).replaceChildren(el('p', { class: 'trong', text: 'Đã lưu nhưng chưa đọc lại được repo. Bấm lại tab này để tải lại.' }));
  }
}

/* trạng thái GitHub Actions của commit vừa lưu (cần quyền Actions: Read-only; không có thì chỉ báo chung) */
let lanTheoDoi = 0;
async function theoDoi(sha) {
  const lan = ++lanTheoDoi;
  for (let i = 0; i < 80; i++) {
    await new Promise((r) => setTimeout(r, i ? 8000 : 4000));
    if (lan !== lanTheoDoi) return;                 // đã có lần lưu mới hơn: chỉ báo trạng thái của lần đó
    let run;
    try { run = (await gh(`${R}/actions/runs?head_sha=${sha}&per_page=5`)).workflow_runs[0]; }
    catch (e) { trangThai('Đã lưu vào GitHub. Web tự cập nhật sau khoảng 2–3 phút.'); return; }
    if (!run) { trangThai('Đã lưu. Đang chờ GitHub bắt đầu dựng web…'); continue; }
    if (run.status !== 'completed') { trangThai('Đang dựng lại web và đưa lên mạng…'); continue; }
    if (run.conclusion === 'success') { trangThai('Web đã cập nhật xong. Mở web và tải lại trang để xem.'); return; }
    if (run.conclusion === 'cancelled') { trangThai('Lần dựng này được thay bằng lần lưu mới hơn.'); return; }
    trangThai(['Đã lưu vào GitHub nhưng web CHƯA cập nhật vì GitHub dựng bị lỗi (', el('a', { href: run.html_url, target: '_blank', rel: 'noopener', text: 'xem chi tiết' }),
      '). Mở link đó bấm "Re-run jobs", hoặc lưu thêm một thay đổi bất kỳ để dựng lại.']);
    return;
  }
}

/* ---------- ảnh từ repo ---------- */
const raw = (p) => `https://raw.githubusercontent.com/${G.owner}/${G.repo}/${S.sha}/${GOC}${p}`;
async function taiBlob(p) {
  const b = await gh(`${R}/git/blobs/${S.tep.get(p)}`);
  return URL.createObjectURL(new Blob([tuB64(b.content)], { type: p.endsWith('.png') ? 'image/png' : 'image/jpeg' }));
}
function hinh(p, alt = '') {        // ảnh trong repo (repo riêng tư: tải qua API)
  const i = el('img', { src: raw(p), alt, loading: 'lazy', decoding: 'async' });
  const lan = () => { i.removeEventListener('error', lan); if (S.tep.has(p)) taiBlob(p).then((u) => (i.src = u)).catch(() => {}); };
  i.addEventListener('error', lan);
  return i;
}
const kichThuoc = (url) => new Promise((ok, loi) => { const i = new Image(); i.onload = () => ok([i.naturalWidth, i.naturalHeight]); i.onerror = () => loi(new Error('Không tải được ảnh cũ')); i.src = url; });

/* ---------- xử lý ảnh trong trình duyệt ---------- */
async function moFile(file) {
  try { return await createImageBitmap(file, { imageOrientation: 'from-image' }); }
  catch (e) { throw new Error('Không đọc được ảnh "' + file.name + '" (nhận JPG, PNG, WebP; ảnh HEIC của iPhone hãy chuyển sang JPG trước).'); }
}
const co = (w, h, canh) => { const k = Math.min(1, canh / Math.max(w, h)); return [Math.max(1, Math.round(w * k)), Math.max(1, Math.round(h * k))]; };
function canvas(w, h) { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; }
function cat(src, sx, sy, sw, sh, w, h, nen) {     // vẽ vùng (sx, sy, sw, sh) thành w x h, thu nhỏ dần từng nửa cho ảnh nét
  while (sw / 2 > w && sh / 2 > h) {
    const t = canvas(Math.round(sw / 2), Math.round(sh / 2)), g = t.getContext('2d');
    g.imageSmoothingQuality = 'high';
    g.drawImage(src, sx, sy, sw, sh, 0, 0, t.width, t.height);
    src = t; sx = 0; sy = 0; sw = t.width; sh = t.height;
  }
  const kq = canvas(w, h), g = kq.getContext('2d');
  g.imageSmoothingQuality = 'high';
  if (nen) { g.fillStyle = nen; g.fillRect(0, 0, w, h); }
  g.drawImage(src, sx, sy, sw, sh, 0, 0, w, h);
  return kq;
}
const sangBlob = (c, kieu, q) => new Promise((ok, loi) => c.toBlob((b) => (b ? ok(b) : loi(new Error('Không nén được ảnh'))), kieu, q));

function rgbHls(r, g, b) {                          // như colorsys.rgb_to_hls của Python
  const mx = Math.max(r, g, b), mn = Math.min(r, g, b), l = (mx + mn) / 2;
  if (mx === mn) return [0, l, 0];
  const d = mx - mn, s = l <= 0.5 ? d / (mx + mn) : d / (2 - mx - mn);
  const rc = (mx - r) / d, gc = (mx - g) / d, bc = (mx - b) / d;
  const h = r === mx ? bc - gc : g === mx ? 2 + rc - bc : 4 + gc - rc;
  return [(((h / 6) % 1) + 1) % 1, l, s];
}
function demSac(c) {                                // như sac_mau() của lam_chu_de.py (chưa chia %)
  const [w, h] = co(c.width, c.height, 64), d = cat(c, 0, 0, c.width, c.height, w, h).getContext('2d').getImageData(0, 0, w, h).data;
  const o = new Array(24).fill(0);
  for (let i = 0; i < d.length; i += 4) {
    const [hh, l, s] = rgbHls(d[i] / 255, d[i + 1] / 255, d[i + 2] / 255);
    if (s < 0.18 || l < 0.12 || l > 0.88) continue;
    o[Math.floor(hh * 24) % 24] += s * (1 - Math.abs(l - 0.5) * 2);
  }
  return o;
}
function chuanSac(ds) {
  const o = new Array(24).fill(0);
  ds.forEach((x) => x.forEach((v, i) => (o[i] += v)));
  const t = o.reduce((a, b) => a + b, 0) || 1;
  return o.map((x) => Math.round((x / t) * 1000) / 10);
}

async function xuLyAnhBo(file) {
  const bm = await moFile(file);
  const [w, h] = co(bm.width, bm.height, CO_LON), [w2, h2] = co(bm.width, bm.height, CO_NHO);
  const cl = cat(bm, 0, 0, bm.width, bm.height, w, h, '#fff');
  bm.close();
  const cn = cat(cl, 0, 0, w, h, w2, h2, '#fff');
  const [lon, nho] = await Promise.all([sangBlob(cl, 'image/jpeg', 0.82), sangBlob(cn, 'image/jpeg', 0.8)]);
  return { lon, nho, w, h, url: URL.createObjectURL(nho), sac: demSac(cn) };
}

function vungCat(bm, m, tam) {                     // vùng đúng tỉ lệ ảnh cũ, lớn nhất có thể, tâm ở tam = [x, y] (0–1)
  const tl = m.w / m.h;
  let sw = bm.width, sh = bm.height;
  if (sw / sh > tl) sw = Math.round(sh * tl); else sh = Math.round(sw / tl);
  const sx = Math.round(Math.max(0, Math.min(bm.width - sw, tam[0] * bm.width - sw / 2)));
  const sy = Math.round(Math.max(0, Math.min(bm.height - sh, tam[1] * bm.height - sh / 2)));
  return { sx, sy, sw, sh };
}

async function xuLyThay(bm, m, tam) {               // m: { w, h (cỡ ảnh cũ), png, nho }; tam: tâm vùng cắt (ảnh JPG)
  let c;
  if (m.png) {                                      // logo: giữ nền trong suốt, vừa khung ảnh cũ, không cắt
    const k = Math.min(1, m.w / bm.width, m.h / bm.height);
    c = cat(bm, 0, 0, bm.width, bm.height, Math.max(1, Math.round(bm.width * k)), Math.max(1, Math.round(bm.height * k)));
  } else {                                          // ảnh: cắt đúng tỉ lệ ảnh cũ quanh điểm admin chọn
    const v = vungCat(bm, m, tam);
    const [W, H] = co(v.sw, v.sh, m.canh);
    c = cat(bm, v.sx, v.sy, v.sw, v.sh, W, H, '#fff');
  }
  const lon = await sangBlob(c, m.png ? 'image/png' : 'image/jpeg', 0.85);
  let nho = null;
  if (m.nho) { const [w2, h2] = co(c.width, c.height, CO_NHO); nho = await sangBlob(cat(c, 0, 0, c.width, c.height, w2, h2, '#fff'), 'image/jpeg', 0.8); }
  return { lon, nho, W: c.width, H: c.height };
}

/* ---------- JSON ---------- */
function jsonGon(o) {                               // như json.dump(sort_keys=True, separators=(",", ":"))
  const s = {}; Object.keys(o).sort().forEach((k) => (s[k] = o[k]));
  return JSON.stringify(s);
}
function vaTam(cu, doi) {                           // doi: {khoá: [x, y, "tay"] | null (bỏ)}
  const o = cu || {};
  for (const [k, v] of Object.entries(doi)) {
    if (v) { o[k] = v; delete o[k + '#khong']; } else delete o[k];
  }
  return jsonGon(o);
}
const tamCu = (k) => { const t = S.tam[k]; return Array.isArray(t) ? t : null; };

/* ---------- hộp thoại ---------- */
function hoi(con, nut) {            // nut: [[chữ, giá trị (hàm: gọi lúc bấm), lớp]] -> Promise giá trị (Esc: undefined)
  return new Promise((ok) => {
    const d = X.$('adHopThoai');
    let kq;
    d.replaceChildren(...con.filter(Boolean), el('div', { class: 'yc-nut' }, nut.map(([chu, v, lop]) =>
      el('button', { type: 'button', class: 'ad-nut ' + (lop || ''), onclick: () => { kq = typeof v === 'function' ? v() : v; d.close(); }, text: chu }))));
    d.onclose = () => ok(kq);
    d.showModal();
  });
}
function chonTam(url, hienTai) {    // bấm vào ảnh để chọn điểm giữ lại khi web cắt ảnh -> [x, y] | null (tự động) | undefined (huỷ)
  let diem = hienTai ? [hienTai[0], hienTai[1]] : null;
  const cham = el('span', { class: 'tam-cham' }), img = el('img', { src: url, alt: '' });
  const dat = () => { cham.hidden = !diem; if (diem) { cham.style.left = diem[0] + '%'; cham.style.top = diem[1] + '%'; } };
  const khungAnh = el('div', { class: 'tam-khung', onclick: (ev) => {
    const r = img.getBoundingClientRect();
    diem = [Math.round(((ev.clientX - r.left) / r.width) * 100), Math.round(((ev.clientY - r.top) / r.height) * 100)].map((v) => Math.max(0, Math.min(100, v)));
    dat();
  } }, img, cham);
  dat();
  return hoi([el('h3', { text: 'Chọn tâm ảnh' }),
    el('p', { class: 'ad-ghi', text: 'Bấm vào chỗ quan trọng nhất (thường là khuôn mặt cô dâu chú rể). Khi web phải cắt ảnh cho vừa khung, điểm này luôn được giữ lại.' }), khungAnh],
  [['Dùng điểm này', () => diem || undefined], ['Để tự động', null, 'phu'], ['Huỷ', undefined, 'phu']]);
}

/* ---------- BỘ ẢNH CƯỚI ---------- */
const ngaySo = (cd) => { const m = /(\d+)\/(\d+)\/(\d+)/.exec(cd.ngay || ''); return m ? +m[3] * 10000 + +m[2] * 100 + +m[1] : 99999999; };
const biaCua = (anh) => anh.find((a) => a[1] >= a[2]) || anh[0];
const homNay = () => { const d = new Date(); return d.getDate() + '/' + (d.getMonth() + 1) + '/' + d.getFullYear(); };
const taoMa = (s) => s.normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[đĐ]/g, 'd').toLowerCase()
  .replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 50).replace(/-+$/, '');

/* thứ tự hiện trên web (như thu_tu_hien() của xay.py): bộ có trong thu-tu-bo-anh.json trước, còn lại mới nhất trước */
function thuTuBo(xep) {
  const vt = new Map(xep.map((m, i) => [m, i]));
  return [...S.bo].sort((a, b) => (vt.has(a.id) ? vt.get(a.id) : 1e6 + S.bo.indexOf(a)) - (vt.has(b.id) ? vt.get(b.id) : 1e6 + S.bo.indexOf(b)));
}

function veBo() {
  if (E) { veSua(); return; }
  const ds = thuTuBo(xepBo || S.thuTu);
  const doiCho = (i, j) => { const ma = ds.map((c) => c.id); const [x] = ma.splice(i, 1); ma.splice(j, 0, x); xepBo = ma; veBo(); };
  const luuXep = (ma, chu) => ghiLen(chu, [{ p: THU_TU_TEP, suaChu: () => JSON.stringify(ma, null, 1) + '\n' }], () => { xepBo = null; });
  khung('bo').replaceChildren(...[
    el('div', { class: 'bo-dau' },
      el('p', { class: 'ad-ghi', text: 'Mỗi bộ ảnh là một trang trong mục Sản phẩm, đồng thời là một "chủ đề" của web: mỗi lượt khách vào, ảnh bìa và banner các trang lấy từ một bộ ảnh ngẫu nhiên, màu web đổi theo bộ đó. Bấm một bộ để sửa. Thứ tự dưới đây là thứ tự hiện trên web: kéo thả hoặc dùng ◀ ▶ để đổi.' }),
      el('button', { type: 'button', class: 'ad-nut', onclick: () => moSua(null), text: '+ Tạo bộ ảnh mới' })),
    xepBo ? el('div', { class: 'bo-xep-luu' }, el('b', { text: 'Thứ tự mới chưa lưu.' }),
      el('button', { type: 'button', class: 'ad-nut', onclick: () => luuXep(xepBo, 'Admin: đổi thứ tự bộ ảnh cưới'), text: 'Lưu thứ tự lên web' }),
      el('button', { type: 'button', class: 'ad-nut phu', onclick: () => { xepBo = null; veBo(); }, text: 'Huỷ' })) : null,
    !xepBo && S.thuTu.length ? el('p', { class: 'ad-ghi' }, 'Đang dùng thứ tự tự xếp. ',
      el('button', { type: 'button', class: 'ad-lien', onclick: () => luuXep([], 'Admin: xếp bộ ảnh cưới theo ngày'), text: 'Xếp lại theo ngày (mới nhất trước)' })) : null,
    ds.length ? el('div', { class: 'bo-luoi' }, ds.map((cd, i) => {
      const b = biaCua(cd.anh || []);
      const o = el('div', { class: 'bo-o-the', draggable: 'true',
        ondragstart: (ev) => { keo = i; ev.dataTransfer.effectAllowed = 'move'; o.classList.add('dang-keo'); },
        ondragend: () => { keo = null; o.classList.remove('dang-keo'); },
        ondragover: (ev) => { if (keo != null) ev.preventDefault(); },
        ondrop: (ev) => { if (keo != null && keo !== i) { ev.preventDefault(); const k = keo; keo = null; doiCho(k, i); } } },
      el('button', { type: 'button', class: 'bo-the', onclick: () => moSua(cd) },
        el('div', { class: 'bo-anh' }, b ? hinh(`anh/chu-de/${cd.id}/${b[0]}-nho.jpg`) : null),
        el('b', { text: (i + 1) + '. ' + (cd.ten || cd.id) }), el('span', { text: (cd.anh || []).length + ' ảnh' + (cd.ngay ? ' · ' + cd.ngay : '') })),
      el('div', { class: 'bo-xep' },
        el('button', { type: 'button', title: 'Lên trước', 'aria-label': 'Lên trước', disabled: i === 0, onclick: () => doiCho(i, i - 1), text: '◀' }),
        el('button', { type: 'button', title: 'Lên đầu', 'aria-label': 'Lên đầu', disabled: i === 0, onclick: () => doiCho(i, 0), text: '⇤ Đầu' }),
        el('button', { type: 'button', title: 'Ra sau', 'aria-label': 'Ra sau', disabled: i === ds.length - 1, onclick: () => doiCho(i, i + 1), text: '▶' })));
      return o;
    })) : el('p', { class: 'trong', text: 'Chưa có bộ ảnh nào.' })].filter(Boolean));
}

/* ---------- CHỦ ĐỀ WEB: cách chọn chủ đề (bộ ảnh + màu) mỗi lượt khách vào -> nguon/chu-de-cai-dat.json ---------- */
const CHE_DO = [
  ['ngau-nhien', 'Ngẫu nhiên mỗi lượt khách', 'Mỗi lượt khách vào, web chọn ngẫu nhiên một bộ ảnh (khác lượt trước). Như hiện nay.'],
  ['chon', 'Ngẫu nhiên trong các bộ tôi chọn', 'Chỉ dùng những bộ ảnh bạn đánh dấu bên dưới, vd chỉ bộ phong cách Sang trọng.'],
  ['theo-ngay', 'Mỗi ngày một bộ, lần lượt', 'Trong một ngày mọi khách thấy cùng một chủ đề; sang ngày mới đổi sang bộ kế tiếp.'],
  ['co-dinh', 'Cố định một bộ', 'Cả web luôn dùng một bộ ảnh (và màu của bộ đó), vd trong dịp khuyến mãi.'],
];
let CD = null;          // bản đang chỉnh (chưa lưu)
function veCd() {
  const goc = { che_do: 'ngau-nhien', chon: [], co_dinh: '', phut: 30, giu_mau: true, ...S.cdCai };
  if (!CD) CD = JSON.parse(JSON.stringify(goc));
  const doi = JSON.stringify(CD) !== JSON.stringify(goc);
  const bo = thuTuBo(S.thuTu);
  const ds = [...(CD.giu_mau ? [{ id: 'mau', ten: 'Bộ ảnh mẫu (màu xanh lá gốc)', mau: true }] : []), ...bo];
  const dat = (k, v) => { CD[k] = v; veCd(); };
  const coChon = CD.che_do === 'chon', coDinh = CD.che_do === 'co-dinh';
  const the = ds.map((cd) => {
    const chon = coChon ? CD.chon.includes(cd.id) : coDinh ? CD.co_dinh === cd.id : true;
    const b = !cd.mau && biaCua(cd.anh || []);
    const o = el('input', { type: coDinh ? 'radio' : 'checkbox', name: 'cdChon', checked: chon, disabled: !coChon && !coDinh });
    o.addEventListener('change', () => {
      if (coDinh) dat('co_dinh', cd.id);
      else dat('chon', o.checked ? [...CD.chon, cd.id] : CD.chon.filter((m) => m !== cd.id));
    });
    return el('label', { class: 'cd-the' + (chon ? ' chon' : '') + (!coChon && !coDinh ? ' tat' : '') },
      el('div', { class: 'bo-anh' }, b ? hinh(`anh/chu-de/${cd.id}/${b[0]}-nho.jpg`) : hinh('anh/bia-hon.jpg')),
      el('div', { class: 'cd-ten' }, o, el('b', { text: cd.ten || cd.id })),
      el('a', { href: '/?chu-de=' + cd.id, target: '_blank', rel: 'noopener', class: 'cd-xem', text: 'Xem thử ↗' }));
  });
  khung('cd').replaceChildren(...[
    el('div', { class: 'ad-khoi' },
      el('h3', { text: 'Chủ đề của web' }),
      el('p', { class: 'ad-ghi', text: 'Mỗi bộ ảnh cưới là một "chủ đề": ảnh bìa, banner các trang và màu nhấn của web lấy từ bộ ảnh đó. Chọn cách web đổi chủ đề cho khách:' }),
      el('div', { class: 'cd-che-do' }, CHE_DO.map(([m, ten, mo]) => {
        const r = el('input', { type: 'radio', name: 'cdCheDo', checked: CD.che_do === m });
        r.addEventListener('change', () => dat('che_do', m));
        return el('label', { class: 'cd-cach' + (CD.che_do === m ? ' chon' : '') }, r, el('span', {}, el('b', { text: ten }), el('small', { text: mo })));
      })),
      el('div', { class: 'cd-phu' },
        el('label', {}, 'Giữ chủ đề cho mỗi khách trong ',
          (() => { const o = el('input', { type: 'number', min: 1, max: 1440, value: CD.phut, style: 'width:80px' }); o.addEventListener('change', () => dat('phut', Math.max(1, Math.min(1440, +o.value || 30)))); return o; })(),
          ' phút (rồi lượt sau đổi chủ đề khác)'),
        (() => { const o = el('input', { type: 'checkbox', checked: !!CD.giu_mau }); o.addEventListener('change', () => { CD.giu_mau = o.checked; if (!o.checked) { CD.chon = CD.chon.filter((m) => m !== 'mau'); if (CD.co_dinh === 'mau') CD.co_dinh = ''; } veCd(); });
          return el('label', {}, o, ' Dùng cả bộ ảnh mẫu (ảnh và màu xanh lá gốc của web)'); })())),
    el('div', { class: 'ad-khoi' },
      el('div', { class: 'bo-dau' },
        el('h3', { text: coChon ? 'Đánh dấu các bộ được dùng (' + CD.chon.length + ')' : coDinh ? 'Chọn bộ ảnh dùng cho cả web' : 'Các chủ đề đang dùng (' + ds.length + ')' }),
        coChon && S.pc.length ? el('div', { class: 'cd-nhanh' }, 'Chọn nhanh: ', S.pc.map((pc) => el('button', { type: 'button', class: 'ad-nut phu',
          onclick: () => dat('chon', bo.filter((cd) => (cd.phong_cach || []).includes(pc.id)).map((cd) => cd.id)), text: pc.ten.split('·')[0].trim() })),
          el('button', { type: 'button', class: 'ad-nut phu', onclick: () => dat('chon', ds.map((cd) => cd.id)), text: 'Tất cả' }),
          el('button', { type: 'button', class: 'ad-nut phu', onclick: () => dat('chon', []), text: 'Bỏ chọn' })) : null),
      el('div', { class: 'cd-luoi' }, the)),
    el('div', { class: 'bo-xep-luu cd-luu' + (doi ? '' : ' an') },
      el('b', { text: doi ? 'Có thay đổi chưa lưu.' : 'Đang dùng cách chọn này trên web.' }),
      el('button', { type: 'button', class: 'ad-nut', disabled: !doi, onclick: luuCd, text: 'Lưu lên web' }),
      el('button', { type: 'button', class: 'ad-nut phu', disabled: !doi, onclick: () => { CD = null; veCd(); }, text: 'Huỷ' })),
  ].filter(Boolean));
}
async function luuCd() {
  if (CD.che_do === 'chon' && !CD.chon.length) { X.bao('Đánh dấu ít nhất một bộ ảnh.', true); return; }
  if (CD.che_do === 'co-dinh' && !CD.co_dinh) { X.bao('Chọn một bộ ảnh dùng cho cả web.', true); return; }
  const du = { che_do: CD.che_do, chon: CD.che_do === 'chon' ? CD.chon : [], co_dinh: CD.che_do === 'co-dinh' ? CD.co_dinh : '', phut: CD.phut, giu_mau: !!CD.giu_mau };
  const ten = CHE_DO.find((x) => x[0] === du.che_do)[1].toLowerCase();
  const ok = await ghiLen('Admin: chủ đề web: ' + ten, [{ p: CHU_DE_TEP, suaChu: () => JSON.stringify(du, null, 1) + '\n' }], () => { S.cdCai = du; CD = null; });
  if (ok && S) veCd();
}

function moSuaNgam(cd) {
  E = { moi: false, goc: cd, id: cd.id, ten: cd.ten || '', ngay: cd.ngay || '', dia_diem: cd.dia_diem || '', nguon: cd.nguon || '', video: cd.video || '', phong_cach: [...(cd.phong_cach || [])],
    loi: cd.loi || '', bai: cd.bai || '', anh: (cd.anh || []).map(([ten, w, h]) => ({ ten, w, h })), xoa: [], doi: false };
}
function moSua(cd) {
  E = cd
    ? { moi: false, goc: cd, id: cd.id, ten: cd.ten || '', ngay: cd.ngay || '', dia_diem: cd.dia_diem || '', nguon: cd.nguon || '', video: cd.video || '', phong_cach: [...(cd.phong_cach || [])],
      loi: cd.loi || '', bai: cd.bai || '', anh: (cd.anh || []).map(([ten, w, h]) => ({ ten, w, h })), xoa: [], doi: false }
    : { moi: true, goc: {}, id: '', ten: '', ngay: homNay(), dia_diem: '', nguon: '', video: '', phong_cach: [], loi: '', bai: '', anh: [], xoa: [], doi: false, tuDat: true };
  veSua();
  khung('bo').scrollIntoView({ block: 'start' });
}
function boSua() {
  if (E && E.doi && !confirm('Bỏ những thay đổi chưa lưu của bộ ảnh này?')) return;
  if (E) E.anh.forEach((a) => a.moi && URL.revokeObjectURL(a.moi.url));
  E = null; veBo();
}
const daDoi = () => { E.doi = true; };

function oNhap(khoa, thuoc, dong) {
  const o = dong ? el('textarea', { rows: dong, ...thuoc }) : el('input', thuoc);
  o.value = E[khoa] || '';
  o.dataset.k = khoa;
  o.addEventListener('input', () => {
    E[khoa] = o.value; daDoi();
    if (khoa === 'id') E.tuDat = false;
    if (khoa === 'ten' && E.moi && E.tuDat) { E.id = taoMa(o.value); const m = khung('bo').querySelector('[data-k=id]'); if (m) m.value = E.id; }
  });
  return o;
}
function oPhongCach(dsChon) {          // các ô chọn phong cách (nguon/phong-cach.json); dsChon: mảng được sửa (mặc định E.phong_cach)
  const chon = dsChon || E.phong_cach;
  if (!S.pc.length) return el('p', { class: 'ad-ghi', text: 'Chưa có danh sách phong cách (nguon/phong-cach.json).' });
  return el('div', { class: 'pc-chon' }, S.pc.map((pc) => {
    const o = el('input', { type: 'checkbox', checked: chon.includes(pc.id) });
    o.addEventListener('change', () => {
      const i = chon.indexOf(pc.id);
      if (o.checked && i < 0) chon.push(pc.id); else if (!o.checked && i >= 0) chon.splice(i, 1);
      chon.sort((a, b) => S.pc.findIndex((x) => x.id === a) - S.pc.findIndex((x) => x.id === b));
      if (!dsChon) daDoi();
    });
    return el('label', { class: 'pc-tick', title: pc.mo || '' }, o, el('span', { text: pc.ten }));
  }));
}
const truong = (nhan, o, ghi) => el('label', { class: 'bo-truong' }, el('span', { text: nhan }), o, ghi ? el('small', { text: ghi }) : null);

function veSua() {
  const n = E.anh.length, biaI = Math.max(0, E.anh.findIndex((a) => a.w >= a.h));
  const ngang = E.anh.filter((a) => a.w >= a.h).length;
  const chon = el('input', { type: 'file', accept: 'image/jpeg,image/png,image/webp', multiple: true, hidden: true });
  chon.addEventListener('change', () => { const f = [...chon.files]; chon.value = ''; themAnh(f); });
  const luoi = el('div', { class: 'bo-o', ondragover: (ev) => { ev.preventDefault(); }, ondrop: (ev) => {
    ev.preventDefault();
    if (keo == null && ev.dataTransfer.files.length) themAnh([...ev.dataTransfer.files]);
  } }, E.anh.map((a, i) => oAnh(a, i, n, i === biaI)));
  const canh = [];
  if (n && n < IT_NHAT) canh.push('Cần ít nhất ' + IT_NHAT + ' ảnh.');
  if (n > NEN_TOI_DA) canh.push('Nên để tối đa ' + NEN_TOI_DA + ' ảnh mỗi bộ cho trang tải nhanh.');
  if (n && !ngang) canh.push('Bộ ảnh cần ít nhất một ảnh ngang (làm ảnh bìa).');
  khung('bo').replaceChildren(
    el('div', { class: 'bo-dau' },
      el('button', { type: 'button', class: 'ad-nut phu', onclick: boSua, text: '‹ Danh sách bộ ảnh' }),
      el('h3', { text: E.moi ? 'Bộ ảnh mới' : E.goc.ten || E.id }),
      !E.moi ? el('a', { class: 'ad-lien', href: '/san-pham/' + E.id + '/', target: '_blank', rel: 'noopener', text: 'Xem trên web' }) : null),
    el('div', { class: 'ad-khoi bo-form' },
      truong('Tên bộ ảnh *', oNhap('ten', { maxlength: 120, placeholder: 'VD: Tứ Thời & Hồng Phúc' })),
      E.moi ? truong('Mã (đường dẫn)', oNhap('id', { maxlength: 50, placeholder: 'tu-thoi-hong-phuc' }), 'Trang của bộ ảnh: /san-pham/<mã>/. Chỉ chữ thường không dấu, số, dấu gạch. Không đổi được sau khi tạo.')
        : truong('Mã (đường dẫn)', el('input', { value: '/san-pham/' + E.id + '/', disabled: true })),
      el('div', { class: 'bo-hai' },
        truong('Ngày đăng', oNhap('ngay', { maxlength: 10, placeholder: 'ngày/tháng/năm' }), 'Bộ mới nhất hiện đầu tiên.'),
        truong('Địa điểm', oNhap('dia_diem', { maxlength: 120, placeholder: 'VD: Nhà hàng …, Tiền Giang' }))),
      truong('Link bài Facebook', oNhap('nguon', { type: 'url', maxlength: 300, placeholder: 'https://www.facebook.com/loopproduction.vn/posts/…' })),
      el('div', { class: 'bo-truong' }, el('span', { text: 'Phong cách' }), oPhongCach(), el('small', { text: 'Bộ ảnh hiện ở trang của những phong cách được chọn (mục Sản phẩm). Chọn được nhiều phong cách.' })),
      truong('Phim cưới', oNhap('video', { type: 'text', maxlength: 300, placeholder: 'Tải video lên ở tab "Sửa trang web" (mục Phim cưới), hoặc dán link Facebook / TikTok' })),
      truong('Câu chuyện', oNhap('loi', { maxlength: 3000 }, 4), 'Hiện ở đầu trang bộ ảnh và trên thẻ ở mục Sản phẩm.'),
      truong('Kể thêm', oNhap('bai', { maxlength: 8000 }, 5), 'Không bắt buộc. Mỗi đoạn cách nhau một dòng trống. Viết thật về ngày cưới giúp Google tìm thấy trang.')),
    el('div', { class: 'ad-khoi' },
      el('div', { class: 'bo-dau' }, el('h3', { text: 'Ảnh (' + n + ': ' + ngang + ' ngang, ' + (n - ngang) + ' dọc)' })),
      el('p', { class: 'ad-ghi', text: 'Kéo thả ảnh để đổi thứ tự (hoặc dùng ◀ ▶). Ảnh ngang đầu tiên là ảnh bìa; ★ đưa một ảnh ngang lên làm bìa. ◎ chọn tâm ảnh. ✕ xoá ảnh.' }),
      canh.length ? el('p', { class: 'bo-canh', text: canh.join(' ') }) : null,
      luoi,
      el('div', { class: 'bo-tha' }, el('button', { type: 'button', class: 'ad-nut phu', onclick: () => chon.click(), text: '+ Thêm ảnh' }),
        el('span', { text: ' hoặc kéo thả ảnh từ máy vào khung ảnh ở trên. Ảnh được thu nhỏ ngay trên máy (cạnh dài 2000px) trước khi tải lên.' }), chon),
      el('p', { class: 'ad-ghi', id: 'boTienDo', role: 'status' })),
    el('div', { class: 'bo-luu' },
      el('button', { type: 'button', class: 'ad-nut', onclick: luuBo, text: E.moi ? 'Tạo bộ ảnh và đưa lên web' : 'Lưu và đưa lên web' }),
      el('button', { type: 'button', class: 'ad-nut phu', onclick: boSua, text: 'Huỷ' }),
      !E.moi ? el('button', { type: 'button', class: 'ad-nut xoa', onclick: xoaBo, text: 'Xoá cả bộ ảnh' }) : null));
}

function oAnh(a, i, n, laBia) {
  const doi = (j) => { const [x] = E.anh.splice(i, 1); E.anh.splice(j, 0, x); daDoi(); veSua(); };
  const tam = a.tam !== undefined ? a.tam : !a.moi && tamCu(`anh/chu-de/${E.id}/${a.ten}`);
  const o = el('div', { class: 'bo-tam' + (laBia ? ' la-bia' : '') + (a.moi ? ' la-moi' : ''), draggable: 'true',
    ondragstart: (ev) => { keo = i; ev.dataTransfer.effectAllowed = 'move'; o.classList.add('dang-keo'); },
    ondragend: () => { keo = null; o.classList.remove('dang-keo'); },
    ondrop: (ev) => { if (keo != null && keo !== i) { ev.preventDefault(); ev.stopPropagation(); const [x] = E.anh.splice(keo, 1); E.anh.splice(i, 0, x); keo = null; daDoi(); veSua(); } } },
  a.moi ? el('img', { src: a.moi.url, alt: '' }) : hinh(`anh/chu-de/${E.id}/${a.ten}-nho.jpg`),
  el('div', { class: 'o-nhan' }, laBia ? el('span', { text: 'Bìa' }) : null, a.moi ? el('span', { class: 'nhan-moi', text: 'Mới' }) : null,
    a.tam || (tam && tam[2] === 'tay') ? el('span', { title: 'Đã chọn tâm ảnh bằng tay', text: '◎' }) : null),
  el('div', { class: 'o-nut' },
    el('button', { type: 'button', title: 'Sang trái', 'aria-label': 'Sang trái', disabled: i === 0, onclick: () => doi(i - 1), text: '◀' }),
    el('button', { type: 'button', title: 'Sang phải', 'aria-label': 'Sang phải', disabled: i === n - 1, onclick: () => doi(i + 1), text: '▶' }),
    el('button', { type: 'button', title: a.w >= a.h ? 'Làm ảnh bìa' : 'Ảnh bìa phải là ảnh ngang', 'aria-label': 'Làm ảnh bìa', disabled: laBia || a.w < a.h, onclick: () => doi(0), text: '★' }),
    el('button', { type: 'button', title: 'Chọn tâm ảnh', 'aria-label': 'Chọn tâm ảnh', onclick: async () => {
      const v = await chonTam(a.moi ? a.moi.url : raw(`anh/chu-de/${E.id}/${a.ten}-nho.jpg`), tam);
      if (v !== undefined) { a.tam = v; daDoi(); veSua(); }
    }, text: '◎' }),
    el('button', { type: 'button', class: 'xoa', title: 'Xoá ảnh', 'aria-label': 'Xoá ảnh', onclick: () => {
      const [x] = E.anh.splice(i, 1);
      if (x.moi) URL.revokeObjectURL(x.moi.url); else E.xoa.push(x.ten);
      daDoi(); veSua();
    }, text: '✕' })));
  return o;
}

async function themAnh(files) {
  files = files.filter((f) => /^image\//.test(f.type) || /\.(jpe?g|png|webp)$/i.test(f.name));
  for (let i = 0; i < files.length; i++) {
    const tt = X.$('boTienDo'); if (tt) tt.textContent = 'Đang thu nhỏ ảnh ' + (i + 1) + '/' + files.length + '…';
    try { const kq = await xuLyAnhBo(files[i]); E.anh.push({ ten: null, w: kq.w, h: kq.h, moi: kq }); daDoi(); }
    catch (e) { X.bao(e.message, true); }
  }
  if (E) veSua();
}

async function luuBo() {
  const id = E.moi ? E.id.trim() : E.goc.id, ten = E.ten.trim();
  if (!ten) { X.bao('Nhập tên bộ ảnh.', true); return; }
  if (!/^[a-z0-9]+(-[a-z0-9]+)*$/.test(id) || id === 'mau') { X.bao('Mã chỉ gồm chữ thường không dấu, số và dấu gạch (VD: tu-thoi-hong-phuc).', true); return; }
  if (E.moi && (S.bo.some((b) => b.id === id) || [...S.tep.keys()].some((p) => p.startsWith(`anh/chu-de/${id}/`)))) { X.bao('Đã có bộ ảnh mã "' + id + '": đặt mã khác.', true); return; }
  if ((E.video || '').trim() && !laVideo(E.video.trim())) { X.bao('Phim cưới: tải tệp video lên ở tab "Sửa trang web", hoặc dán link video Facebook / TikTok.', true); return; }
  if (E.anh.length < IT_NHAT) { X.bao('Bộ ảnh cần ít nhất ' + IT_NHAT + ' ảnh.', true); return; }
  if (!E.anh.some((a) => a.w >= a.h)) { X.bao('Bộ ảnh cần ít nhất một ảnh ngang (làm ảnh bìa).', true); return; }
  if (E.ngay.trim() && !/^\d{1,2}\/\d{1,2}\/\d{4}$/.test(E.ngay.trim())) { X.bao('Ngày đăng viết dạng ngày/tháng/năm, VD 24/9/2026.', true); return; }

  const thu = `anh/chu-de/${id}/`;
  const soCu = [...S.tep.keys()].filter((p) => p.startsWith(thu)).map((p) => parseInt(p.slice(thu.length), 10) || 0);
  let so = Math.max(E.goc.so_cuoi || 0, 0, ...soCu);
  const thay = [];
  for (const a of E.anh) if (a.moi) {
    a.ten = String(++so).padStart(2, '0');
    thay.push({ p: thu + a.ten + '.jpg', blob: a.moi.lon }, { p: thu + a.ten + '-nho.jpg', blob: a.moi.nho });
  }
  for (const t of E.xoa) for (const p of [thu + t + '.jpg', thu + t + '-nho.jpg']) if (S.tep.has(p)) thay.push({ p, xoa: true });
  const anhThay = new Map(E.anh.filter((a) => a.thayCho).map((a) => [a.thayCho, `${id}/${a.ten}`]));
  thay.push(...pcTheoAnh(new Map(E.xoa.map((t) => [`${id}/${t}`, anhThay.get(t) || null]))));

  const du = { ...E.goc, id, ten, nguon: E.nguon.trim(), ngay: E.ngay.trim(), loi: E.loi.trim(), bai: E.bai.trim(), dia_diem: E.dia_diem.trim() };
  if (!du.bai) delete du.bai;
  if (!du.dia_diem) delete du.dia_diem;
  du.phong_cach = [...(E.phong_cach || [])];
  if (!du.phong_cach.length) delete du.phong_cach;
  du.video = (E.video || '').trim();
  if (!du.video) delete du.video;
  du.anh = E.anh.map((a) => [a.ten, a.w, a.h]);
  du.so_cuoi = so;
  const moiSac = E.anh.filter((a) => a.moi).map((a) => a.moi.sac);
  if ((E.moi || !du.sac) && moiSac.length) du.sac = chuanSac(moiSac);
  const json = {};
  for (const k of ['id', 'ten', 'nguon', 'ngay', 'loi', 'bai', 'dia_diem', 'video', 'phong_cach', 'chinh', 'nhan']) if (k in du) json[k] = du[k];
  for (const k of Object.keys(du)) if (!(k in json) && !['anh', 'sac', 'so_cuoi'].includes(k)) json[k] = du[k];
  json.anh = du.anh; if (du.sac) json.sac = du.sac; json.so_cuoi = du.so_cuoi;
  thay.push({ p: thu + 'chu-de.json', sua: () => JSON.stringify(json, null, 1) });

  const tamDoi = {};
  for (const t of E.xoa) { tamDoi[`anh/chu-de/${id}/${t}`] = null; tamDoi[`anh/chu-de/${id}/${t}#khong`] = null; }
  for (const a of E.anh) if (a.tam !== undefined) tamDoi[`anh/chu-de/${id}/${a.ten}`] = a.tam ? [a.tam[0], a.tam[1], 'tay'] : null;
  if (Object.keys(tamDoi).length) thay.push({ p: TAM_TEP, sua: (cu) => vaTam(cu, tamDoi) });

  return ghiLen(`Admin: ${E.moi ? 'thêm' : 'sửa'} bộ ảnh "${ten}"`, thay, () => { E.anh.forEach((a) => a.moi && URL.revokeObjectURL(a.moi.url)); E = null; });
}

async function xoaBo() {
  const cd = E.goc;
  if (!confirm(`Xoá hẳn bộ ảnh "${cd.ten}" (${(cd.anh || []).length} ảnh) khỏi web?\nTrang của bộ ảnh và chủ đề màu đi kèm sẽ biến mất. Ảnh vẫn còn trong lịch sử GitHub nếu cần lấy lại.`)) return;
  const thu = `anh/chu-de/${cd.id}/`;
  const thay = [...S.tep.keys()].filter((p) => p.startsWith(thu)).map((p) => ({ p, xoa: true }));
  thay.push({ p: TAM_TEP, sua: (cu) => { const o = cu || {}; Object.keys(o).forEach((k) => k.startsWith(thu) && delete o[k]); return jsonGon(o); } });
  thay.push(...pcTheoAnh(new Map((cd.anh || []).map((a) => [`${cd.id}/${a[0]}`, null]))));
  await ghiLen(`Admin: xoá bộ ảnh "${cd.ten}"`, thay, () => { E = null; });
}

/* ---------- ẢNH CỦA TRANG ---------- */
function veLe() {
  const ds = LE.filter((a) => S.tep.has(a.tep));
  const nhom = [
    ['Ảnh bìa, banner và ảnh các mục', (a) => a.chu_de, 'Những vị trí này đổi theo chủ đề: mỗi lượt khách vào, web lấy ảnh từ một bộ ảnh cưới ngẫu nhiên. Ảnh ở đây là "Bộ ảnh mẫu" (một trong các chủ đề), hiện khi web chọn bộ mẫu; muốn ảnh của mình xuất hiện nhiều hơn thì thêm vào mục Bộ ảnh cưới. Xem thử bộ mẫu: mở web với đuôi ?chu-de=mau.'],
    ['Ảnh chia sẻ và ảnh khác', (a) => !a.chu_de && !a.tep.endsWith('.png'), 'Ảnh chia sẻ (chia-se.jpg) hiện khi gửi link web qua Zalo / Facebook, nên dùng ảnh ngang 1200×630.'],
    ['Logo', (a) => a.tep.endsWith('.png'), 'Logo nên là ảnh PNG nền trong suốt. Logo trắng dùng trên nền tối.'],
  ];
  const dauLe = el('div', { class: 'bo-dau' }, el('p', { class: 'ad-ghi', text: '"Xoá" là bỏ ảnh khỏi chỗ đang hiện trên web; tệp ảnh vẫn còn nên hiện lại được.' }),
    el('button', { type: 'button', class: 'ad-nut phu', onclick: () => hienLaiAnh().catch((e) => X.bao(e.message, true)), text: 'Ảnh đã xoá (' + anCuoi.length + ')' }));
  khung('le').replaceChildren(dauLe, ...nhom.map(([tieu, loc, ghi]) => {
    const con = ds.filter(loc);
    return con.length ? el('div', { class: 'ad-khoi' }, el('h3', { text: tieu }), el('p', { class: 'ad-ghi', text: ghi }),
      el('div', { class: 'le-luoi' }, con.map(theLe))) : null;
  }).filter(Boolean));
}

function theLe(a) {
  const xem = a.nho ? `anh/${a.ma}-nho.jpg` : a.tep, png = a.tep.endsWith('.png');
  const c = S.coAnh[a.ma] || a.co;
  const tam = !png && tamCu('anh/' + a.ma);
  const chon = el('input', { type: 'file', accept: png ? 'image/png' : 'image/jpeg,image/png,image/webp', hidden: true });
  chon.addEventListener('change', () => { const f = chon.files[0]; chon.value = ''; if (f) thayAnh(a, f).catch((e) => X.bao(e.message, true)); });
  return el('div', { class: 'le-the' + (png ? ' png' : '') },
    el('div', { class: 'le-anh' }, hinh(xem, a.ma)),
    el('b', { text: a.tep.replace('anh/', '') }),
    el('span', { class: 'ad-ghi', text: (c ? c[0] + '×' + c[1] + ' · ' : '') + (a.dung.length ? 'Dùng ở: ' + a.dung.join(', ') : 'Chưa trang nào dùng') }),
    el('div', { class: 'yc-nut' },
      el('button', { type: 'button', class: 'ad-nut', onclick: () => chon.click(), text: 'Thay ảnh' }),
      !png ? el('button', { type: 'button', class: 'ad-nut phu', title: tam ? 'Đã chọn tâm' : 'Chưa chọn tâm', onclick: () => suaTamLe(a, raw(xem), tam), text: tam ? 'Tâm ảnh ◎' : 'Chọn tâm' }) : null,
      conHien(a.ma).length ? el('button', { type: 'button', class: 'ad-nut xoa', title: 'Bỏ ảnh khỏi trang web', onclick: () => xoaCho(conHien(a.ma).map((x) => x.id), raw(xem), a.ma).catch((e) => X.bao(e.message, true)), text: 'Xoá' }) : null,
      chon));
}

/* ảnh của trang thuộc "Bộ ảnh mẫu": khách có luôn thấy không, tuỳ cách chọn chủ đề đang đặt -> câu nhắc (null: luôn thấy) */
function nhacChuDe(a) {
  if (!a.chu_de) return null;
  const c = { che_do: 'ngau-nhien', chon: [], co_dinh: '', giu_mau: true, ...S.cdCai };
  const o = ' Muốn mọi khách luôn thấy ảnh này: tab "Chủ đề web" → "Cố định một bộ" → "Bộ ảnh mẫu".';
  if (c.che_do === 'co-dinh' && c.co_dinh === 'mau' && c.giu_mau) return null;
  if (!c.giu_mau || c.che_do === 'co-dinh' || (c.che_do === 'chon' && !c.chon.includes('mau'))) return 'Web đang KHÔNG dùng "Bộ ảnh mẫu" nên khách sẽ không thấy ảnh này.' + o;
  const n = c.che_do === 'chon' ? c.chon.length : S.bo.length + 1;
  if (n < 2) return null;
  return `Ảnh này thuộc "Bộ ảnh mẫu", 1 trong ${n} chủ đề web đang đổi ${c.che_do === 'theo-ngay' ? 'theo ngày' : 'ngẫu nhiên theo lượt khách'}: khách chỉ thấy ảnh khi vào trúng chủ đề này (xem thử: mở web với đuôi ?chu-de=mau).` + o;
}

/* -> đường dẫn xem trước của ảnh đã cắt nếu đã lưu, null nếu huỷ / không lưu được */
async function thayAnh(a, file) {
  const png = a.tep.endsWith('.png');
  const m = { png, nho: S.tep.has(`anh/${a.ma}-nho.jpg`) };
  const c = S.coAnh[a.ma] || a.co;
  [m.w, m.h] = c || (await kichThuoc(raw(a.tep)));
  m.canh = a.chu_de ? Math.max(m.w, m.h, CO_LON) : Math.max(m.w, m.h);     // thay bằng ảnh nhỏ rồi thay lại ảnh lớn: không bị giữ cỡ nhỏ
  const bm = await moFile(file);
  const nguon = URL.createObjectURL(file);
  const chuDe = nhacChuDe(a);
  const nhac = [a.dung.length ? el('p', { class: 'ad-ghi', text: 'Ảnh này đang dùng ở: ' + a.dung.join(', ') + '. Thay một lần là đổi ở mọi chỗ dùng nó (một trang có thể dùng ở vài mục).' }) : null,
    chuDe ? el('p', { class: 'bo-canh', text: chuDe }) : null];
  let tam = [0.5, 0.5], ok, kq;
  try {
    if (png) {
      ok = await hoi([el('h3', { text: 'Thay ' + a.tep.replace('anh/', '') }),
        el('p', { class: 'ad-ghi', text: 'Logo mới giữ nền trong suốt, thu nhỏ vừa khung logo cũ (' + m.w + '×' + m.h + ').' }),
        ...nhac.filter(Boolean), el('div', { class: 'le-xem png' }, el('img', { src: nguon, alt: '' }))], [['Lưu lên web', true], ['Huỷ', false, 'phu']]);
    } else {                                        // chọn vùng cắt: khung sáng = phần giữ lại, bấm vào ảnh để dời khung
      const khungCat = el('span', { class: 'cat-khung' });
      const dat = () => {
        const v = vungCat(bm, m, tam);
        Object.assign(khungCat.style, { left: (v.sx / bm.width) * 100 + '%', top: (v.sy / bm.height) * 100 + '%', width: (v.sw / bm.width) * 100 + '%', height: (v.sh / bm.height) * 100 + '%' });
      };
      const img = el('img', { src: nguon, alt: '' });
      const vung = el('div', { class: 'tam-khung', onclick: (ev) => { const r = img.getBoundingClientRect(); tam = [(ev.clientX - r.left) / r.width, (ev.clientY - r.top) / r.height]; dat(); } }, img, khungCat);
      dat();
      const v = vungCat(bm, m, tam), [W, H] = co(v.sw, v.sh, m.canh);
      ok = await hoi([el('h3', { text: 'Thay ' + a.tep.replace('anh/', '') }),
        el('p', { class: 'ad-ghi', text: `Vị trí này cần ảnh tỉ lệ ${m.w}×${m.h}: khung sáng là phần được giữ lại. Bấm vào ảnh để dời khung tới chỗ quan trọng (khuôn mặt).` }),
        Math.max(W, H) < Math.max(m.w, m.h) * 0.6 ? el('p', { class: 'bo-canh', text: `Ảnh mới chỉ còn ${W}×${H} sau khi cắt, nhỏ hơn nhiều so với ảnh cũ: có thể bị mờ khi hiện to. Nên chọn ảnh lớn hơn hoặc cùng hướng (ngang / dọc) với ảnh cũ.` }) : null,
        ...nhac.filter(Boolean), vung], [['Lưu lên web', true], ['Huỷ', false, 'phu']]);
    }
    if (!ok) return null;
    trangThai('Đang xử lý ảnh…');
    kq = await xuLyThay(bm, m, tam);
    trangThai('');
  } finally { URL.revokeObjectURL(nguon); bm.close(); }
  const thay = [{ p: a.tep, blob: kq.lon }];
  if (kq.nho) thay.push({ p: `anh/${a.ma}-nho.jpg`, blob: kq.nho });
  if (S.coAnh[a.ma]) thay.push({ p: CO_ANH_TEP, sua: (cu) => { const o = cu || {}; o[a.ma] = [kq.W, kq.H]; return JSON.stringify(o, null, 0); } });
  if (!png) thay.push({ p: TAM_TEP, sua: (cu) => vaTam(cu, { ['anh/' + a.ma]: null, ['anh/' + a.ma + '#khong']: null }) });
  return (await ghiLen('Admin: thay ảnh ' + a.tep, thay)) ? URL.createObjectURL(kq.lon) : null;
}

/* ---------- XOÁ ẢNH KHỎI TRANG ----------
   Xoá = thôi hiện ảnh ở một vị trí (LOOP_WEB.cho_anh do xay.py ghi), không xoá tệp: ảnh còn dùng ở chỗ khác và hiện lại được. */
const CHO = () => (window.LOOP_WEB || {}).cho_anh || [];
const moTaCho = (c) => c.ten + ' · ' + (c.trang.length > 3 ? c.trang.length + ' trang (' + c.trang.slice(0, 2).join(', ') + '…)' : c.trang.join(', '));
const conHien = (ma) => CHO().filter((c) => c.ma === ma && !anCuoi.some((x) => x.id === c.id));

/* xoá ảnh ở các vị trí ids; nhiều vị trí thì cho chọn. -> true nếu đã lưu */
async function xoaCho(ids, xem, maAnh) {
  const ds = ids.filter((id) => !anCuoi.some((x) => x.id === id)).map((id) => CHO().find((c) => c.id === id) || { id, ma: maAnh || '', ten: 'Ảnh', trang: ['trang này'] });
  if (!ds.length) throw new Error('Ảnh này đã được xoá rồi: web đang cập nhật.');
  const chon = new Set(ds.map((c) => c.id));
  const ok = await hoi([el('h3', { text: 'Xoá ảnh' + (ds.length === 1 ? ' · ' + ds[0].ten : '') }),
    ds.length === 1 ? el('p', { class: 'ad-ghi', text: 'Bỏ ảnh này khỏi: ' + moTaCho(ds[0]) + '.' })
      : el('div', { class: 'xa-ds' }, el('p', { class: 'ad-ghi', text: 'Ảnh đang hiện ở các chỗ sau. Bỏ đánh dấu chỗ muốn giữ lại:' }), ds.map((c) => {
        const o = el('input', { type: 'checkbox', checked: true });
        o.addEventListener('change', () => (o.checked ? chon.add(c.id) : chon.delete(c.id)));
        return el('label', {}, o, ' ' + moTaCho(c));
      })),
    ds.some((c) => c.dt) ? el('p', { class: 'bo-canh', text: 'Xoá ảnh bìa là bỏ cả slide đó: ảnh ngang (máy tính) và ảnh dọc (điện thoại).' }) : null,
    el('p', { class: 'ad-ghi', text: 'Vị trí này được bỏ ở mọi chủ đề web. Tệp ảnh vẫn còn: bấm "Ảnh đã xoá" để hiện lại bất cứ lúc nào.' }),
    xem ? el('div', { class: 'le-xem' }, el('img', { src: xem, alt: '', class: 'xa-xem' })) : null],
  [['Xoá ảnh', true, 'xoa'], ['Huỷ', false, 'phu']]);
  if (!ok) return false;
  const xoa = ds.filter((c) => chon.has(c.id));
  if (!xoa.length) { X.bao('Chưa chọn chỗ nào để xoá.', true); return false; }
  const bia = CHO().filter((c) => c.id.startsWith('bia-'));
  if (xoa.some((c) => c.id.startsWith('bia-')) && bia.length && bia.every((c) => xoa.includes(c) || anCuoi.some((x) => x.id === c.id))) {
    X.bao('Trang chủ cần ít nhất một ảnh bìa: hãy thay ảnh này thay vì xoá.', true); return false;
  }
  const them = (cu) => {
    const o = Array.isArray(cu) ? [...cu] : [];
    for (const c of xoa) if (!o.some((x) => x.id === c.id)) o.push({ id: c.id, ma: c.ma, cho: moTaCho(c) });
    return o;
  };
  return ghiLen('Admin: xoá ảnh ' + xoa.map((c) => c.ten).join(', '), [{ p: AN_TEP, sua: (cu) => JSON.stringify(them(cu), null, 1) + '\n' }],
    () => { anCuoi = them(anCuoi); });
}

async function hienLaiAnh() {                   // danh sách ảnh đã xoá -> chọn để hiện lại. -> true nếu đã lưu
  if (!S) await taiLai();
  if (!anCuoi.length) { X.bao('Chưa xoá ảnh nào khỏi trang.'); return false; }
  const chon = new Set();
  const ok = await hoi([el('h3', { text: 'Ảnh đã xoá khỏi trang (' + anCuoi.length + ')' }),
    el('p', { class: 'ad-ghi', text: 'Đánh dấu ảnh muốn hiện lại đúng chỗ cũ.' }),
    el('div', { class: 'xa-luoi' }, anCuoi.map((x) => {
      const o = el('input', { type: 'checkbox' }), nho = `anh/${x.ma}-nho.jpg`, p = S.tep.has(nho) ? nho : `anh/${x.ma}.jpg`;
      o.addEventListener('change', () => (o.checked ? chon.add(x.id) : chon.delete(x.id)));
      return el('label', {}, el('div', { class: 'le-anh' }, S.tep.has(p) ? hinh(p) : null), el('span', {}, o, ' ' + (x.cho || x.id) + (CHO().some((c) => c.id === x.id) ? '' : ' (mục chứa ảnh này có thể đã bị xoá)')));
    }))], [['Hiện lại ảnh đã chọn', true], ['Đóng', false, 'phu']]);
  if (!ok) return false;
  if (!chon.size) { X.bao('Chưa đánh dấu ảnh nào.', true); return false; }
  const bot = (cu) => (Array.isArray(cu) ? cu : []).filter((x) => !chon.has(x.id));
  return ghiLen('Admin: hiện lại ' + chon.size + ' ảnh đã xoá', [{ p: AN_TEP, sua: (cu) => JSON.stringify(bot(cu), null, 1) + '\n' }], () => { anCuoi = bot(anCuoi); });
}

async function suaTamLe(a, url, tam) {
  const v = await chonTam(url, tam);
  if (v === undefined) return;
  await ghiLen('Admin: tâm ảnh ' + a.tep, [{ p: TAM_TEP, sua: (cu) => vaTam(cu, { ['anh/' + a.ma]: v ? [v[0], v[1], 'tay'] : null }) }]);
}
