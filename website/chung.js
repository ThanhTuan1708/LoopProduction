/* Loop Production – JS chung cho mọi trang (khối nào không có trên trang thì bỏ qua). */
(function () {
  'use strict';
  var $ = function (id) { return document.getElementById(id); };

  /* chủ đề ảnh (chu-de.js): gắn nốt ảnh của chủ đề, dựng lại album trước khi gắn khung xem ảnh bên dưới.
     chu-de.js không tải được -> dùng ảnh mẫu, để bìa / banner (không có src trong HTML) không bị trống */
  if (window.CHU_DE) window.CHU_DE.quet();
  else Array.prototype.forEach.call(document.querySelectorAll('img[data-o]'), function (im) {
    if (im.getAttribute('data-dt-o')) im.setAttribute('data-dt', '/anh/' + im.getAttribute('data-dt-o') + '.jpg');
    if (!im.getAttribute('src')) im.src = '/anh/' + im.getAttribute('data-o') + '.jpg';
  });

  /* thanh trên thu nhỏ khi cuộn */
  var top = $('top');
  if (top) addEventListener('scroll', function () { top.classList.toggle('cuon', scrollY > 60); }, { passive: true });

  /* menu điện thoại: khoá cuộn trang khi mở, chạm link / Esc là đóng */
  if ($('moMenu')) {
    var menu = $('menuDt'), nutMo = $('moMenu');
    var datMenu = function (mo) {
      menu.classList.toggle('mo', mo); nutMo.setAttribute('aria-expanded', mo ? 'true' : 'false');
      document.documentElement.classList.toggle('khoa', mo);
      if (mo) $('dongMenu').focus();
    };
    nutMo.onclick = function () { datMenu(true); };
    $('dongMenu').onclick = function () { datMenu(false); nutMo.focus(); };
    Array.prototype.forEach.call(menu.querySelectorAll('a'), function (a) { a.addEventListener('click', function () { datMenu(false); }); });
    addEventListener('keydown', function (e) { if (e.key === 'Escape' && menu.classList.contains('mo')) datMenu(false); });
  }

  /* XEM ẢNH LỚN ngay trên trang (album "Tất cả khoảnh khắc" + dải Gallery):
     trước đây chạm ảnh là rời trang, mở tệp JPG trơn (điện thoại: màn hình đen, không có nút quay lại).
     Giờ: mở khung xem, vuốt / phím ← → để chuyển ảnh, nút Back của điện thoại là đóng. */
  var nhom = document.querySelectorAll('.luoi-tat, .bo-anh .dai, .bai-nd');
  if (nhom.length) {
    var hop = document.createElement('div');
    hop.className = 'xem'; hop.id = 'xemAnh'; hop.hidden = true;
    hop.setAttribute('role', 'dialog'); hop.setAttribute('aria-modal', 'true'); hop.setAttribute('aria-label', 'Xem ảnh lớn');
    hop.innerHTML = '<div class="xem-dem" aria-live="polite"></div>' +
      '<button class="xem-dong" type="button" aria-label="Đóng">×</button>' +
      '<button class="xem-lui" type="button" aria-label="Ảnh trước">‹</button>' +
      '<figure><img alt=""><figcaption></figcaption></figure>' +
      '<button class="xem-toi" type="button" aria-label="Ảnh sau">›</button>';
    document.body.appendChild(hop);
    var anhLon = hop.querySelector('img'), chuThich = hop.querySelector('figcaption'), dem = hop.querySelector('.xem-dem');
    var ds = [], vt = 0, daDay = false, nutTruoc = null;

    var hien = function (i) {
      vt = (i + ds.length) % ds.length;
      var a = ds[vt], nho = a.querySelector('img');
      anhLon.classList.remove('xong');
      anhLon.src = nho.currentSrc || nho.src;             // hiện ngay ảnh nhỏ đã tải, rồi thay bằng ảnh lớn
      var lon = new Image();
      lon.onload = function () { if (ds[vt] === a) { anhLon.src = lon.src; anhLon.classList.add('xong'); } };
      lon.src = a.href;
      anhLon.alt = nho.alt || '';
      chuThich.textContent = (nho.alt || '').replace(/ – Loop Production$/, '');
      dem.textContent = (vt + 1) + ' / ' + ds.length;
      [ds[vt - 1], ds[vt + 1]].forEach(function (b) { if (b) (new Image()).src = b.href; });   // tải trước ảnh kề bên
    };
    var mo = function (danhSach, i) {
      ds = danhSach; nutTruoc = document.activeElement;
      hop.hidden = false; document.documentElement.classList.add('khoa');
      hien(i);
      if (history.pushState) { history.pushState({ xemAnh: 1 }, ''); daDay = true; }
      hop.querySelector('.xem-dong').focus();
    };
    var dong = function (tuBack) {
      if (hop.hidden) return;
      hop.hidden = true; document.documentElement.classList.remove('khoa'); anhLon.removeAttribute('src');
      if (daDay && !tuBack) { daDay = false; history.back(); }
      daDay = false;
      if (nutTruoc && nutTruoc.focus) nutTruoc.focus();
    };
    addEventListener('popstate', function () { if (!hop.hidden) dong(true); });

    Array.prototype.forEach.call(nhom, function (g) {
      var cac = Array.prototype.slice.call(g.querySelectorAll('a[href$=".jpg"]'));
      cac.forEach(function (a, i) {
        a.addEventListener('click', function (e) {
          if (e.ctrlKey || e.metaKey || e.shiftKey) return;   // Ctrl+bấm: vẫn mở tab mới như thường
          e.preventDefault();
          var thay = cac.filter(function (b) { return b.offsetParent !== null; });   // bỏ ảnh đang ẩn (điện thoại)
          mo(thay, Math.max(0, thay.indexOf(a)));
        });
      });
    });
    hop.querySelector('.xem-dong').onclick = function () { dong(); };
    hop.querySelector('.xem-lui').onclick = function () { hien(vt - 1); };
    hop.querySelector('.xem-toi').onclick = function () { hien(vt + 1); };
    hop.addEventListener('click', function (e) { if (e.target === hop || e.target.tagName === 'FIGURE') dong(); });
    addEventListener('keydown', function (e) {
      if (hop.hidden) return;
      if (e.key === 'Escape') dong();
      else if (e.key === 'ArrowLeft') hien(vt - 1);
      else if (e.key === 'ArrowRight') hien(vt + 1);
    });
    /* vuốt trái / phải để chuyển ảnh, vuốt xuống để đóng */
    var x0 = null, y0 = null;
    hop.addEventListener('touchstart', function (e) { if (e.touches.length === 1) { x0 = e.touches[0].clientX; y0 = e.touches[0].clientY; } }, { passive: true });
    hop.addEventListener('touchend', function (e) {
      if (x0 === null) return;
      var dx = e.changedTouches[0].clientX - x0, dy = e.changedTouches[0].clientY - y0; x0 = null;
      if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy)) hien(vt + (dx < 0 ? 1 : -1));
      else if (dy > 90 && Math.abs(dy) > Math.abs(dx)) dong();
    }, { passive: true });
  }

  /* ảnh bìa trang chủ: điện thoại dọc dùng ảnh dọc; luân phiên 6 giây */
  var hinh = document.querySelectorAll('#bia figure');
  if (hinh.length) {
    var cur = 0, hen, dot = $('dot');
    if (innerHeight > innerWidth) Array.prototype.forEach.call(hinh, function (f) { var i = f.querySelector('img'); if (i.getAttribute('data-dt')) { i.src = i.getAttribute('data-dt'); if (window.LOOP_TAM) LOOP_TAM(i, i.src); } });
    Array.prototype.forEach.call(hinh, function (f, i) {
      var b = document.createElement('button'); b.type = 'button'; b.setAttribute('aria-label', 'Ảnh ' + (i + 1));
      b.onclick = function () { den(i); }; dot.appendChild(b);
    });
    var den = function (i) {
      hinh[cur].classList.remove('hien'); dot.children[cur].classList.remove('hien');
      cur = (i + hinh.length) % hinh.length;
      hinh[cur].classList.add('hien'); dot.children[cur].classList.add('hien');
      clearTimeout(hen); hen = setTimeout(function () { den(cur + 1); }, 6000);
    };
    den(0);
  }

  /* hiện dần khi cuộn tới */
  var cac = document.querySelectorAll('.hien-dan');
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (ds) { ds.forEach(function (d) { if (d.isIntersecting) { d.target.classList.add('thay'); io.unobserve(d.target); } }); }, { rootMargin: '0px 0px -8% 0px' });
    Array.prototype.forEach.call(cac, function (e) { io.observe(e); });
  } else Array.prototype.forEach.call(cac, function (e) { e.classList.add('thay'); });

  /* mở album (trang khách chạy cùng máy chủ): link -> mở; mã -> hỏi máy chủ là link khách mời hay cô dâu chú rể */
  if ($('moAlbum')) $('moAlbum').onsubmit = function (e) {
    e.preventDefault();
    var v = $('maAlbum').value.trim(), g = $('ghiAlbum'); g.classList.remove('loi');
    if (!v) { g.textContent = 'Bạn dán link hoặc mã album Loop đã gửi nhé.'; g.classList.add('loi'); return; }
    var m = /\/(k|c)\/([A-Za-z0-9_-]{6,40})/.exec(v), laLink = /^https?:\/\//i.test(v);
    if (laLink && (!m || v.indexOf(location.host) === -1)) { location.href = v; return; }
    if (m) { location.href = '/' + m[1] + '/' + m[2]; return; }
    var ma = v.replace(/[^A-Za-z0-9_-]/g, '');
    g.textContent = 'Đang tìm album…';
    fetch('/api/trang?ma=' + encodeURIComponent(ma), { credentials: 'same-origin' })
      .then(function (r) { return r.json().then(function (d) { return [r.ok, d]; }); })
      .then(function (k) {
        if (!k[0]) throw new Error(k[1].loi_nhan || 'Không tìm thấy album.');
        location.href = '/' + (k[1].loai_link === 'cdcr' ? 'c' : 'k') + '/' + ma;
      }).catch(function (er) {
        g.textContent = er && er.message && er.message.indexOf('JSON') === -1 ? er.message : 'Không mở được album: bạn dán nguyên link Loop đã gửi nhé.';
        g.classList.add('loi');
      });
  };

  /* 3 nút tròn nổi: nút Mạng xã hội mở / đóng hàng Zalo · TikTok · Facebook; bấm ra ngoài hoặc Esc là đóng */
  if ($('noiMxhNut')) {
    var noi = $('noi'), mxh = $('noiMxh'), mxhNut = $('noiMxhNut');
    var datMxh = function (mo) { mxh.hidden = !mo; mxhNut.setAttribute('aria-expanded', mo ? 'true' : 'false'); };
    mxhNut.onclick = function () { datMxh(mxh.hidden); };
    document.addEventListener('click', function (e) { if (!mxh.hidden && !noi.contains(e.target)) datMxh(false); });
    addEventListener('keydown', function (e) { if (e.key === 'Escape' && !mxh.hidden) { datMxh(false); mxhNut.focus(); } });
  }

  /* VIDEO (trang chủ, trang Sản phẩm): 2 tab TikTok / Facebook, mỗi tab hiện dần (nút "Xem thêm").
     Danh sách: data-video (xay.py: VIDEO, đã bỏ YouTube)
     + video admin thêm (window.LOOP_VIDEO_THEM, nếu có Firebase) đứng đầu. */
  var loaiVideo = function (url) {
    var m;
    if ((m = /tiktok\.com\/.*\/video\/(\d+)/.exec(url))) return { nhom: 'tiktok', id: m[1] };
    if (/youtu\.?be/.test(url)) return null;          // web không dùng video YouTube
    if (/facebook\.com|fb\.watch/.test(url)) return { nhom: 'facebook', doc: /\/reel/.test(url) };
    return null;
  };
  var khungVideo = function (v) {
    var url = typeof v === 'string' ? v : v.url, ten = typeof v === 'string' ? '' : (v.ten || ''), l = loaiVideo(url);
    if (!l) return null;
    var d = document.createElement('div'), f;
    d.className = 'vd vd-' + l.nhom + (l.nhom === 'tiktok' || l.doc ? ' doc' : '');
    var iframe = function (src) {
      f = document.createElement('iframe'); f.src = src; f.loading = 'lazy'; f.title = ten || 'Video Loop Production';
      f.allow = 'autoplay; clipboard-write; encrypted-media; picture-in-picture; web-share; fullscreen'; f.allowFullscreen = true;
      return f;
    };
    // ảnh bìa + nút phát: bấm mới tải trình phát (trang nhẹ, và vẫn xem được ảnh bìa nếu trình phát của mạng xã hội lỗi)
    var bia = function (src, duPhong, phat) {
      var nut = document.createElement('button');
      nut.type = 'button'; nut.className = 'vd-bia'; nut.setAttribute('aria-label', 'Phát video: ' + (ten || l.nhom));
      var anh = document.createElement('img'); anh.alt = ''; anh.loading = 'lazy'; anh.decoding = 'async';
      if (duPhong) anh.onerror = function () { anh.onerror = null; anh.src = duPhong; };
      anh.src = src;
      nut.appendChild(anh); nut.insertAdjacentHTML('beforeend', '<span class="vd-phat" aria-hidden="true"></span>');
      nut.onclick = function () { nut.replaceWith(iframe(phat)); };
      d.appendChild(nut);
    };
    if (l.nhom === 'tiktok') {
      var phatTT = 'https://www.tiktok.com/player/v1/' + l.id + '?autoplay=1&description=1&music_info=0&rel=0';
      if (v.bia) bia(v.bia, null, phatTT); else d.appendChild(iframe(phatTT.replace('autoplay=1&', '')));
    }
    else d.appendChild(iframe('https://www.facebook.com/plugins/video.php?show_text=false&width=560&href=' + encodeURIComponent(url)));
    var duoi = document.createElement('p');
    if (ten) { var t = document.createElement('span'); t.textContent = ten; duoi.appendChild(t); }
    var mo = document.createElement('a'); mo.href = url; mo.target = '_blank'; mo.rel = 'noopener';
    mo.textContent = l.nhom === 'tiktok' ? 'TikTok ↗' : 'Facebook ↗';
    duoi.appendChild(mo); d.appendChild(duoi);
    return d;
  };
  var nhomVd = 'tiktok', soVd = {}, BUOC = { tiktok: 4, facebook: 4 };
  var veVideo = function () {
    var ds = $('dsVideo'); if (!ds) return;
    var cac = [];
    try { cac = JSON.parse(ds.getAttribute('data-video') || '[]'); } catch (e) {}
    cac = (window.LOOP_VIDEO_THEM || []).concat(cac);
    var nhom = cac.filter(function (v) { var l = loaiVideo(typeof v === 'string' ? v : v.url); return l && l.nhom === nhomVd; });
    var so = soVd[nhomVd] || BUOC[nhomVd];
    ds.className = 'ds-video ds-' + nhomVd;
    ds.innerHTML = '';
    nhom.slice(0, so).forEach(function (v) { var k = khungVideo(v); if (k) ds.appendChild(k); });
    if ($('themVideo')) $('themVideo').parentNode.hidden = nhom.length <= so;
    document.querySelectorAll('.vd-tab button').forEach(function (b) {
      var co = cac.some(function (v) { var l = loaiVideo(typeof v === 'string' ? v : v.url); return l && l.nhom === b.getAttribute('data-nhom'); });
      b.hidden = !co; b.setAttribute('aria-selected', b.getAttribute('data-nhom') === nhomVd ? 'true' : 'false');
    });
  };
  document.querySelectorAll('.vd-tab button').forEach(function (b) {
    b.onclick = function () { nhomVd = b.getAttribute('data-nhom'); veVideo(); };
  });
  if ($('themVideo')) $('themVideo').onclick = function () { soVd[nhomVd] = (soVd[nhomVd] || BUOC[nhomVd]) + BUOC[nhomVd]; veVideo(); };
  veVideo();
  window.LOOP_VE_VIDEO = veVideo;

  /* PHONG CÁCH (trang Sản phẩm): bấm thẻ phong cách hoặc nút lọc -> chỉ hiện bộ ảnh có phong cách đó; ghi vào #pc=<mã> */
  var luoiDc = document.querySelector('#bo-anh .luoi-dc');
  if (luoiDc && document.querySelector('.pc-loc')) {
    var locPc = function (ma, cuon) {
      document.querySelectorAll('.pc-loc button, .pc-the').forEach(function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-pc') === ma ? 'true' : 'false'); });
      luoiDc.classList.remove('dang-loc'); void luoiDc.offsetWidth; luoiDc.classList.add('dang-loc');
      luoiDc.querySelectorAll('.dc').forEach(function (d) {
        var co = !ma || (' ' + (d.getAttribute('data-pc') || '') + ' ').indexOf(' ' + ma + ' ') >= 0;
        d.classList.toggle('pc-an', !co);
        if (co) d.classList.add('thay');
      });
      try { history.replaceState(null, '', ma ? '#pc=' + ma : location.pathname + location.search); } catch (e) {}
      if (cuon) { var l = document.querySelector('.pc-loc'); window.scrollTo({ top: l.getBoundingClientRect().top + window.pageYOffset - 70, behavior: 'smooth' }); }
    };
    document.querySelectorAll('.pc-loc button').forEach(function (b) { b.addEventListener('click', function () { locPc(b.getAttribute('data-pc'), false); }); });
    document.querySelectorAll('.pc-the').forEach(function (b) {
      b.addEventListener('click', function () { var ma = b.getAttribute('data-pc'); locPc(b.getAttribute('aria-pressed') === 'true' ? '' : ma, true); });
    });
    var dauPc = /#pc=([\w-]+)/.exec(location.hash);
    if (dauPc) setTimeout(function () { locPc(dauPc[1], true); }, 60);
  }

  /* PHIM CƯỚI của bộ ảnh: ảnh bìa của bộ + nút phát; bấm mới tải tệp video (.mp4) hoặc Facebook / TikTok */
  var phatPhim = function (k) {
    var url = k.getAttribute('data-video'), l = loaiVideo(url), ten = k.getAttribute('data-ten') || 'Phim cưới', o;
    if (/\.(mp4|webm)(\?|$)/i.test(url)) {
      o = document.createElement('video'); o.src = url; o.controls = true; o.autoplay = true; o.playsInline = true;
      var bia = k.querySelector('img'); if (bia) o.poster = bia.src;
    } else if (l) {
      o = document.createElement('iframe'); o.title = ten; o.allowFullscreen = true;
      o.allow = 'autoplay; clipboard-write; encrypted-media; picture-in-picture; web-share; fullscreen';
      o.src = l.nhom === 'tiktok' ? 'https://www.tiktok.com/player/v1/' + l.id + '?autoplay=1&rel=0'
        : 'https://www.facebook.com/plugins/video.php?autoplay=true&show_text=false&href=' + encodeURIComponent(url);
    } else return;
    k.replaceChildren(o); k.classList.add('dang-phat');
  };
  document.querySelectorAll('.phim-khung[data-video]').forEach(function (k) {
    var url = k.getAttribute('data-video'), l = loaiVideo(url);
    if (!url) return;
    if (l && (l.doc || l.nhom === 'tiktok')) k.classList.add('doc');
    var nut = k.querySelector('.phim-bia');
    if (nut) nut.onclick = function () { if (!document.documentElement.classList.contains('dang-sua')) phatPhim(k); };
    if (l) {
      var mo = document.createElement('p'); mo.className = 'phim-mo';
      mo.innerHTML = '<a target="_blank" rel="noopener"></a>';
      mo.firstChild.href = url; mo.firstChild.textContent = 'Xem trên ' + (l.nhom === 'tiktok' ? 'TikTok' : 'Facebook') + ' ↗';
      k.after(mo);
    }
  });

  /* CONTENT: kênh TikTok + trang Facebook, chỉ tải khi khách cuộn tới (mã nhúng của hai mạng xã hội khá nặng) */
  var nhung = function (o) {
    var loai = o.getAttribute('data-nhung'), url = o.getAttribute('data-url');
    o.classList.add('xong');
    if (loai === 'tiktok') {
      var ten = url.split('@')[1];
      o.innerHTML = '<blockquote class="tiktok-embed" cite="' + url + '" data-unique-id="' + ten + '" data-embed-type="creator" style="max-width:500px;min-width:288px">' +
        '<section><a target="_blank" rel="noopener" href="' + url + '?refer=creator_embed">@' + ten + '</a></section></blockquote>';
      var s = document.createElement('script'); s.async = true; s.src = 'https://www.tiktok.com/embed.js'; document.body.appendChild(s);
    } else if (loai === 'facebook') {
      var w = Math.max(280, Math.min(500, Math.round(o.clientWidth || 500)));
      o.innerHTML = '<iframe src="https://www.facebook.com/plugins/page.php?href=' + encodeURIComponent(url) + '&tabs=timeline&width=' + w +
        '&height=700&small_header=true&adapt_container_width=true&hide_cover=false&show_facepile=false" width="' + w + '" height="700" style="max-width:100%" ' +
        'scrolling="no" allowfullscreen allow="clipboard-write; encrypted-media; picture-in-picture; web-share" title="Trang Facebook Loop Production" loading="lazy"></iframe>';
    }
  };
  var cacNhung = document.querySelectorAll('.nhung[data-nhung]');
  if (cacNhung.length) {
    if ('IntersectionObserver' in window) {
      var ioN = new IntersectionObserver(function (ds) { ds.forEach(function (d) { if (d.isIntersecting) { ioN.unobserve(d.target); nhung(d.target); } }); }, { rootMargin: '400px 0px' });
      Array.prototype.forEach.call(cacNhung, function (o) { ioN.observe(o); });
    } else Array.prototype.forEach.call(cacNhung, nhung);
  }

  /* form liên hệ: trang tĩnh, KHÔNG lưu dữ liệu khách; gom tin nhắn, chép sẵn rồi mở Zalo */
  if ($('form')) $('form').onsubmit = function (e) {
    e.preventDefault();
    var f = this, ten = f.ten.value.trim(), dt = f.dt.value.trim();
    if (!ten || !dt) { $('bao').textContent = 'Bạn điền giúp Loop họ tên và số điện thoại nhé.'; return; }
    var nd = 'Chào Loop Production, mình là ' + ten + ' (' + dt + ').' + (f.ngay.value ? ' Ngày cưới: ' + f.ngay.value.trim() + '.' : '') +
             (f.goi.value ? ' Gói quan tâm: ' + f.goi.value + '.' : '') + (f.ghi.value.trim() ? ' Ghi chú: ' + f.ghi.value.trim() : '');
    var mo = function () { $('bao').textContent = 'Đã chép tin nhắn. Zalo đang mở: bạn dán (giữ ngón tay → Dán) rồi gửi cho Loop nhé ♡'; window.open((document.querySelector('a[href^="https://zalo.me/"]') || { href: 'https://zalo.me/0989022432' }).href, '_blank', 'noopener'); };
    if (navigator.clipboard) navigator.clipboard.writeText(nd).then(mo, mo); else mo();
  };
})();
