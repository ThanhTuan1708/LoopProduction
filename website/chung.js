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
  var nhom = document.querySelectorAll('.luoi-tat, .bo-anh .dai');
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

    /* xem hết ảnh của một đám cưới / phong cách: tấm cuối là gợi ý phong cách khác (chép khối .pc-khac cuối trang) */
    var khac = document.querySelector('.pc-khac .pc-cua'), het = null;
    if (khac) {
      het = document.createElement('div'); het.className = 'xem-het'; het.hidden = true;
      het.innerHTML = '<p>Bạn đã xem hết ảnh. Thử ngắm phong cách khác nhé!</p><button type="button">Xem lại từ đầu</button>';
      het.querySelector('button').onclick = function () { hien(0); };
      hop.insertBefore(het, hop.firstChild);
    }
    var hien = function (i) {
      vt = i < 0 ? ds.length - 1 : i % (ds.length + (het ? 1 : 0));
      var laHet = vt === ds.length;
      hop.querySelector('figure').hidden = laHet;
      if (het) het.hidden = !laHet;
      if (laHet) {
        if (!het.querySelector('.pc-cua')) { het.insertBefore(khac.cloneNode(true), het.querySelector('button')); het.querySelector('.pc-cua').classList.add('thay'); }
        dem.textContent = 'Hết ảnh'; return;
      }
      var a = ds[vt], nho = a.querySelector('img');
      anhLon.classList.remove('xong');
      anhLon.src = nho.currentSrc || nho.src;             // hiện ngay ảnh nhỏ đã tải, rồi thay bằng ảnh lớn
      var lon = new Image();
      lon.onload = function () { if (ds[vt] === a) { anhLon.src = lon.src; anhLon.classList.add('xong'); } };
      lon.src = a.href;
      anhLon.alt = nho.alt || '';
      chuThich.textContent = (nho.alt || '').replace(/ – Loop Production$/, '');
      if (a.getAttribute('data-trang')) {                 // ảnh ở trang phong cách: dẫn về trọn bộ ảnh
        var lk = document.createElement('a'); lk.href = a.getAttribute('data-trang'); lk.textContent = 'Xem trọn bộ ảnh';
        chuThich.append(' · ', lk);
      }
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
      for (var n = 0; n < hinh.length && !hinh[cur].isConnected; n++) cur = (cur + 1) % hinh.length;      // slide vừa xoá trong /admin/
      hinh[cur].classList.add('hien'); dot.children[cur].classList.add('hien');
      clearTimeout(hen); hen = setTimeout(function () { den(document.body.classList.contains('sua-bat') ? cur : cur + 1); }, 6000);   // đang sửa trong /admin/: đứng yên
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

  /* lưới ảnh: hàng cuối đã gần đầy thì kéo cho bằng mép phải, chỉ có một hai ảnh thì giữ nguyên cỡ */
  var luoiAnh = document.querySelectorAll('.luoi-tat[data-co-dinh]');
  var canHangCuoi = function () {
    luoiAnh.forEach(function (l) {
      l.classList.remove('day');
      var a = l.lastElementChild, k = l.getBoundingClientRect();
      if (a && k.width) l.classList.toggle('day', (a.getBoundingClientRect().right - k.left) / k.width > .72);
    });
  };
  if (luoiAnh.length) { canHangCuoi(); addEventListener('resize', canHangCuoi); }

  /* các nút liên hệ nổi tạm ẩn khi nằm đè lên ô / ảnh phong cách, ảnh đoán phong cách và dòng kết quả (che mất chữ, bấm nhầm), cuộn qua là hiện lại */
  var noiLh = $('noi'), cacCua = document.querySelectorAll('.pc-cua, .pc-bia, .pc-cac-tam, .pc-kq'), catNoi = null;
  if (noiLh && cacCua.length) {
    catNoi = function () {
      var duoi = innerHeight - 10, tren = duoi - noiLh.offsetHeight, n = noiLh.getBoundingClientRect();
      noiLh.classList.toggle('cat', [].some.call(cacCua, function (c) { var r = c.getBoundingClientRect(); return r.bottom > tren && r.top < duoi && r.right > n.left && r.left < n.right; }));
    };
    catNoi(); setTimeout(function () { noiLh.classList.add('muot'); }, 60);       // lần đầu ẩn ngay, không loé lên
    addEventListener('scroll', catNoi, { passive: true }); addEventListener('resize', catNoi); addEventListener('load', catNoi);
  }

  /* PHONG CÁCH (trang Sản phẩm, trang từng phong cách, cuối trang bộ ảnh) */
  var cacO = Array.prototype.slice.call(document.querySelectorAll('.pc-o'));
  if (cacO.length) {
    var dangSuaWeb = function () { return document.body.classList.contains('sua-bat'); };      // đang sửa trong /admin/
    /* link cũ /san-pham/#pc=<mã> -> trang của phong cách */
    var pcCu = /#pc=([\w-]+)/.exec(location.hash), oCu = pcCu && document.querySelector('.pc-vao .pc-o[data-pc="' + pcCu[1] + '"]');
    if (oCu) location.replace(oCu.href);

    /* nhớ trong lượt xem này: phong cách đang theo dõi + đã xem -> cuối trang gợi ý phong cách chưa xem trước */
    var nhoPc = { xem: [], dang: '' }, biaPc = document.querySelector('.pc-bia[data-pc]');
    try { nhoPc = JSON.parse(sessionStorage.getItem('loop-phong-cach')) || nhoPc; } catch (e) {}
    if (biaPc) {
      nhoPc.dang = biaPc.getAttribute('data-pc');
      if (nhoPc.xem.indexOf(nhoPc.dang) < 0) nhoPc.xem.push(nhoPc.dang);
      try { sessionStorage.setItem('loop-phong-cach', JSON.stringify(nhoPc)); } catch (e) {}
    }
    var oAn = document.querySelector('.pc-khac .pc-o[hidden]'), oDang = document.querySelector('.pc-khac .pc-o[data-pc="' + nhoPc.dang + '"]');
    if (oAn && oDang && document.querySelector('.pc-bo a[href="' + oDang.getAttribute('href') + '"]')) { oAn.hidden = false; oDang.hidden = true; }
    cacO.forEach(function (o) {
      if (nhoPc.xem.indexOf(o.getAttribute('data-pc')) < 0) return;
      var da = document.createElement('span'); da.className = 'pc-da'; da.textContent = ' · đã xem'; o.querySelector('.pc-so').append(da);
      if (o.closest('.pc-khac')) o.parentNode.appendChild(o);
    });

    /* ô tự đổi ảnh: lần lượt từng ô (2 vòng rồi đứng yên), rê chuột thì ô đó lật nhanh */
    var doiAnh = function (o, ve) {
      var ds = Array.prototype.filter.call(o.querySelectorAll('.pc-anh img'), function (i) { return i.complete && i.naturalWidth; }), cu = o._vt || 0;
      if (ds.length < 2) return;
      var moi = o._vt = ve === 0 ? 0 : (cu + 1) % ds.length;
      if (moi) ds[moi].classList.add('hien');
      setTimeout(function () { if (o._vt === moi) ds.forEach(function (i, j) { if (j !== moi) i.classList.remove('hien'); }); }, moi ? 900 : 0);
    };
    var it = matchMedia('(prefers-reduced-motion: reduce)').matches || (navigator.connection && navigator.connection.saveData);
    if (!it && 'IntersectionObserver' in window) {
      var napO = function (o) {
        var k = o.querySelector('.pc-anh'); if (o._nap) return; o._nap = true;
        (k.getAttribute('data-them') || '').split('|').filter(Boolean).forEach(function (t) {
          var p = t.split(' '), i = document.createElement('img');
          i.alt = ''; i.decoding = 'async'; i.style.objectPosition = p[1] + '% ' + p[2] + '%'; i.src = p[0]; k.appendChild(i);
        });
      };
      var batDauO = function () {
        var io2 = new IntersectionObserver(function (ds) { ds.forEach(function (d) { d.target._trong = d.isIntersecting; if (d.isIntersecting) napO(d.target); }); }, { threshold: .3 });
        cacO.forEach(function (o) {
          io2.observe(o);
          if (!matchMedia('(hover: hover)').matches) return;
          o.addEventListener('mouseenter', function () { clearInterval(o._lat); o._re = true; o._lat = setInterval(function () { if (!dangSuaWeb()) doiAnh(o); }, 950); });
          o.addEventListener('mouseleave', function () { clearInterval(o._lat); o._re = false; doiAnh(o, 0); });
        });
        var luot = 0;
        setInterval(function () {
          if (document.hidden || dangSuaWeb()) return;
          var ds = cacO.filter(function (o) { return o._trong && !o._re && !o.hidden && (o._lan || 0) < 6; });
          if (!ds.length) return;
          var o = ds[luot++ % ds.length]; o._lan = (o._lan || 0) + 1; doiAnh(o);
        }, 1900);
      };
      if (document.readyState === 'complete') batDauO(); else addEventListener('load', batDauO);
    }

    /* "Chưa chắc mình hợp phong cách nào?": đếm ảnh khách chạm theo phong cách */
    var doan = document.querySelector('.pc-doan');
    if (doan) {
      doan.hidden = false;
      var kq = doan.querySelector('.pc-kq'), cacTam = Array.prototype.slice.call(doan.querySelectorAll('.pc-tam'));
      var tinh = function () {
        var dem = {}, cao = 0;
        cacTam.forEach(function (t) { if (t.getAttribute('aria-pressed') === 'true') { var m = t.getAttribute('data-pc'); dem[m] = (dem[m] || 0) + 1; cao = Math.max(cao, dem[m]); } });
        var nhat = cacO.filter(function (o) { return o.closest('.pc-vao') && cao && dem[o.getAttribute('data-pc')] === cao; });
        kq.replaceChildren();
        if (!nhat.length) return;
        if (nhat.length > 2) { kq.textContent = 'Gu của bạn khá rộng: chọn thêm một tấm nữa nhé.'; return; }
        kq.append(nhat.length > 1 ? 'Bạn hợp cả ' : 'Bạn nghiêng về ');
        nhat.forEach(function (o, i) {
          var a = document.createElement('a'); a.href = o.href; a.textContent = o.querySelector('.pc-ten').textContent.replace(/\s+/g, ' ').trim();
          if (i) kq.append(' lẫn ');
          kq.append(a);
        });
      };
      cacTam.forEach(function (t) { t.addEventListener('click', function () { t.setAttribute('aria-pressed', t.getAttribute('aria-pressed') === 'true' ? 'false' : 'true'); tinh(); if (catNoi) catNoi(); }); });
    }
  }
  /* chuyển cảnh giữa các trang (CHUYEN_CANH trong xay.py): bấm ô phong cách / thẻ bộ ảnh thì ô đó phóng to thành ảnh đầu của
     trang sau, bấm Quay lại thì ảnh thu về đúng ô đó; đi bằng link khác chỉ mờ dần */
  var oLon = null, datTen = function (sel, ten) { document.querySelectorAll(sel).forEach(function (x) { x.style.viewTransitionName = ten; }); };
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('.pc-o, .dc');
    oLon = a && (a.classList.contains('dc') ? a.querySelector('.o-anh') : a);
  });
  addEventListener('pageswap', function (e) {
    if (!e.viewTransition) return;
    var lui = e.activation && e.activation.navigationType === 'traverse';
    datTen('.pc-o, .dc .o-anh', '');
    datTen('.pc-bia, .banner', lui && scrollY < innerHeight ? '' : 'none');
    if (oLon && !lui) oLon.style.viewTransitionName = 'pc-lon';
  });

  /* PHIM CƯỚI của bộ ảnh: ảnh bìa của bộ + nút phát; bấm mới tải tệp video (.mp4) hoặc Facebook / TikTok */
  var loaiVideo = function (url) {
    var m;
    if ((m = /tiktok\.com\/.*\/video\/(\d+)/.exec(url))) return { nhom: 'tiktok', id: m[1] };
    if (/youtu\.?be/.test(url)) return null;          // web không dùng video YouTube
    if (/facebook\.com|fb\.watch/.test(url)) return { nhom: 'facebook', doc: /\/reel/.test(url) };
    return null;
  };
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
