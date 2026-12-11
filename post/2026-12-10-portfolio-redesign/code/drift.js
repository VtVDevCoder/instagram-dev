// Scroll 1/4 screen, wait until the layout
// settles, compare every element's edges.
const dl = after.left - before.left;
const dr = after.right - before.right;
// Sideways move = both edges shift the same
// way. Spins, zooms and progress bars move
// their edges apart, so they don't count.
const dx = Math.sign(dl) === Math.sign(dr)
  ? Math.min(Math.abs(dl), Math.abs(dr))
  : 0;
if (dx > 0.5) drift.set(el, total + dx);
// Fail: anything over 24 px of drift.
