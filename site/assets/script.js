const tetWishes = [
  "Chúc bạn năm mới bình an, nhiều niềm vui và nhiều điều hay để học!",
  "Chúc cả nhà một năm mạnh khỏe, nhiều tiếng cười và nhiều dịp quây quần!",
  "Mùng Một thong thả, cả năm hanh thông. Việc khó rồi cũng tìm ra cách!",
  "Chúc những dự định ấp ủ từ năm cũ sớm có ngày thành hình!",
  "Chúc năm mới có nhiều buổi sáng thong thả, cà phê ngon và những trang sách hay!",
  "Chúc code chạy ngay lần đầu, bug dễ tìm và cuối tuần được nghỉ thật!",
  "Chúc năm mới có thêm chuyện hay để kể, thêm nơi mới để đi và nhiều lý do để cười!",
  "Chúc năm mới mạng luôn khỏe, ổ đĩa còn trống và backup lúc nào cũng cứu được!",
];
let wishIndex = Math.floor(Math.random() * tetWishes.length);

function nextTetWish() {
  const message = tetWishes[wishIndex];
  wishIndex = (wishIndex + 1) % tetWishes.length;
  return message;
}

const snow = document.createElement("div");
snow.className = "snow";
snow.setAttribute("aria-hidden", "true");

function addParticle(className, text = "") {
  const particle = document.createElement("span");
  particle.className = className;
  particle.textContent = text;
  particle.style.setProperty("--x", Math.random() * 100 + "%");
  particle.style.setProperty("--duration", 10 + Math.random() * 10 + "s");
  particle.style.setProperty("--delay", -Math.random() * 20 + "s");
  snow.append(particle);
}

for (let i = 0; i < 16; i++) addParticle("flake", "❄");
for (let i = 0; i < 5; i++) {
  addParticle("petal mai");
  addParticle("petal dao");
}

document.body.append(snow);

const surfaces = document.querySelectorAll(
  "html, body, main, .header, .navbar, .content, .markdown, .home-notes, .post-list, .gallery, .footer, .footer__social"
);
for (const surface of surfaces) surface.classList.add("firework-area");

const fireworks = document.createElement("div");
fireworks.className = "fireworks";
fireworks.setAttribute("aria-hidden", "true");
document.body.append(fireworks);

const reducedMotion = window.matchMedia("(prefers-reduced-motion: reduce)");

const fallingLiXi = document.createElement("div");
fallingLiXi.className = "falling-li-xi";
fallingLiXi.innerHTML = `
  <button class="falling-packet" type="button"
          aria-label="Open a lì xì wish" aria-expanded="false" aria-controls="caught-wish">*</button>
  <button class="falling-packet" type="button"
          aria-label="Open a lì xì wish" aria-expanded="false" aria-controls="caught-wish">*</button>
  <div class="caught-wish" id="caught-wish" hidden>
    <p lang="vi" role="status"></p>
    <button type="button">[ close ]</button>
  </div>`;
document.body.append(fallingLiXi);

const caughtWish = fallingLiXi.querySelector(".caught-wish");
let caughtPacket = null;

function closeCaughtWish() {
  if (!caughtPacket) return;
  if (caughtWish.contains(document.activeElement)) {
    caughtPacket.focus({ preventScroll: true });
  }
  caughtPacket.setAttribute("aria-expanded", "false");
  caughtPacket = null;
  caughtWish.hidden = true;
}

function placeCaughtWish() {
  if (!caughtPacket) return;
  const packet = caughtPacket.getBoundingClientRect();
  const { offsetWidth: width, offsetHeight: height } = caughtWish;
  const edge = 8;
  const left = packet.left + (packet.width - width) / 2;
  caughtWish.style.left = Math.max(edge, Math.min(left, document.documentElement.clientWidth - width - edge)) + "px";
  const below = packet.bottom + edge;
  caughtWish.style.top = (below + height + edge <= window.innerHeight
    ? below
    : Math.max(edge, packet.top - height - edge)) + "px";
}

for (const packet of fallingLiXi.querySelectorAll(".falling-packet")) {
  packet.addEventListener("click", () => {
    const wasOpen = caughtPacket === packet;
    closeCaughtWish();
    if (wasOpen) return;
    caughtPacket = packet;
    packet.setAttribute("aria-expanded", "true");
    caughtWish.firstElementChild.textContent = nextTetWish();
    caughtWish.hidden = false;
    placeCaughtWish();
  });
}

caughtWish.querySelector("button").addEventListener("click", closeCaughtWish);
document.addEventListener("keydown", (event) => {
  if (event.key === "Escape") closeCaughtWish();
});
window.addEventListener("resize", placeCaughtWish);
reducedMotion.addEventListener("change", closeCaughtWish);

document.addEventListener("click", (event) => {
  if (reducedMotion.matches || !event.detail ||
      !event.target.classList?.contains("firework-area") ||
      document.getSelection()?.isCollapsed === false) return;

  const burst = document.createElement("div");
  burst.className = "firework";
  burst.style.left = event.clientX + "px";
  burst.style.top = event.clientY + "px";

  const symbols = "*+ox.:";
  const rotation = Math.random() * 2 * Math.PI;
  const count = 20;
  for (let i = 0; i < count; i++) {
    const angle = rotation + i * 2 * Math.PI / count;
    const radius = (i % 2 ? 48 : 76) + Math.random() * 16;
    const spark = document.createElement("span");
    spark.textContent = symbols[i % symbols.length];
    spark.style.setProperty("--dx", Math.round(Math.cos(angle) * radius) + "px");
    spark.style.setProperty("--dy", Math.round(Math.sin(angle) * radius) + "px");
    burst.append(spark);
  }

  if (fireworks.childElementCount >= 6) fireworks.firstElementChild.remove();
  fireworks.append(burst);
  setTimeout(() => burst.remove(), 900);
});
