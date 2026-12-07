/* LAC demo site — progressive enhancement only. Plain deferred script, no modules. */

function setupSelect() {
  var root = document.getElementById("select");
  if (!root) return;
  var rows = Array.prototype.slice.call(root.querySelectorAll(".select-row"));
  if (!rows.length) return;
  var obs = document.getElementById("select-obs");
  var start = document.getElementById("select-start");
  var end = document.getElementById("select-end");
  var startLabel = document.getElementById("select-start-label");
  var endLabel = document.getElementById("select-end-label");
  var queryLabel = document.getElementById("select-query-label");

  function select(row) {
    rows.forEach(function (r) {
      r.setAttribute("aria-pressed", r === row ? "true" : "false");
    });
    var query = row.getAttribute("data-query");
    var startFrame = row.getAttribute("data-start-frame");
    var endFrame = row.getAttribute("data-end-frame");
    obs.setAttribute("src", row.getAttribute("data-obs"));
    obs.setAttribute("alt", "Robot observation at query " + query);
    start.setAttribute("src", row.getAttribute("data-start-img"));
    start.setAttribute("alt", "Predicted reference start frame " + startFrame);
    end.setAttribute("src", row.getAttribute("data-end-img"));
    end.setAttribute("alt", "Predicted reference end frame " + endFrame);
    startLabel.textContent = "f" + startFrame;
    endLabel.textContent = "f" + endFrame;
    queryLabel.textContent = query;
  }

  rows.forEach(function (row) {
    row.addEventListener("click", function () { select(row); });
  });

  select(root.querySelector('.select-row[aria-pressed="true"]') || rows[0]);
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

window.setupSelect = setupSelect;
window.setupVideos = setupVideos;

function setupGallery() {
  var root = document.querySelector(".gallery");
  if (!root) return;
  var human = root.querySelector("#gallery-human");
  var robot = root.querySelector("#gallery-robot");
  var humanToggle = human.parentElement.querySelector(".video-toggle");
  var robotToggle = robot.parentElement.querySelector(".video-toggle");
  var humanCaption = root.querySelector("#gallery-human-caption");
  var robotCaption = root.querySelector("#gallery-robot-caption");
  var note = root.querySelector("#gallery-note");
  var badge = root.querySelector("#gallery-badge");
  var honesty = root.querySelector("#gallery-honesty");
  var finePrint = document.querySelector("#gallery-fine-print");
  var tabs = Array.prototype.slice.call(root.querySelectorAll("[role=tab]"));
  var panels = Array.prototype.slice.call(root.querySelectorAll("[role=tabpanel]"));
  var currentHuman = human.getAttribute("src");
  var currentRobot = robot.getAttribute("src");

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

  function sync(video, button, playLabel, pauseLabel) {
    button.classList.toggle("is-playing", !video.paused);
    button.setAttribute("aria-label", video.paused ? playLabel : pauseLabel);
  }

  function syncAll() {
    sync(human, humanToggle, "Play human reference", "Pause human reference");
    sync(robot, robotToggle, "Play robot clip", "Pause robot clip");
  }

  function apply(autoplay) {
    var panel = activePanel();
    var method = pressed(panel, "data-method");
    var task = pressed(panel, "data-task");
    if (!panel || !method || !task) return;
    var methodKey = method.getAttribute("data-method");
    var group = panel.getAttribute("data-group-label");
    var taskLabel = task.textContent.trim();
    var methodLabel = method.textContent.trim();
    var humanSrc = task.getAttribute("data-video-human");
    var humanPoster = task.getAttribute("data-poster-human");
    var robotSrc = task.getAttribute("data-video-" + methodKey);
    var robotPoster = task.getAttribute("data-poster-" + methodKey);
    var isReal = task.getAttribute("data-real") === "true";
    var humanText = "Human";
    var robotText = methodLabel;

    humanCaption.textContent = humanText;
    robotCaption.textContent = robotText;
    human.setAttribute("aria-label", (isReal ? "" : "Placeholder ") +
      "Human reference: " + group + " · " + taskLabel + ".");
    robot.setAttribute("aria-label", isReal
      ? robotText + " robot clip: " + group + " · " + taskLabel + "."
      : "Placeholder robot clip: " + robotText + ".");
    if (badge) badge.hidden = isReal;
    if (honesty) honesty.hidden = isReal;
    if (finePrint) finePrint.hidden = isReal;

    if (currentHuman !== humanSrc) {
      human.pause();
      human.setAttribute("src", humanSrc);
      human.setAttribute("poster", humanPoster);
      human.load();
      currentHuman = humanSrc;
    }
    if (currentRobot !== robotSrc) {
      robot.pause();
      robot.setAttribute("src", robotSrc);
      robot.setAttribute("poster", robotPoster);
      robot.load();
      currentRobot = robotSrc;
    }

    syncAll();
    if (autoplay) {
      human.play().catch(function () {});
      robot.play().catch(function () {});
    }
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
    note.textContent = panel.getAttribute("data-group-note");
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

  humanToggle.addEventListener("click", function () {
    if (human.paused) human.play().catch(function () {});
    else human.pause();
  });
  robotToggle.addEventListener("click", function () {
    if (robot.paused) robot.play().catch(function () {});
    else robot.pause();
  });
  [human, robot].forEach(function (video) {
    video.addEventListener("play", syncAll);
    video.addEventListener("pause", syncAll);
  });

  apply(false);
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
  setupSelect();
  setupVideos();
  setupGallery();
  setupRail();
  setupReveal();
});
