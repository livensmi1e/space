import PhotoSwipeLightbox from "./vendor/photoswipe/photoswipe-lightbox.esm.js";

const gallery = document.getElementById("gallery");
if (gallery) {
  new PhotoSwipeLightbox({
    gallery,
    children: "a",
    pswpModule: () => import("./vendor/photoswipe/photoswipe.esm.js"),
    bgOpacity: 0.8,
  }).init();
  gallery.classList.add("is-loading");
  gallery.querySelectorAll("img").forEach((image) => {
    if (image.complete) image.classList.add("is-loaded");
    else
      image.addEventListener("load", () => image.classList.add("is-loaded"), {
        once: true,
      });
  });
}
