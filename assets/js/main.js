/* LAC demo site — progressive enhancement only. Plain deferred script, no modules. */

function setupLocator(root) {
  var bracket = root.querySelector(".bracket");
  if (!bracket) return;
  var reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var states = [
    { start: 12, end: 38 },
    { start: 34, end: 58 },
    { start: 56, end: 82 }
  ];

  function place(state) {
    bracket.style.left = state.start + "%";
    bracket.style.width = (state.end - state.start) + "%";
  }

  var start = parseFloat(bracket.dataset.start);
  var end = parseFloat(bracket.dataset.end);
  if (!isNaN(start) && !isNaN(end)) place({ start: start, end: end });

  if (reduced) return;

  var index = 0;
  window.setInterval(function () {
    index = (index + 1) % states.length;
    place(states[index]);
  }, 5000);
}

function setupVideos() {
  var reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var videos = Array.prototype.slice.call(document.querySelectorAll("video[data-autoplay]"));

  videos.forEach(function (video) {
    var frame = video.parentElement;
    var button = frame.querySelector(".video-toggle");

    var poster = video.getAttribute("data-poster");
    if (poster && !video.getAttribute("poster")) {
      if ("IntersectionObserver" in window) {
        var posterObserver = new IntersectionObserver(function (entries) {
          entries.forEach(function (entry) {
            if (!entry.isIntersecting) return;
            video.setAttribute("poster", poster);
            posterObserver.unobserve(video);
          });
        }, { rootMargin: "800px 0px" });
        posterObserver.observe(video);
      } else {
        video.setAttribute("poster", poster);
      }
    }

    if (!button) return;

    var pauseLabel = button.getAttribute("aria-label") || "Pause video";
    var playLabel = pauseLabel.replace(/^Pause/, "Play");

    function sync() {
      button.classList.toggle("is-playing", !video.paused);
      button.setAttribute("aria-label", video.paused ? playLabel : pauseLabel);
    }

    button.addEventListener("click", function () {
      if (video.paused) {
        video.play().catch(function () {});
      } else {
        video.pause();
      }
    });

    video.addEventListener("play", sync);
    video.addEventListener("pause", sync);

    if (!reduced && "IntersectionObserver" in window) {
      new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            video.play().catch(function () {});
          } else {
            video.pause();
          }
        });
      }, { threshold: 0.35 }).observe(video);
    }

    sync();
  });

  if (!reduced) {
    window.addEventListener("load", function () {
      videos.forEach(function (video) {
        var rect = video.getBoundingClientRect();
        if (rect.top < window.innerHeight && rect.bottom > 0) {
          video.play().catch(function () {});
        }
      });
    });
  }
}

window.setupLocator = setupLocator;
window.setupVideos = setupVideos;

function setupGallery() {
  var root = document.querySelector(".gallery");
  if (!root) return;
  var video = root.querySelector("#gallery-video");
  var toggle = root.querySelector("#gallery-toggle");
  var caption = root.querySelector("#gallery-caption");
  var tabs = Array.prototype.slice.call(root.querySelectorAll("[role=tab]"));
  var panels = Array.prototype.slice.call(root.querySelectorAll("[role=tabpanel]"));

  function activePanel() {
    for (var i = 0; i < panels.length; i++) {
      if (!panels[i].hidden) return panels[i];
    }
    return panels[0];
  }

  function pressed(panel, attr) {
    return panel.querySelector(".gallery-option[" + attr + '][aria-pressed="true"]');
  }

  function setPressed(button) {
    var group = button.parentElement;
    Array.prototype.forEach.call(group.querySelectorAll(".gallery-option"), function (b) {
      b.setAttribute("aria-pressed", b === button ? "true" : "false");
    });
  }

  function sync() {
    toggle.classList.toggle("is-playing", !video.paused);
    toggle.setAttribute("aria-label", video.paused ? "Play selected clip" : "Pause selected clip");
  }

  function apply(autoplay) {
    var panel = activePanel();
    var method = pressed(panel, "data-method");
    var task = pressed(panel, "data-task");
    if (!panel || !method || !task) return;
    var key = method.getAttribute("data-method");
    var text = panel.getAttribute("data-group-label") + " · " +
      task.textContent.trim() + " · " + method.textContent.trim();
    caption.textContent = text;
    video.setAttribute("aria-label", "Placeholder: " + text + ".");
    video.pause();
    video.setAttribute("src", task.getAttribute("data-video-" + key));
    video.setAttribute("poster", task.getAttribute("data-poster-" + key));
    video.load();
    sync();
    if (autoplay) video.play().catch(function () {});
  }

  function activateTab(tab) {
    var current = pressed(activePanel(), "data-method");
    var methodKey = current ? current.getAttribute("data-method") : "lac";
    tabs.forEach(function (t) {
      t.setAttribute("aria-selected", t === tab ? "true" : "false");
    });
    panels.forEach(function (panel) {
      panel.hidden = panel.id !== tab.getAttribute("aria-controls");
    });
    var panel = activePanel();
    var method = panel.querySelector('[data-method="' + methodKey + '"]');
    if (method) setPressed(method);
    apply(false);
  }

  tabs.forEach(function (tab, index) {
    tab.addEventListener("click", function () { activateTab(tab); });
    tab.addEventListener("keydown", function (event) {
      var next = null;
      if (event.key === "ArrowRight") next = tabs[(index + 1) % tabs.length];
      if (event.key === "ArrowLeft") next = tabs[(index - 1 + tabs.length) % tabs.length];
      if (!next) return;
      event.preventDefault();
      next.focus();
      activateTab(next);
    });
  });

  Array.prototype.forEach.call(root.querySelectorAll(".gallery-option"), function (button) {
    button.addEventListener("click", function () {
      setPressed(button);
      apply(true);
    });
  });

  toggle.addEventListener("click", function () {
    if (video.paused) video.play().catch(function () {});
    else video.pause();
  });
  video.addEventListener("play", sync);
  video.addEventListener("pause", sync);
  video.addEventListener("ended", sync);

  sync();
}

window.setupGallery = setupGallery;

function setupRail() {
  var links = {};
  Array.prototype.forEach.call(document.querySelectorAll("#progress-rail a"), function (link) {
    links[link.getAttribute("href").slice(1)] = link;
  });

  var sections = Object.keys(links)
    .map(function (id) { return document.getElementById(id); })
    .filter(Boolean);

  if (!sections.length || !("IntersectionObserver" in window)) return;

  var current = null;
  var observer = new IntersectionObserver(function (entries) {
    entries.forEach(function (entry) {
      var link = links[entry.target.id] || null;
      if (entry.isIntersecting) {
        if (current) current.removeAttribute("aria-current");
        current = link;
        if (current) current.setAttribute("aria-current", "true");
      } else if (link && link === current) {
        link.removeAttribute("aria-current");
        current = null;
      }
    });
  }, { threshold: 0, rootMargin: "-20% 0px -55% 0px" });

  sections.forEach(function (section) { observer.observe(section); });
}

function setupReveal() {
  var reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (reduced || !("IntersectionObserver" in window)) return;

  var wraps = Array.prototype.slice.call(document.querySelectorAll(".section > .wrap"));
  wraps.forEach(function (wrap) { wrap.classList.add("reveal"); });

  var observer = new IntersectionObserver(function (entries) {
    entries.forEach(function (entry) {
      if (!entry.isIntersecting) return;
      entry.target.classList.add("is-visible");
      observer.unobserve(entry.target);
    });
  }, { threshold: 0.08 });

  wraps.forEach(function (wrap) { observer.observe(wrap); });
}

window.setupRail = setupRail;
window.setupReveal = setupReveal;

document.addEventListener("DOMContentLoaded", function () {
  var select = document.getElementById("select");
  if (select) setupLocator(select);
  setupVideos();
  setupGallery();
  setupRail();
  setupReveal();
});
