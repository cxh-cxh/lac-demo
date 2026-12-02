/* LAC demo site — progressive enhancement only. Plain deferred script, no modules. */

function setupLocator(root) {
  var bracket = root.querySelector(".bracket");
  if (!bracket) return;
  var timeline = bracket.parentElement;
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

window.setupLocator = setupLocator;

document.addEventListener("DOMContentLoaded", function () {
  var select = document.getElementById("select");
  if (select) setupLocator(select);
});
