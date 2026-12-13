// 出演予定：日付が過ぎたものを隠す。data-limit があれば、その件数だけ見せる。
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
    var empty = list.parentNode.querySelector('.schedule-empty');
    if (empty) empty.hidden = shown > 0;
  });
})();
