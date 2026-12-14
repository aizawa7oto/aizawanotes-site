// 出演予定：日付が過ぎたものを隠す。data-limit があれば、その件数だけ見せる。data-added から2週間は NEW を付ける。
// 予定は schedule/index.html と index.html（トップ）に、近い順に書く。
(function () {
  var now = new Date();
  var today = now.getFullYear() * 10000 + (now.getMonth() + 1) * 100 + now.getDate();
  document.querySelectorAll('.schedule').forEach(function (list) {
    var limit = parseInt(list.getAttribute('data-limit') || '0', 10);
    var shown = 0;
    list.querySelectorAll('[data-date]').forEach(function (item) {
      var d = parseInt(item.getAttribute('data-date').replace(/-/g, ''), 10);
      var keep = d >= today && (!limit || shown < limit);
      item.hidden = !keep;
      if (keep) shown++;
    });
    // 新しく載せた行（data-added="YYYY-MM-DD"）には、載せた日から2週間 NEW を付ける
    list.querySelectorAll('[data-added]').forEach(function (item) {
      var a = item.getAttribute('data-added').split('-');
      var added = new Date(+a[0], +a[1] - 1, +a[2]);
      var days = (new Date(now.getFullYear(), now.getMonth(), now.getDate()) - added) / 86400000;
      var title = item.querySelector('.schedule-title');
      if (days >= 0 && days < 14 && title && !title.querySelector('.new-mark')) {
        title.insertAdjacentHTML('afterbegin', '<span class="new-mark">NEW</span>');
      }
    });
    var empty = list.parentNode.querySelector('.schedule-empty');
    if (empty) empty.hidden = shown > 0;
  });
})();

// チラシ：サムネイルを押すと、ページの上に大きく表示する（閉じるのは×・背景・Esc）
(function () {
  var links = document.querySelectorAll('a.flyer');
  if (!links.length || typeof HTMLDialogElement === 'undefined') return;
  var dlg = document.createElement('dialog');
  dlg.className = 'flyer-dialog';
  dlg.innerHTML = '<button type="button" class="flyer-close" aria-label="閉じる">×</button><img alt="">';
  document.body.appendChild(dlg);
  var img = dlg.querySelector('img');
  dlg.addEventListener('click', function (e) { if (e.target !== img) dlg.close(); });
  links.forEach(function (a) {
    a.addEventListener('click', function (e) {
      e.preventDefault();
      img.src = a.getAttribute('href');
      img.alt = (a.querySelector('img') || {}).alt || '';
      dlg.showModal();
    });
  });
})();
