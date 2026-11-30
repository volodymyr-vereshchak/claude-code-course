// Прогресс по чек-листам «Готово, когда» и скрытие панели. Всё хранится в localStorage этого браузера.
(function () {
  var PREFIX = "ccc:task:";
  function get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function set(k, v) { try { v === null ? localStorage.removeItem(k) : localStorage.setItem(k, v); } catch (e) {} }

  // чекбоксы на странице
  var boxes = document.querySelectorAll("article input[type=checkbox][data-key]");
  boxes.forEach(function (b) {
    if (get(PREFIX + b.dataset.key) === "1") b.checked = true;
    b.addEventListener("change", function () {
      set(PREFIX + b.dataset.key, b.checked ? "1" : null);
      savePage(); paint();
    });
  });

  // сводка по странице: сколько пунктов всего и сколько отмечено
  function savePage() {
    var art = document.querySelector("article[data-page]");
    if (!art || !boxes.length) return;
    var done = 0; boxes.forEach(function (b) { if (b.checked) done++; });
    set("ccc:page:" + art.dataset.page, done + "/" + boxes.length);
  }

  function paint() {
    var total = 0, full = 0;
    document.querySelectorAll(".toc .done[data-page]").forEach(function (el) {
      var v = get("ccc:page:" + el.dataset.page);
      var lesson = /^\d\d-/.test(el.dataset.page);
      if (lesson) total++;
      if (v) {
        var p = v.split("/");
        var isFull = p[0] === p[1] && p[1] !== "0";
        el.classList.toggle("full", isFull);
        if (lesson && isFull) full++;
      }
    });
    var bar = document.querySelector(".progress .bar span");
    var lbl = document.querySelector(".progress small");
    if (bar && total) {
      bar.style.width = Math.round((full / total) * 100) + "%";
      lbl.textContent = "Пройдено уроков: " + full + " из " + total;
    }
  }

  // кнопка скрытия панели
  var t = document.querySelector(".sb-toggle");
  if (t) t.addEventListener("click", function () {
    var h = document.documentElement;
    h.classList.toggle("sb-hidden");
    set("ccc:sidebar", h.classList.contains("sb-hidden") ? "hidden" : null);
  });

  // закрыть мобильное меню при переходе
  document.querySelectorAll(".toc a").forEach(function (a) {
    a.addEventListener("click", function () { var m = document.getElementById("menu-toggle"); if (m) m.checked = false; });
  });

  var active = document.querySelector(".toc a.active");
  if (active) active.scrollIntoView({ block: "center" });

  savePage(); paint();
})();
