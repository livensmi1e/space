document.documentElement.classList.add("js");

// CSS animates a small, fixed set of decorative flakes.
const snow = document.querySelector(".snow") || document.createElement("div");
snow.className = "snow";
snow.setAttribute("aria-hidden", "true");
snow.replaceChildren();
for (let i = 0; i < 24; i++) {
  const flake = document.createElement("span");
  flake.className = "snowflake";
  flake.textContent = "❄";
  flake.style.setProperty("--x", `${Math.random() * 100}%`);
  flake.style.setProperty("--size", `${8 + Math.random() * 8}px`);
  flake.style.setProperty("--duration", `${10 + Math.random() * 10}s`);
  flake.style.setProperty("--delay", `${-Math.random() * 20}s`);
  flake.style.setProperty("--drift", `${Math.random() * 100 - 50}px`);
  snow.append(flake);
}
document.body.append(snow);

const menuButton = document.querySelector(".hamburger");
const menu = document.querySelector(".navbar");
menuButton?.setAttribute("aria-expanded", "false");
menuButton?.addEventListener("click", () => {
  const open = menu.classList.toggle("active");
  menuButton.classList.toggle("active", open);
  menuButton.setAttribute("aria-expanded", String(open));
});

document.querySelectorAll(".footer__social a").forEach((link) => {
  link.target = "_blank";
  link.rel = "noopener noreferrer";
});

const audio = document.getElementById("audio");
if (audio) {
  const button = document.getElementById("playBtn");
  const progress = document.getElementById("progress");
  const current = document.getElementById("current");
  const duration = document.getElementById("duration");
  const updateDuration = () => {
    if (!Number.isFinite(audio.duration)) return;
    progress.max = audio.duration;
    duration.textContent = Math.floor(audio.duration);
  };
  button.addEventListener("click", async () => {
    try {
      if (audio.paused) await audio.play();
      else audio.pause();
    } catch (error) {
      console.error("Unable to play audio:", error);
    }
  });
  audio.addEventListener("play", () => {
    button.textContent = "||";
  });
  audio.addEventListener("pause", () => {
    button.textContent = ">";
  });
  audio.addEventListener("ended", () => {
    button.textContent = ">";
  });
  audio.addEventListener("loadedmetadata", updateDuration);
  audio.addEventListener("timeupdate", () => {
    progress.value = audio.currentTime;
    current.textContent = Math.floor(audio.currentTime);
  });
  progress.addEventListener("input", () => {
    audio.currentTime = Number(progress.value);
  });
  updateDuration();
}
