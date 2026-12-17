// Run with node tests/carousel.test.cjs. Exercises carousel logic with a minimal DOM.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const source = fs.readFileSync('assets/site.js', 'utf8');
const start = source.indexOf("document.addEventListener('DOMContentLoaded',function(){");
const end = source.indexOf("document.addEventListener('DOMContentLoaded',function(){", start + 1);
assert(start >= 0 && end > start);

class Element {
  constructor() {
    this.events = {};
    this.attrs = {};
    this.style = {};
    this.classList = {add() {}};
  }
  addEventListener(name, fn) { (this.events[name] ||= []).push(fn); }
  emit(name, event = {}) { for (const fn of this.events[name] || []) fn(event); }
  setAttribute(name, value) { this.attrs[name] = value; }
  cloneNode() { return new Element(); }
  querySelectorAll() { return []; }
  getBoundingClientRect() { return {width: 200}; }
  contains(el) { return el === this; }
}

function setup(reduced) {
  const document = new Element(), window = new Element(), carousel = new Element();
  const track = new Element(), pause = new Element(), next = new Element(), prev = new Element();
  const motion = new Element(); motion.matches = reduced;
  const cards = Array.from({length: 4}, () => new Element());
  track.querySelectorAll = () => cards;
  track.insertBefore = () => {}; track.appendChild = () => {};
  const selectors = {'.blog-carousel-track': track, '.blog-carousel-pause': pause,
    '.blog-carousel-next': next, '.blog-carousel-prev': prev};
  carousel.querySelector = s => selectors[s];
  document.querySelector = () => carousel;
  let id = 0;
  const timeouts = new Map(), intervals = new Map();
  window.matchMedia = () => motion;
  window.setTimeout = fn => { timeouts.set(++id, fn); return id; };
  window.clearTimeout = id => timeouts.delete(id);
  window.setInterval = fn => { intervals.set(++id, fn); return id; };
  const flush = () => {
    let limit = 30;
    while (timeouts.size && limit-- > 0) {
      const [key, fn] = timeouts.entries().next().value;
      timeouts.delete(key); fn();
    }
    assert(limit > 0, 'timeout queue did not settle');
  };
  const tick = () => intervals.forEach(fn => fn());
  vm.runInNewContext(source.slice(start, end), {
    document, window, getComputedStyle: () => ({columnGap: '18px'})
  });
  document.emit('DOMContentLoaded');
  return {carousel, track, pause, next, prev, motion, flush, tick};
}

{
  const c = setup(true);
  assert.equal(c.pause.textContent, '▶');
  const initial = c.track.style.transform;
  c.tick(); c.flush(); assert.equal(c.track.style.transform, initial);
  c.next.emit('click'); c.flush(); assert.notEqual(c.track.style.transform, initial);
  c.pause.emit('click'); c.tick(); c.flush();
  assert.equal(c.pause.textContent, 'Ⅱ');
}
{
  const c = setup(false);
  const initial = c.track.style.transform;
  for (let i = 0; i < 12; i++) { c.next.emit('click'); c.flush(); }
  assert.equal(c.track.style.transform, initial, 'three full loops return to start');
  for (let i = 0; i < 10; i++) c.prev.emit('click');
  c.flush();
  c.carousel.emit('focusin', {relatedTarget: null, target: {matches: () => true}});
  assert.equal(c.pause.textContent, '▶');
  const pausedPosition = c.track.style.transform;
  c.tick(); c.flush(); assert.equal(c.track.style.transform, pausedPosition);
  c.pause.emit('click'); c.tick(); c.flush();
  assert.notEqual(c.track.style.transform, pausedPosition);
  c.motion.matches = true; c.motion.emit('change');
  assert.equal(c.pause.textContent, '▶');
}
console.log('Carousel logic tests passed.');
