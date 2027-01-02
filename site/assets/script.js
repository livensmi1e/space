const snow = document.createElement("div");
snow.className = "snow";
snow.setAttribute("aria-hidden", "true");

for (let i = 0; i < 16; i++) {
  const flake = document.createElement("span");
  flake.textContent = "❄";
  flake.style.setProperty("--x", Math.random() * 100 + "%");
  flake.style.setProperty("--duration", 10 + Math.random() * 10 + "s");
  flake.style.setProperty("--delay", -Math.random() * 20 + "s");
  snow.append(flake);
}
document.body.append(snow);
