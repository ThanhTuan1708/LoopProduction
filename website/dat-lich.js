/* ĐẶT LỊCH (trang /dat-lich/): lịch tháng hiện ngày đã kín lịch + ưu đãi ngày thường, khách chọn ngày rồi gửi yêu cầu.
   Dữ liệu công khai đọc từ Firestore (tài liệu cong_khai/lich, admin sửa trong /admin/):
     da_dat: ["2026-12-20", …]                   ngày đã kín lịch
     uu_dai: { giam: "Giảm 2 triệu", qua: "Tặng album 30x30" }   ưu đãi ngày thường (thứ trong ngay_thuong)
     ngay_thuong: [1,2,3,4]                       0 = chủ nhật
     rieng: { "2026-12-24": { giam, qua } }       ưu đãi riêng từng ngày (kể cả cuối tuần)
   Yêu cầu của khách ghi vào bộ sưu tập yeu_cau (chỉ admin đọc được). Chưa cấu hình Firebase: gửi qua Zalo.
   Cấu hình (window.LOOP_DAT_LICH) do xay.py ghi vào trang. */
(function () {
  'use strict';
  var C = window.LOOP_DAT_LICH || {}, fb = C.firebase || {}, coFb = !!(fb.projectId && fb.apiKey);
  var $ = function (id) { return document.getElementById(id); };
  if (!$('lichNgay')) return;
  var THU = ['Chủ nhật', 'Thứ 2', 'Thứ 3', 'Thứ 4', 'Thứ 5', 'Thứ 6', 'Thứ 7'];
  var hom = new Date(); hom.setHours(0, 0, 0, 0);
  var dau = new Date(hom.getFullYear(), hom.getMonth(), 1), toiDa = new Date(hom.getFullYear(), hom.getMonth() + 24, 1);
  var thang = new Date(dau), chon = null;
  var D = { da_dat: {}, uu_dai: C.uu_dai || {}, ngay_thuong: C.ngay_thuong || [1, 2, 3, 4], rieng: {} };

  var ma = function (d) { return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); };
  var dep = function (d) { return THU[d.getDay()] + ', ' + d.getDate() + '/' + (d.getMonth() + 1) + '/' + d.getFullYear(); };
  /* lịch mẫu (C.gia_lap): ngày "đã kín lịch" cố định theo ngày (không đổi khi tải lại), cuối tuần kín nhiều hơn ngày thường */
  var bam = function (k) { var h = 2166136261; for (var i = 0; i < k.length; i++) { h ^= k.charCodeAt(i); h = Math.imul(h, 16777619); } return (h >>> 0) % 100; };
  var kinMau = function (d) {
    if (!C.gia_lap || d < hom || d - hom > 270 * 864e5) return false;
    var t = d.getDay(), gan = (d - hom) < 60 * 864e5;          // 2 tháng tới kín nhiều hơn
    return bam(ma(d)) < (t === 0 || t === 6 ? (gan ? 70 : 45) : t === 5 ? 25 : (gan ? 14 : 7));
  };
  var uuCua = function (d) {      // ưu đãi của một ngày: riêng ngày đó, không thì ưu đãi ngày thường
    var r = D.rieng[ma(d)];
    if (r && (r.giam || r.qua)) return r;
    if (D.ngay_thuong.indexOf(d.getDay()) !== -1) return { giam: D.uu_dai.giam || '', qua: D.uu_dai.qua || '', thuong: true };
    return null;
  };

  /* Firestore REST: giá trị dạng { stringValue | integerValue | arrayValue | mapValue } -> JS */
  var giaTri = function (v) {
    if (!v) return null;
    if ('stringValue' in v) return v.stringValue;
    if ('integerValue' in v) return +v.integerValue;
    if ('doubleValue' in v) return v.doubleValue;
    if ('booleanValue' in v) return v.booleanValue;
    if ('arrayValue' in v) return (v.arrayValue.values || []).map(giaTri);
    if ('mapValue' in v) { var o = {}, f = v.mapValue.fields || {}; for (var k in f) o[k] = giaTri(f[k]); return o; }
    return null;
  };
  var goc = coFb ? 'https://firestore.googleapis.com/v1/projects/' + fb.projectId + '/databases/(default)/documents/' : '';

  var ve = function () {
    var o = $('lichNgay'); o.innerHTML = '';
    $('lichThang').textContent = 'Tháng ' + (thang.getMonth() + 1) + ' / ' + thang.getFullYear();
    $('lichLui').disabled = thang <= dau; $('lichToi').disabled = new Date(thang.getFullYear(), thang.getMonth() + 1, 1) >= toiDa;
    var lech = (thang.getDay() + 6) % 7;                    // lịch bắt đầu từ thứ 2
    for (var i = 0; i < lech; i++) { var t = document.createElement('span'); t.className = 'trong'; o.appendChild(t); }
    var so = new Date(thang.getFullYear(), thang.getMonth() + 1, 0).getDate();
    for (var n = 1; n <= so; n++) (function (d) {
      var b = document.createElement('button'), k = ma(d), uu = uuCua(d), nhan = [];
      b.type = 'button';
      b.innerHTML = '<b>' + d.getDate() + '</b>';
      if (d < hom) { b.className = 'qua-khu'; b.disabled = true; }
      else if (D.da_dat[k] || kinMau(d)) { b.className = 'kin'; b.disabled = true; b.innerHTML += '<small>Đã kín lịch</small>'; nhan.push('đã kín lịch'); }
      else if (uu) {
        b.className = 'uu';
        // ô lịch: chỉ con số giảm giá (VD -10%, -2tr) và hình hộp quà; chữ đầy đủ hiện khi bấm chọn ngày
        if (uu.giam) { var so = document.createElement('small'); so.className = 'so'; so.textContent = soNgan(uu.giam); b.appendChild(so); }
        b.insertAdjacentHTML('beforeend', HOP);
        nhan.push('còn trống, có ưu đãi');
      } else nhan.push('còn trống');
      if (+d === +hom) b.classList.add('hom-nay');
      if (chon && k === ma(chon)) b.classList.add('chon');
      b.setAttribute('aria-label', dep(d) + ': ' + nhan.join(', '));
      b.onclick = function () { chonNgay(d); };
      o.appendChild(b);
    })(new Date(thang.getFullYear(), thang.getMonth(), n));
  };

  var HOP = '<svg class="hop" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
          + '<rect x="3" y="8" width="18" height="4" rx="1"></rect><path d="M12 8v13M19 12v7a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2v-7"></path>'
          + '<path d="M7.5 8a2.5 2.5 0 0 1 0-5C10 3 12 8 12 8s2-5 4.5-5a2.5 2.5 0 0 1 0 5"></path></svg>';
  /* "Giảm 2.000.000đ" -> "-2tr", "Giảm 10%" -> "-10%", "500k" -> "-500k" */
  var soNgan = function (g) {
    var m = /(\d[\d.,]*)\s*(%|tr|triệu|k|nghìn|ngàn)?/i.exec(String(g || ''));
    if (!m) return String(g);
    if (m[2] === '%') return '-' + m[1] + '%';
    var dv = (m[2] || '').toLowerCase(), n = parseFloat(m[1].replace(/[.,](?=\d{3}(\D|$))/g, '').replace(',', '.'));
    if (dv === 'tr' || dv === 'triệu') n *= 1e6; else if (dv) n *= 1e3;
    if (n >= 1e6) return '-' + String(Math.round(n / 1e5) / 10).replace('.', ',') + 'tr';
    if (n >= 1e3) return '-' + Math.round(n / 1e3) + 'k';
    return '-' + n + '%';
  };
  var chonNgay = function (d) {
    chon = d; ve();
    $('dlNgay').textContent = 'Ngày cưới: ' + dep(d);
    var uu = uuCua(d), h = $('dlUu');
    if (uu) {
      h.hidden = false;
      h.innerHTML = '<b>' + (uu.thuong ? 'Ưu đãi ngày thường' : 'Ưu đãi riêng ngày này') + '</b>';
      var dong = [uu.giam ? (/giảm/i.test(uu.giam) ? uu.giam : 'Giảm ' + String(uu.giam).replace(/^-/, '')) : '',   // chữ admin nhập: chỉ gắn dạng text
                  'Quà tặng: ' + (uu.qua || 'Loop báo chi tiết khi gọi lại')];
      dong = dong.filter(Boolean);
      dong.forEach(function (x) { h.appendChild(document.createElement('br')); h.appendChild(document.createTextNode(x)); });
    } else h.hidden = true;
    $('nutDat').disabled = false;
    $('baoDat').textContent = '';
    if (innerWidth < 960) $('dlNgay').scrollIntoView({ behavior: 'smooth', block: 'start' });
  };

  $('lichLui').onclick = function () { thang = new Date(thang.getFullYear(), thang.getMonth() - 1, 1); ve(); };
  $('lichToi').onclick = function () { thang = new Date(thang.getFullYear(), thang.getMonth() + 1, 1); ve(); };

  /* gửi yêu cầu */
  var tinZalo = function (f) {
    return 'Chào Loop Production, mình là ' + f.ten.value.trim() + ' (' + f.dt.value.trim() + '). Mình muốn đặt lịch ngày cưới ' + dep(chon) + '.' +
      (f.goi.value ? ' Gói quan tâm: ' + f.goi.value + '.' : '') + ' Chi nhánh: ' + f.chi_nhanh.value + '.' + (f.ghi.value.trim() ? ' Ghi chú: ' + f.ghi.value.trim() : '');
  };
  var quaZalo = function (f, truoc) {
    var nd = tinZalo(f), mo = function () {
      $('baoDat').textContent = (truoc || '') + 'Đã chép tin nhắn. Zalo đang mở: bạn dán (giữ ngón tay → Dán) rồi gửi cho Loop nhé ♡';
      window.open(C.zalo || 'https://zalo.me/0989022432', '_blank', 'noopener');
    };
    if (navigator.clipboard) navigator.clipboard.writeText(nd).then(mo, mo); else mo();
  };
  $('formDat').onsubmit = function (e) {
    e.preventDefault();
    var f = this, bao = $('baoDat'), ten = f.ten.value.trim(), dt = f.dt.value.replace(/[\s.-]/g, '');
    if (!chon) { bao.textContent = 'Bạn chọn ngày cưới trên lịch trước nhé.'; return; }
    if (!ten || !/^\+?\d{9,12}$/.test(dt)) { bao.textContent = 'Bạn điền giúp Loop họ tên và số điện thoại đúng nhé.'; return; }
    if (!coFb) { quaZalo(f); return; }
    var nut = $('nutDat'); nut.disabled = true; bao.textContent = 'Đang gửi…';
    var chuoi = function (x) { return { stringValue: String(x).slice(0, 500) }; };
    fetch(goc + 'yeu_cau?key=' + encodeURIComponent(fb.apiKey), {
      method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ fields: {
        ngay: chuoi(ma(chon)), ten: chuoi(ten.slice(0, 60)), dt: chuoi(dt), goi: chuoi(f.goi.value), chi_nhanh: chuoi(f.chi_nhanh.value),
        ghi: chuoi(f.ghi.value.trim()), trang_thai: chuoi('cho'), tao_luc: { timestampValue: new Date().toISOString() } } })
    }).then(function (r) {
      if (!r.ok) throw new Error(r.status);
      bao.textContent = 'Đã gửi yêu cầu đặt lịch ngày ' + dep(chon) + '. Loop sẽ gọi lại xác nhận sớm nhất ♡';
      f.reset();
    }).catch(function () {
      nut.disabled = false;
      quaZalo(f, 'Chưa gửi được qua web. ');
    });
  };

  /* tải ngày đã kín lịch + ưu đãi */
  ve();
  if (coFb) {
    $('lichGhi').textContent = 'Đang tải lịch…';
    fetch(goc + 'cong_khai/lich?key=' + encodeURIComponent(fb.apiKey)).then(function (r) { return r.ok ? r.json() : null; }).then(function (j) {
      $('lichGhi').textContent = '';
      if (!j || !j.fields) return;
      var v = giaTri({ mapValue: { fields: j.fields } });
      (v.da_dat || []).forEach(function (k) { D.da_dat[k] = 1; });
      if (v.uu_dai) D.uu_dai = v.uu_dai;
      if (v.ngay_thuong && v.ngay_thuong.length) D.ngay_thuong = v.ngay_thuong;
      D.rieng = v.rieng || {};
      ve();
      if (chon) chonNgay(chon);
    }).catch(function () { $('lichGhi').textContent = 'Chưa tải được lịch đã đặt, bạn vẫn gửi yêu cầu bình thường.'; });
  } else $('lichGhi').textContent = 'Loop xác nhận lịch trống khi gọi lại cho bạn.';
})();
