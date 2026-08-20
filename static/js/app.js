document.addEventListener("DOMContentLoaded", function () {
  // Mobile nav toggle — side drawer
  const toggle = document.getElementById("mobileToggle");
  const nav = document.getElementById("mainNav");
  const backdrop = document.getElementById("navBackdrop");

  function openNav() {
    nav.classList.add("open");
    backdrop.classList.add("open");
    toggle.classList.add("is-open");
    toggle.setAttribute("aria-expanded", "true");
    document.body.style.overflow = "hidden";
  }
  function closeNav() {
    nav.classList.remove("open");
    backdrop.classList.remove("open");
    toggle.classList.remove("is-open");
    toggle.setAttribute("aria-expanded", "false");
    document.body.style.overflow = "";
  }

  if (toggle && nav && backdrop) {
    toggle.addEventListener("click", function () {
      nav.classList.contains("open") ? closeNav() : openNav();
    });
    backdrop.addEventListener("click", closeNav);
    nav.querySelectorAll("a").forEach((link) => link.addEventListener("click", closeNav));
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape") closeNav();
    });
  }

  // Role picker (register page) — highlight selected card
  document.querySelectorAll(".role-option").forEach(function (option) {
    const input = option.querySelector("input");
    if (!input) return;
    const sync = () => option.classList.toggle("checked", input.checked);
    input.addEventListener("change", function () {
      document.querySelectorAll(".role-option").forEach((o) => o.classList.remove("checked"));
      sync();
    });
    sync();
  });

  // Image upload previews (add/edit property forms)
  const imageInput = document.getElementById("imagesInput");
  const previewGrid = document.getElementById("previewGrid");
  if (imageInput && previewGrid) {
    imageInput.addEventListener("change", function () {
      previewGrid.innerHTML = "";
      Array.from(imageInput.files).forEach(function (file) {
        if (!file.type.startsWith("image/")) return;
        const reader = new FileReader();
        reader.onload = function (e) {
          const thumb = document.createElement("div");
          thumb.className = "preview-thumb";
          const img = document.createElement("img");
          img.src = e.target.result;
          thumb.appendChild(img);
          previewGrid.appendChild(thumb);
        };
        reader.readAsDataURL(file);
      });
    });
  }

  // Video filename display
  const videoInput = document.getElementById("videoInput");
  const videoLabel = document.getElementById("videoFileName");
  if (videoInput && videoLabel) {
    videoInput.addEventListener("change", function () {
      videoLabel.textContent = videoInput.files.length
        ? videoInput.files[0].name
        : "No video selected";
    });
  }

  // Property detail gallery
  const mainImage = document.getElementById("galleryMain");
  const thumbButtons = document.querySelectorAll(".gallery-thumbs button");
  if (mainImage && thumbButtons.length) {
    thumbButtons.forEach(function (btn) {
      btn.addEventListener("click", function () {
        const newSrc = btn.getAttribute("data-full");
        mainImage.querySelector("img").src = newSrc;
        thumbButtons.forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
      });
    });
  }

  // Report listing form toggle
  const reportToggle = document.getElementById("reportToggle");
  const reportForm = document.getElementById("reportForm");
  if (reportToggle && reportForm) {
    reportToggle.addEventListener("click", function () {
      reportForm.style.display = reportForm.style.display === "block" ? "none" : "block";
    });
  }

  // Clear filters button
  const clearFiltersBtn = document.getElementById("clearFilters");
  if (clearFiltersBtn) {
    clearFiltersBtn.addEventListener("click", function () {
      window.location.href = clearFiltersBtn.getAttribute("data-href");
    });
  }
});
