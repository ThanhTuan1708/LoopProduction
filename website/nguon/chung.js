(function () {
  'use strict';
  var $ = function (id) { return document.getElementById(id); };
  /* thanh trên thu nhỏ khi cuộn */
  addEventListener('scroll', function () { $('top').classList.toggle('cuon', scrollY > 60); }, { passive: true });
  /* menu điện thoại */
  $('moMenu').onclick = function () { $('menuDt').classList.add('mo'); };
  $('dongMenu').onclick = function () { $('menuDt').classList.remove('mo'); };
  Array.prototype.forEach.call(document.querySelectorAll('#menuDt a'), function (a) { a.onclick = function () { $('menuDt').classList.remove('mo'); }; });
  /* ảnh bìa: điện thoại dọc dùng ảnh dọc; luân phiên 6 giây */
  var hinh = document.querySelectorAll('#bia figure'), cur = 0, hen;
  if (innerHeight > innerWidth) Array.prototype.forEach.call(hinh, function (f) { var i = f.querySelector('img'); i.src = i.getAttribute('data-dt'); });
  hinh.forEach(function (f, i) {
    var b = document.createElement('button'); b.type = 'button'; b.setAttribute('aria-label', 'Ảnh ' + (i + 1));
    b.onclick = function () { den(i); }; $('dot').appendChild(b);
  });
  function den(i) {
    hinh[cur].classList.remove('hien'); $('dot').children[cur].classList.remove('hien');
    cur = (i + hinh.length) % hinh.length;
    hinh[cur].classList.add('hien'); $('dot').children[cur].classList.add('hien');
    clearTimeout(hen); hen = setTimeout(function () { den(cur + 1); }, 6000);
  }
  den(0);
  /* hiện dần khi cuộn tới */
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (ds) { ds.forEach(function (d) { if (d.isIntersecting) { d.target.classList.add('thay'); io.unobserve(d.target); } }); }, { rootMargin: '0px 0px -8% 0px' });
    document.querySelectorAll('.hien-dan').forEach(function (e) { io.observe(e); });
  } else document.querySelectorAll('.hien-dan').forEach(function (e) { e.classList.add('thay'); });
  /* mở album (trang khách chạy cùng máy chủ với trang này): link -> mở luôn; mã -> hỏi máy chủ là link khách mời hay cô dâu chú rể */
  $('moAlbum').onsubmit = function (e) {
    e.preventDefault();
    var v = $('maAlbum').value.trim(), g = $('ghiAlbum'); g.classList.remove('loi');
    if (!v) { g.textContent = 'Bạn dán link hoặc mã album Loop đã gửi nhé.'; g.classList.add('loi'); return; }
    var m = /\/(k|c)\/([A-Za-z0-9_-]{6,40})/.exec(v);
    if (/^https?:\/\//i.test(v) && !m) { location.href = v; return; }
    var ma = m ? m[2] : v.replace(/[^A-Za-z0-9_-]/g, '');
    if (m && (/^https?:/i.test(v) === false || v.indexOf(location.host) !== -1)) { location.href = '/' + m[1] + '/' + ma; return; }
    if (m) { location.href = v; return; }
    g.textContent = 'Đang tìm album…';
    fetch('/api/trang?ma=' + encodeURIComponent(ma), { credentials: 'same-origin' }).then(function (r) { return r.json().then(function (d) { return [r.ok, d]; }); })
      .then(function (k) {
        if (!k[0]) throw new Error(k[1].loi_nhan || 'Không tìm thấy album.');
        location.href = '/' + (k[1].loai_link === 'cdcr' ? 'c' : 'k') + '/' + ma;
      }).catch(function (er) { g.textContent = (er && er.message && er.message.indexOf('JSON') === -1 ? er.message : 'Không mở được album: bạn dán nguyên link Loop đã gửi nhé.'); g.classList.add('loi'); });
  };
  /* form: gom thông tin, chép sẵn rồi mở Zalo (trang tĩnh, không lưu dữ liệu khách ở đâu) */
  $('form').onsubmit = function (e) {
    e.preventDefault();
    var f = this, ten = f.ten.value.trim(), dt = f.dt.value.trim();
    if (!ten || !dt) { $('bao').textContent = 'Bạn điền giúp Loop họ tên và số điện thoại nhé.'; return; }
    var nd = 'Chào Loop Production, mình là ' + ten + ' (' + dt + ').' + (f.ngay.value ? ' Ngày cưới: ' + f.ngay.value.trim() + '.' : '') +
             (f.goi.value ? ' Gói quan tâm: ' + f.goi.value + '.' : '') + (f.ghi.value.trim() ? ' Ghi chú: ' + f.ghi.value.trim() : '');
    var mo = function () { $('bao').textContent = 'Đã chép tin nhắn. Zalo đang mở: bạn dán (giữ ngón tay → Dán) rồi gửi cho Loop nhé ♡'; window.open('https://zalo.me/0989022432', '_blank', 'noopener'); };
    if (navigator.clipboard) navigator.clipboard.writeText(nd).then(mo, mo); else mo();
  };
})();
