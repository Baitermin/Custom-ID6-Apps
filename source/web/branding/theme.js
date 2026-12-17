// Display-only palette. The factory action stays in the native MTools flow.
const id6Palette = Object.freeze({
  Bronze: "#E5A365", "Motorsport Red": "#FF525C", "Electric Blue": "#48ADFF",
  "Deep Purple": "#AE89FF", "Emerald Green": "#43D397", "Ice White": "#EDF5FF",
  "Golden Amber": "#FFBE3F", "Factory Orange": "#FF5500"
});
function id6Accent(value, target) {
  if (!/^#[a-f0-9]{6}$/i.test(value)) return;
  target.style.setProperty("--accent", value);
  const [r,g,b] = value.slice(1).match(/../g).map(x => parseInt(x,16)/255)
    .map(x => x <= .04045 ? x/12.92 : ((x+.055)/1.055)**2.4);
  target.style.setProperty("--accent-text", .2126*r+.7152*g+.0722*b > .179 ? "#050505" : "#fff");
}
// No substitute logo. Show the mask only once a genuine master has loaded.
function id6Logo(element, path) {
  const logo = new Image();
  logo.onload = () => {
    element.style.aspectRatio = logo.width + " / " + logo.height;
    element.style.mask = 'url("' + path + '") center / contain no-repeat';
    element.style.backgroundColor = "var(--accent)";
    element.hidden = false;
  };
  logo.src = path;
}
