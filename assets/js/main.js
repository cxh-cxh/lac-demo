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
    if (!button) return;

    var pauseLabel = button.getAttribute("aria-label") || "Pause video";

    function sync() {
      button.classList.toggle("is-playing", !video.paused);
      button.setAttribute("aria-label", video.paused ? "Play video" : pauseLabel);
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

document.addEventListener("DOMContentLoaded", function () {
  var select = document.getElementById("select");
  if (select) setupLocator(select);
  setupVideos();
});
