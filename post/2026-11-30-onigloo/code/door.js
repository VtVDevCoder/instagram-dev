// tunnel edge as an angle on the dome
const edge = (r, v) => {
  const y = r * Math.sin(v);
  if (y >= TR) return 0;
  const w = Math.sqrt(TR * TR - y * y);
  return Math.asin(w / (r * Math.cos(v)));
};

// blocks hug the tunnel instead of
// leaving a gap around the door
if (mid > 0) U0 = (r, v) => edge(r, v);
else         U1 = (r, v) => -edge(r, v);
