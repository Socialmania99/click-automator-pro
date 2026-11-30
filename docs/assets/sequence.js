const form = document.getElementById('sequence');
const play = document.getElementById('play');
const interval = document.getElementById('interval');
const statusLine = document.getElementById('result');
const targets = [...document.querySelectorAll('.point')];
let timer = null;
play.disabled = false;
function finish(message) {
  clearTimeout(timer);
  timer = null;
  targets.forEach(target => target.classList.remove('lit'));
  interval.disabled = false;
  play.textContent = 'Play sequence';
  statusLine.textContent = message;
}
form.addEventListener('submit', event => {
  event.preventDefault();
  if (timer !== null) { finish('Preview stopped'); return; }
  interval.disabled = true;
  play.textContent = 'Stop preview';
  let index = 0;
  function tick() {
    if (index === targets.length) { finish('Cycle complete · 3 targets visited'); return; }
    targets.forEach((target, i) => target.classList.toggle('lit', i === index));
    index += 1;
    statusLine.textContent = 'Playing · target ' + index + ' of 3';
    timer = setTimeout(tick, Number(interval.value));
  }
  tick();
});
