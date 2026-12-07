(function () {
  var swPath = location.pathname.indexOf("/weeks/") !== -1 ? "../sw.js" : "sw.js";
  if ("serviceWorker" in navigator) {
    window.addEventListener("load", function () {
      navigator.serviceWorker.register(swPath).catch(function () {});
    });
  }

  var boxes = document.querySelectorAll(".day-check");
  boxes.forEach(function (box) {
    var key = box.getAttribute("data-key");
    try {
      box.checked = localStorage.getItem("brp2027-" + key) === "1";
    } catch (e) {}
    box.addEventListener("change", function () {
      try {
        localStorage.setItem("brp2027-" + key, box.checked ? "1" : "0");
      } catch (e) {}
      updateProgress();
    });
  });

  function countWeek(n) {
    var done = 0;
    for (var i = 0; i < 5; i++) {
      try {
        if (localStorage.getItem("brp2027-wk" + n + "-d" + i) === "1") done++;
      } catch (e) {}
    }
    return done;
  }

  function updateProgress() {
    document.querySelectorAll("[data-progress-for]").forEach(function (el) {
      var done = countWeek(el.getAttribute("data-progress-for"));
      el.textContent = done > 0 ? done + "/5" : "";
    });
  }

  updateProgress();
})();