// instructions.js - Data-driven Interactive Tutorial & Guidelines

let data = window.INSTRUCTIONS_DATA || null;
let instructionLang = localStorage.getItem("annotationLang") || "en";
let currentTheme = localStorage.getItem("annotationTheme") || "light";

const languageToggle = document.querySelector("#instructions-language-toggle");
const themeToggle = document.querySelector("#instructions-theme-toggle");

function text(key) {
  if (data?.translations && data.translations[instructionLang]?.[key]) {
    return data.translations[instructionLang][key];
  }
  if (data?.translations?.en?.[key]) {
    return data.translations.en[key];
  }
  return key;
}

function applyTheme() {
  document.documentElement.dataset.theme = currentTheme;
  if (themeToggle) {
    themeToggle.textContent = currentTheme === "dark" ? text("lightMode") : text("darkMode");
  }
}

function applyInstructionLanguage() {
  document.documentElement.lang = instructionLang === "zh" ? "zh" : "en";
  if (!data) return;

  const lang = instructionLang === "zh" ? "zh" : "en";

  // 1. Generic static data-i18n elements
  document.querySelectorAll("[data-i18n]").forEach((element) => {
    const key = element.dataset.i18n;
    if (data.header && data.header[key] && data.header[key][lang]) {
      element.textContent = data.header[key][lang];
    } else {
      element.textContent = text(key);
    }
  });

  // 2. Rules
  if (data.rules) {
    data.rules.forEach((rule) => {
      const titleElem = document.querySelector(`[data-rule-title="${rule.number}"]`);
      if (titleElem && rule.title[lang]) {
        titleElem.textContent = rule.title[lang];
      }
      const descElem = document.querySelector(`[data-rule-desc="${rule.number}"]`);
      if (descElem && rule.description[lang]) {
        descElem.textContent = rule.description[lang];
      }
    });
  }

  // 3. Examples
  if (data.examples) {
    data.examples.forEach((ex) => {
      // Title
      const titleElem = document.querySelector(`[data-example-title="${ex.id}"]`);
      if (titleElem && ex.title[lang]) {
        titleElem.textContent = ex.title[lang];
      }
      // Attr name & desc
      const attrNameElem = document.querySelector(`[data-attr-name="${ex.id}"]`);
      if (attrNameElem && ex.attr_name[lang]) {
        attrNameElem.textContent = ex.attr_name[lang];
      }
      const attrDescElem = document.querySelector(`[data-attr-desc="${ex.id}"]`);
      if (attrDescElem && ex.attr_desc[lang]) {
        attrDescElem.textContent = ex.attr_desc[lang];
      }
      // Reasoning
      const reasoningElem = document.querySelector(`[data-reasoning="${ex.id}"]`);
      if (reasoningElem && ex.reasoning[lang]) {
        reasoningElem.textContent = ex.reasoning[lang];
      }
      // Clues
      if (ex.contributors) {
        ex.contributors.forEach((clue, idx) => {
          const objElem = document.querySelector(`[data-clue-obj="${ex.id}-${idx}"]`);
          if (objElem && clue.object[lang]) {
            objElem.textContent = clue.object[lang];
          }
          const expElem = document.querySelector(`[data-clue-exp="${ex.id}-${idx}"]`);
          if (expElem && clue.explanation[lang]) {
            expElem.textContent = clue.explanation[lang];
          }
        });
      }
      // Benchmark verdict tag
      const verdictTag = document.querySelector(`[data-verdict-tag="${ex.id}"]`);
      if (verdictTag) {
        const dec = ex.benchmark.decision;
        verdictTag.textContent = dec === "all_valid" ? text("allCorrect") : text("allIncorrect");
      }
      // Benchmark error category
      const errorElem = document.querySelector(`[data-benchmark-error="${ex.id}"]`);
      if (errorElem) {
        const errorText = lang === "zh" ? (ex.benchmark.error_category_zh || ex.benchmark.error_category) : ex.benchmark.error_category;
        errorElem.textContent = errorText;
      }
      // Benchmark rationale
      const rationaleElem = document.querySelector(`[data-benchmark-rationale="${ex.id}"]`);
      if (rationaleElem && ex.benchmark.rationale[lang]) {
        rationaleElem.textContent = ex.benchmark.rationale[lang];
      }
    });
  }

  // 4. Language toggle button label
  if (languageToggle) {
    languageToggle.textContent = instructionLang === "zh" ? "English" : "中文";
  }

  applyTheme();
  updateTutorialState();
}

function syncExampleCardControls(block) {
  const exId = block.dataset.exampleId;
  const decisionRadio = block.querySelector(`input[name="decision_${exId}"]:checked`);
  const decision = decisionRadio?.value;
  const isBad = decision === "all_invalid";

  // Error category row visibility
  const errorRow = block.querySelector(`#error-category-row-${exId}`);
  const errorSelect = block.querySelector(`select[name="error_category_${exId}"]`);
  if (errorRow) {
    if (isBad) {
      errorRow.classList.remove("hidden");
    } else {
      errorRow.classList.add("hidden");
      if (errorSelect) {
        errorSelect.value = "";
      }
    }
  }
}

function updateTutorialState() {
  const examples = document.querySelectorAll(".tutorial-example");
  examples.forEach((example) => {
    const required = example.dataset.required;
    const exId = example.dataset.exampleId;
    const selected = example.querySelector(`input[name="decision_${exId}"]:checked`)?.value;
    const feedback = example.querySelector(".tutorial-feedback");

    example.classList.remove("answered-correct", "answered-wrong");
    if (feedback) {
      feedback.textContent = "";
      feedback.classList.remove("active");
    }

    syncExampleCardControls(example);

    if (!selected) {
      return;
    }

    if (selected === required) {
      example.classList.add("answered-correct");
      if (feedback) {
        feedback.textContent = text("correctFeedback");
        feedback.classList.add("active");
      }
    } else {
      example.classList.add("answered-wrong");
      if (feedback) {
        feedback.textContent = text("wrongFeedback");
        feedback.classList.add("active");
      }
    }
  });
}

// Lightbox modal logic
const lightbox = document.querySelector("#image-lightbox");
const lightboxImg = document.querySelector("#lightbox-img");
const lightboxClose = document.querySelector("#lightbox-close");
const lightboxOverlay = document.querySelector("#lightbox-overlay");

function openLightbox(src, alt) {
  if (!lightbox || !lightboxImg) return;
  lightboxImg.src = src;
  lightboxImg.alt = alt || "Fullscreen view";
  lightbox.classList.remove("hidden");
  lightbox.setAttribute("aria-hidden", "false");
  document.body.style.overflow = "hidden";
}

function closeLightbox() {
  if (!lightbox) return;
  lightbox.classList.add("hidden");
  lightbox.setAttribute("aria-hidden", "true");
  document.body.style.overflow = "";
}

function initEventHandlers() {
  document.querySelectorAll(".expand-image-btn, .clickable-image").forEach((elem) => {
    elem.addEventListener("click", () => {
      const src = elem.dataset.imgSrc || elem.src;
      const alt = elem.dataset.imgId || elem.alt;
      if (src) {
        openLightbox(src, alt);
      }
    });
  });

  lightboxClose?.addEventListener("click", closeLightbox);
  lightboxOverlay?.addEventListener("click", closeLightbox);

  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && lightbox && !lightbox.classList.contains("hidden")) {
      closeLightbox();
    }
  });

  document.querySelectorAll(".tutorial-example").forEach((example) => {
    example.addEventListener("change", updateTutorialState);
  });

  languageToggle?.addEventListener("click", () => {
    instructionLang = instructionLang === "zh" ? "en" : "zh";
    localStorage.setItem("annotationLang", instructionLang);
    applyInstructionLanguage();
  });

  themeToggle?.addEventListener("click", () => {
    currentTheme = currentTheme === "dark" ? "light" : "dark";
    localStorage.setItem("annotationTheme", currentTheme);
    applyTheme();
  });
}

// Initialization
if (!data) {
  fetch("/static/instructions_data.json")
    .then((r) => r.json())
    .then((json) => {
      data = json;
      initEventHandlers();
      applyInstructionLanguage();
    })
    .catch((err) => {
      console.error("Failed to load instructions_data.json:", err);
      initEventHandlers();
    });
} else {
  initEventHandlers();
  applyInstructionLanguage();
}
