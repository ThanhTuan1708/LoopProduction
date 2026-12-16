/* CHỦ ĐỀ ẢNH: mỗi bộ ảnh cưới là một chủ đề của web (ảnh toàn trang + màu nhấn lấy từ ảnh).
   Mỗi lượt vào web chọn ngẫu nhiên một chủ đề (khác lượt trước) và giữ nguyên khi chuyển trang. Rời web quá
   D.phut phút thì lượt sau là lượt mới. Xem thử một chủ đề: thêm ?chu-de=<mã> vào đường dẫn.
   Chạy trong <head> (trước CSS) nên màu được đặt trước khi trang hiện ra. Mỗi ảnh trên web có data-o="<vị trí>":
   ảnh tải ngay (bìa, banner) không có src trong HTML, tệp này gắn src khi trình duyệt vừa đọc tới thẻ đó
   -> không tải thừa ảnh của chủ đề khác. Dữ liệu (D) do xay.py ghi vào đầu tệp chu-de.js. */
(function (D) {
  'use strict';
  if (!D || !D.ds || !D.ds.length) return;
  var KHOA = 'loop-chu-de', bay = new Date().getTime(), html = document.documentElement;
  var doc = function () {
    try { return JSON.parse(localStorage.getItem(KHOA)); } catch (e) {}
    try { return JSON.parse(sessionStorage.getItem(KHOA)); } catch (e) {}
    return null;
  };
  var ghi = function (v) {
    var s = JSON.stringify(v);
    try { localStorage.setItem(KHOA, s); return; } catch (e) {}
    try { sessionStorage.setItem(KHOA, s); } catch (e) {}
  };
  var tim = function (id) { for (var i = 0; i < D.ds.length; i++) if (D.ds[i].id === id) return D.ds[i]; return null; };

  /* chọn chủ đề (cách chọn do admin đặt ở tab "Chủ đề web"): ?chu-de=<mã> luôn thắng (xem thử) */
  var ep = /[?&]chu-de=([\w-]+)/.exec(location.search), cu = doc(), cd = ep && tim(ep[1]);
  var kho = D.ds;                                       // các chủ đề được dùng
  if (D.che_do === 'chon' && D.chon && D.chon.length) kho = D.ds.filter(function (c) { return D.chon.indexOf(c.id) >= 0; }) ;
  if (!kho.length) kho = D.ds;
  var trongKho = function (id) { for (var i = 0; i < kho.length; i++) if (kho[i].id === id) return kho[i]; return null; };
  if (!cd && D.che_do === 'co-dinh') cd = tim(D.co_dinh);
  if (!cd && D.che_do === 'theo-ngay') {                // mỗi ngày một chủ đề, lần lượt (ai vào trong ngày cũng thấy giống nhau)
    var d = new Date(), ngay = Math.floor((Date.UTC(d.getFullYear(), d.getMonth(), d.getDate())) / 86400000);
    cd = kho[ngay % kho.length];
  }
  if (!cd && cu && trongKho(cu.id) && bay - cu.t >= 0 && bay - cu.t < D.phut * 60000) cd = trongKho(cu.id);   // vẫn trong lượt cũ
  if (!cd) {
    var con = kho.filter(function (c) { return !cu || c.id !== cu.id; });
    if (!con.length) con = kho;
    cd = con[Math.floor(Math.random() * con.length)];
  }
  ghi({ id: cd.id, t: bay });

  /* màu */
  html.setAttribute('data-chu-de', cd.id);
  if (cd.mau) for (var k in cd.mau) if (cd.mau.hasOwnProperty(k)) html.style.setProperty('--' + k, cd.mau[k]);

  /* ảnh: vị trí "377A0805" -> ảnh lớn, "377A0805-nho" -> ảnh nhỏ của ảnh chủ đề gán cho vị trí đó */
  var duong = function (o) {
    var nho = /-nho$/.test(o), ma = nho ? o.slice(0, -4) : o, t = cd.o[ma];
    return t ? cd.goc + t + (nho ? '-nho' : '') + '.jpg' + (cd.v && cd.v[t] ? '?v=' + cd.v[t] : '') : '/anh/' + o + '.jpg';
  };   // cd.v: mã phiên bản ảnh mẫu (admin thay ảnh cùng tên -> đường dẫn đổi, bộ nhớ đệm không giữ ảnh cũ)
  /* tâm ảnh (vùng khuôn mặt, do tam_anh.py tìm): ảnh cắt kiểu cover vẫn giữ được mặt người */
  var datTam = function (im, u) {
    var t = cd.tam && cd.tam[String(u).split('?')[0].split('/').pop().replace(/(-nho)?\.jpg$/, '')];
    im.style.objectPosition = t ? t[0] + '% ' + t[1] + '%' : '';
  };
  window.LOOP_TAM = datTam;
  var anh = function (im) {
    if (im.getAttribute('data-o-xong')) return;
    im.setAttribute('data-o-xong', '1');
    var dt = im.getAttribute('data-dt-o'), u = duong(im.getAttribute('data-o'));
    if (dt) {                                   // ảnh bìa: màn hình dọc (điện thoại) dùng ảnh dọc
      im.setAttribute('data-dt', duong(dt));
      if (innerHeight > innerWidth) u = duong(dt);
    }
    if (im.getAttribute('src') !== u) im.src = u;
    datTam(im, u);
    if (cd.alt && im.alt) im.alt = cd.alt;      // chữ mô tả của ảnh mẫu không đúng với ảnh chủ đề khác
  };
  var thoat = function (s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); };
  var lien_ket = function (a) { a.href = duong(a.getAttribute('data-o')); };
  var xu_ly = function (n) {
    if (n.nodeType !== 1) return;
    if (n.tagName === 'IMG' && n.hasAttribute('data-o')) anh(n);
    else if (n.tagName === 'A' && n.hasAttribute('data-o')) lien_ket(n);
  };
  /* album "Tất cả khoảnh khắc": dựng lại bằng toàn bộ ảnh của chủ đề */
  var tat_ca = function () {
    var l = document.querySelector('.luoi-tat:not([data-co-dinh])');   // trang riêng của một đám cưới: giữ nguyên ảnh
    if (!l || l.getAttribute('data-o-xong') || !cd.tat) return;
    l.setAttribute('data-o-xong', '1');
    l.innerHTML = cd.tat.map(function (a) {
      return '<a href="' + cd.goc + a[0] + '.jpg" data-w="' + a[1] + '" data-h="' + a[2] + '"><img src="' + cd.goc + a[0] + '-nho.jpg" alt="' +
        thoat(cd.alt) + '" loading="lazy" decoding="async" width="' + a[1] + '" height="' + a[2] + '"></a>';
    }).join('');
  };
  var quet = function () {
    Array.prototype.forEach.call(document.querySelectorAll('img[data-o], a[data-o]'), xu_ly);
    tat_ca();
  };

  /* gắn ảnh ngay khi trình duyệt đọc tới thẻ (không chờ hết trang) */
  if ('MutationObserver' in window) {
    var mo = new MutationObserver(function (ds) {
      for (var i = 0; i < ds.length; i++) for (var j = 0; j < ds[i].addedNodes.length; j++) xu_ly(ds[i].addedNodes[j]);
    });
    mo.observe(html, { childList: true, subtree: true });
    document.addEventListener('DOMContentLoaded', function () { mo.disconnect(); });
  }
  document.addEventListener('DOMContentLoaded', quet);
  window.CHU_DE = { id: cd.id, ten: cd.ten, quet: quet, duong: duong };
})(window.LOOP_CHU_DE);
