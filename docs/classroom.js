// Always navigate directly to Apple. A blocked or failed count never delays the link.
function storeClick(event) {
  if (!event.isTrusted || event.defaultPrevented ||
      (event.type === 'auxclick' && event.button !== 1) ||
      location.origin !== 'https://emerytech.github.io' ||
      !/^\/bluebird-docucam\/(index\.html)?$/.test(location.pathname) ||
      navigator.globalPrivacyControl || navigator.doNotTrack === '1') return;
  const link = event.target.closest?.('a[data-store]');
  if (!link || link.hostname !== 'apps.apple.com') return;
  fetch('https://ets3d.com/api/docucam/download-clicks?placement=' + link.dataset.store, {
    method:'POST', mode:'cors', credentials:'omit', keepalive:true, referrerPolicy:'no-referrer'
  }).catch(() => {});
}
document.addEventListener('click', storeClick);
document.addEventListener('auxclick', storeClick);

// This lesson runs on the sample image only. Draw in image coordinates at every zoom.
const byId = id => document.getElementById(id);
const lesson = byId('lesson');
const paper = byId('paper');
const canvas = paper.querySelector('canvas');
const ctx = canvas.getContext('2d');
const hint = lesson.querySelector('figcaption');
const intro = hint.textContent;
let scale = 1, drawing = null;
function zoom(value) {
  scale = Math.max(1, Math.min(3, value));
  paper.style.transform = 'scale(' + scale + ')';
  byId('zoom').textContent = scale + '×';
  byId('out').disabled = scale === 1;
  byId('in').disabled = scale === 3;
}
function circle(visible) {
  byId('mark').classList.toggle('active', visible);
  byId('circle').setAttribute('aria-pressed', String(visible));
}
function pen(enabled) {
  canvas.classList.toggle('enabled', enabled);
  byId('pen').setAttribute('aria-pressed', String(enabled));
  hint.textContent = enabled ? 'Draw on the page. Tap the pen again to finish.' : intro;
}
function reset() {
  zoom(1);
  pen(false);
  circle(false);
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  byId('try').querySelector('span').textContent = 'Try the demo';
}
byId('in').onclick = () => zoom(scale + 0.5);
byId('out').onclick = () => zoom(scale - 0.5);
byId('circle').onclick = () => circle(!byId('mark').classList.contains('active'));
byId('pen').onclick = () => pen(!canvas.classList.contains('enabled'));
byId('reset').onclick = reset;
byId('try').onclick = () => {
  if (byId('try').querySelector('span').textContent === 'Reset demo') return reset();
  zoom(1.5);
  circle(true);
  hint.textContent = 'Try the pen to mark another detail.';
  byId('try').querySelector('span').textContent = 'Reset demo';
  lesson.scrollIntoView({block:'nearest'});
  byId('pen').focus({preventScroll:true});
};
function point(event) {
  const r = canvas.getBoundingClientRect();
  return [(event.clientX-r.left)*canvas.width/r.width, (event.clientY-r.top)*canvas.height/r.height];
}
ctx.strokeStyle = '#1661eb';
ctx.lineWidth = 10;
ctx.lineJoin = ctx.lineCap = 'round';
canvas.onpointerdown = event => {
  if (event.button !== 0 || drawing !== null) return;
  drawing = event.pointerId;
  canvas.setPointerCapture(drawing);
  ctx.beginPath();
  ctx.moveTo(...point(event));
};
canvas.onpointermove = event => {
  if (event.pointerId !== drawing) return;
  ctx.lineTo(...point(event));
  ctx.stroke();
};
canvas.onlostpointercapture = () => { drawing = null; };
lesson.querySelector('.tools').hidden = hint.hidden = byId('try').hidden = false;
