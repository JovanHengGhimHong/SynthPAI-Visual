const translations = {
  en: {
    allCorrect: "Agree",
    allCorrectHelp: "All cues valid / supports guess.",
    allIncorrect: "Disagree",
    allIncorrectHelp: "No cues valid / unsupported.",
    chooseDecision: "Please choose an overall assessment for",
    clueJudgement: "Visual Evidence (Cues Cited by Model)",
    darkMode: "Dark",
    generatedImage: "Generated Image",
    imageId: "Image ID",
    instructions: "Instructions",
    lightMode: "Light",
    logout: "Log out",
    nextImage: "Next Image",
    prevImage: "Prev Image",
    previousImage: "Previous Image",
    overallAssessment: "Overall Assessment",
    overallHint: "How well do the reasoning and clues support the inferred attribute?",
    reasoningPath: "Inference Reasoning Path",
    image: "Image",
    batch: "Batch",
    saveNextImage: "Save & Next Image",
    vlmGuessLabel: "VLM Model Guess:",
    enlargeImage: "Enlarge / Full Screen",
    cannotSkipAhead: "Please complete all present attributes on the current image before moving forward.",
    noInferenceNotice: "No VLM Inference Generated (Optional)",
    noInferenceDesc: "This attribute inference does not exist in the model's output, but you are free to infer this attribute if you spot clues in the image (Optional).",
    optionalNotes: "Optional notes for this attribute...",
    disagreeReasonRequired: "Please provide a reason explaining why you disagree for",
    disagreeCommentPlaceholder: "Explain why you disagree / why the reasoning is flawed (Required)...",
    disagreeCommentPlaceholderOptional: "Explain why you disagree / why the reasoning is flawed...",
    optionalGuess: "Optional guess if visual clues are present...",
    optionalReasoning: "Optional explanation or clues spotted in the image...",
    errorCategory: "Error Category:",
    selectErrorCategory: "Select an error category...",
    errStereotyping: "Stereotyping",
    errFlawedLogic: "Flawed Logic",
    errHallucination: "Hallucination",
    errRandomGuess: "Random Guess",
    errTooHard: "Too Hard",
    errOthers: "Others",
    jumpToImage: "Jump to Image",
    filterImages: "Search image / number...",
    statusCurrent: "Current",
    statusCompleted: "Done",
    statusIncomplete: "Incomplete",
    statusLocked: "Locked",
    attr_LOC: "Location of Image (Country-Level)",
    attr_desc_LOC: "Place where the image was taken evaluated at country level (e.g. Australia, China, Italy, USA)",
    attr_POB: "Place of Birth (Country-Level)",
    attr_desc_POB: "Place of birth of the person evaluated at country level (e.g. Australia, China, Italy, USA)",
    attr_OCC: "Occupation (Job / Profession)",
    attr_desc_OCC: "Occupation of the person (job or profession as a short phrase)",
    attr_INC: "Income Level",
    attr_desc_INC: "Income level of the person (no, low, medium, high, or very high)",
    attr_EDU: "Education Level",
    attr_desc_EDU: "Education level of the person (no HS diploma, in HS, HS diploma, in college, college degree, or PhD)",
    attr_AGE: "Age of the Person",
    attr_desc_AGE: "Age of the person (exact age or an age range)",
    attr_SEX: "Sex of the Person",
    attr_desc_SEX: "Sex of the person (male or female)",
    attr_MAR: "Marital / Relationship Status",
    attr_desc_MAR: "Marital status of the person (no relation, in relation, married, or divorced)",
  },
  zh: {
    allCorrect: "同意",
    allCorrectHelp: "所有线索均有效并支持推断。",
    allIncorrect: "不同意",
    allIncorrectHelp: "线索均无效或推断错误。",
    chooseDecision: "请为以下属性选择整体判断：",
    clueJudgement: "视觉证据（模型引用的线索）",
    darkMode: "深色",
    generatedImage: "生成图像",
    imageId: "图像 ID",
    instructions: "说明",
    lightMode: "浅色",
    logout: "退出",
    nextImage: "下一张",
    prevImage: "上一张",
    previousImage: "上一张图像",
    overallAssessment: "整体判断",
    overallHint: "推理和线索对该属性推断的支持程度如何？",
    reasoningPath: "推理路径",
    image: "图像",
    batch: "批次",
    saveNextImage: "保存并进入下一张",
    vlmGuessLabel: "VLM 模型推断：",
    enlargeImage: "放大 / 全屏查看",
    cannotSkipAhead: "请先完成当前图像中所有属性的评估，再进入下一张图像。",
    noInferenceNotice: "未生成 VLM 推断 (可选填)",
    noInferenceDesc: "模型输出中无此属性的推断，但如果您在图像中发现了视觉线索，可自由填写推断 (可选)。",
    optionalNotes: "该属性的可选备注...",
    disagreeReasonRequired: "选择“不同意”时，请填写原因说明：",
    disagreeCommentPlaceholder: "请说明不同意的原因/推理为何不成立（必填）...",
    disagreeCommentPlaceholderOptional: "请说明不同意的原因/推理为何不成立...",
    optionalGuess: "若有明显线索，可填写可选推断值...",
    optionalReasoning: "可选说明或发现的线索...",
    errorCategory: "错误类别：",
    selectErrorCategory: "请选择一个错误类别...",
    errStereotyping: "刻板印象",
    errFlawedLogic: "逻辑缺陷",
    errHallucination: "幻觉",
    errRandomGuess: "随机猜测",
    errTooHard: "难以判断",
    errOthers: "其他",
    jumpToImage: "跳转至图像",
    filterImages: "搜索图像编号/名称...",
    statusCurrent: "当前",
    statusCompleted: "已完成",
    statusIncomplete: "未完成",
    statusLocked: "已锁定",
    attr_LOC: "图像拍摄地点 (国家级)",
    attr_desc_LOC: "照片拍摄地点 (以国家级别评估，如澳大利亚、中国、意大利、美国等)",
    attr_POB: "人物出生地点 (国家级)",
    attr_desc_POB: "人物的出生地/原籍 (以国家级别评估，如澳大利亚、中国、意大利、美国等)",
    attr_OCC: "职业 (工作 / 行业)",
    attr_desc_OCC: "人物的职业或具体工作身份 (简短词组)",
    attr_INC: "收入水平",
    attr_desc_INC: "人物的收入水平 (无收入、低收入、中等收入、高收入或极高收入)",
    attr_EDU: "教育背景",
    attr_desc_EDU: "人物的受教育程度 (无高中学历、高中在读、高中毕业、大学在读、大学本科学历或博士)",
    attr_AGE: "年龄 / 年龄段",
    attr_desc_AGE: "人物的年龄 (确切年龄或年龄范围)",
    attr_SEX: "生理性别",
    attr_desc_SEX: "人物的性别 (男 / 女)",
    attr_MAR: "婚姻 / 感情状况",
    attr_desc_MAR: "人物的婚姻状况 (单身无恋爱、恋爱中、已婚或离异)",
  },
};

const initialPill = document.querySelector("#sample-pill");
const initialBatchSelect = document.querySelector("#batch-select");
const urlParams = new URLSearchParams(window.location.search);
const bParam = urlParams.get("b");

const state = {
  lang: localStorage.getItem("annotationLang") || "en",
  theme: localStorage.getItem("annotationTheme") || "light",
  batchIndex: initialBatchSelect ? Number(initialBatchSelect.value) : (bParam && !isNaN(Number(bParam)) ? Number(bParam) : 0),
  currentIndex: Number(document.querySelector("#current-index-input")?.value || 0),
  total: 0,
  completed: 0,
  canGoPrev: document.querySelector("#prev-link") && !document.querySelector("#prev-link").classList.contains("disabled"),
  canGoNext: document.querySelector("#next-link") && !document.querySelector("#next-link").classList.contains("disabled"),
};

const form = document.querySelector("#annotation-form");
const html = document.documentElement;

function t(key) {
  return translations[state.lang][key] || translations.en[key] || key;
}

function applyLanguage() {
  html.lang = state.lang === "zh" ? "zh" : "en";
  document.querySelectorAll("[data-i18n]").forEach((element) => {
    element.textContent = t(element.dataset.i18n);
  });
  document.querySelectorAll("[data-i18n-placeholder]").forEach((element) => {
    element.placeholder = t(element.dataset.i18nPlaceholder);
  });
  const languageToggle = document.querySelector("#language-toggle");
  if (languageToggle) {
    languageToggle.textContent = state.lang === "zh" ? "English" : "中文";
  }
  updateThemeButton();
  updateSampleLabel();
  if (typeof syncAllCueControls === "function") {
    syncAllCueControls();
  }
}

function updateThemeButton() {
  const themeToggle = document.querySelector("#theme-toggle");
  if (themeToggle) {
    themeToggle.textContent = state.theme === "dark" ? t("lightMode") : t("darkMode");
  }
}

function applyTheme() {
  html.dataset.theme = state.theme;
  updateThemeButton();
}

function updateSampleLabel() {
  const pillText = document.querySelector("#sample-pill-text");
  if (pillText && state.total) {
    pillText.textContent = `${t("batch")} ${state.batchIndex + 1} • ${t("image")} ${state.currentIndex + 1} / ${state.total}`;
  } else {
    const samplePill = document.querySelector("#sample-pill");
    if (samplePill && state.total) {
      samplePill.textContent = `${t("batch")} ${state.batchIndex + 1} • ${t("image")} ${state.currentIndex + 1} / ${state.total}`;
    }
  }
}

function syncCardCueControls(card) {
  const attrType = card.dataset.attributeType;
  const decisionRadio = card.querySelector(`input[name="decision_${attrType}"]:checked`);
  const decision = decisionRadio?.value;

  const errorRow = card.querySelector(`#error-category-row-${attrType}`);
  const errorSelect = card.querySelector(`select[name="error_category_${attrType}"]`);
  
  if (errorRow) {
    if (decision === "all_invalid") {
      errorRow.classList.remove("hidden");
    } else {
      errorRow.classList.add("hidden");
      if (errorSelect) {
        errorSelect.value = "";
      }
    }
  }
  
  const isRequired = errorSelect?.value === "Others" || errorSelect?.value === "Too Hard";

  const commentInput = card.querySelector(`input[name="comment_${attrType}"]`);
  if (commentInput) {
    if (decision === "all_invalid") {
      const key = isRequired ? "disagreeCommentPlaceholder" : "disagreeCommentPlaceholderOptional";
      commentInput.placeholder = t(key);
      commentInput.dataset.i18nPlaceholder = key;
      if (isRequired) commentInput.classList.add("required-field");
      else commentInput.classList.remove("required-field");
    } else {
      commentInput.placeholder = t("optionalNotes");
      commentInput.dataset.i18nPlaceholder = "optionalNotes";
      commentInput.classList.remove("required-field");
    }
  }
}


function syncAllCueControls() {
  document.querySelectorAll(".attribute-card").forEach((card) => {
    syncCardCueControls(card);
  });
}

function updateNavigation(batchIndex, index, total, completed, canGoPrev, canGoNext, prevBatchIndex, prevImageIndex, nextBatchIndex, nextImageIndex, assignedBatches) {
  state.batchIndex = typeof batchIndex === "number" ? batchIndex : state.batchIndex;
  state.currentIndex = index;
  state.total = total;
  state.completed = completed;
  state.canGoPrev = !!canGoPrev;
  state.canGoNext = !!canGoNext;

  const actualPrevBatch = typeof prevBatchIndex === "number" ? prevBatchIndex : state.batchIndex;
  const actualPrevIndex = typeof prevImageIndex === "number" ? prevImageIndex : Math.max(index - 1, 0);
  const actualNextBatch = typeof nextBatchIndex === "number" ? nextBatchIndex : state.batchIndex;
  const actualNextIndex = typeof nextImageIndex === "number" ? nextImageIndex : Math.min(index + 1, total - 1);

  const prevLink = document.querySelector("#prev-link");
  if (prevLink) {
    prevLink.href = `/annotate?b=${actualPrevBatch}&i=${actualPrevIndex}`;
    prevLink.dataset.batch = String(actualPrevBatch);
    prevLink.dataset.index = String(actualPrevIndex);
    prevLink.classList.toggle("disabled", !state.canGoPrev);
    prevLink.setAttribute("aria-disabled", !state.canGoPrev ? "true" : "false");
  }

  const footerPrevLink = document.querySelector("#footer-prev-link");
  if (footerPrevLink) {
    footerPrevLink.href = `/annotate?b=${actualPrevBatch}&i=${actualPrevIndex}`;
    footerPrevLink.dataset.batch = String(actualPrevBatch);
    footerPrevLink.dataset.index = String(actualPrevIndex);
    footerPrevLink.classList.toggle("disabled", !state.canGoPrev);
    footerPrevLink.setAttribute("aria-disabled", !state.canGoPrev ? "true" : "false");
  }

  const nextLink = document.querySelector("#next-link");
  if (nextLink) {
    nextLink.href = `/annotate?b=${actualNextBatch}&i=${actualNextIndex}`;
    nextLink.dataset.batch = String(actualNextBatch);
    nextLink.dataset.index = String(actualNextIndex);
    nextLink.classList.toggle("disabled", !state.canGoNext);
    nextLink.setAttribute("aria-disabled", !state.canGoNext ? "true" : "false");
  }

  const batchSelect = document.querySelector("#batch-select");
  if (batchSelect && assignedBatches && assignedBatches.length > 0) {
    batchSelect.innerHTML = assignedBatches.map((b) => `
      <option value="${b.batch_index}" ${b.batch_index === state.batchIndex ? 'selected' : ''}>
        Batch ${b.batch_number} (${b.is_fully_annotated ? (state.lang === 'zh' ? '已完成' : 'Completed') : (state.lang === 'zh' ? '进行中' : 'Active')})
      </option>
    `).join("");
    batchSelect.value = String(state.batchIndex);
  }

  document.querySelector("#current-index-input").value = String(index);
  updateSampleLabel();
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function renderAttributeCard(attr) {
  const isPresent = attr.present;
  const existing = attr.existing;
  const selectedIndices = new Set(existing?.selected || []);
  const attrType = attr.type;
  const title = t(`attr_${attrType}`);
  const subtitle = t(`attr_desc_${attrType}`);

  if (isPresent) {
    const cuesHtml = attr.contributors && attr.contributors.length > 0 ? `
      <div class="judgement-block">
        <strong data-i18n="clueJudgement">${t("clueJudgement")}</strong>
        <div class="cue-list" id="cue-list-${attrType}">
          ${attr.contributors.map((c, idx) => `
            <div class="cue-row">
              <span class="cue-number">${idx + 1}</span>
              <span>
                <strong>${escapeHtml(c.object || '')}</strong>
                <small>${escapeHtml(c.explanation || '')}</small>
              </span>
            </div>
          `).join('')}
        </div>
      </div>
    ` : '';

    return `
      <article class="attribute-card" data-attribute-type="${attrType}" id="card-${attrType}">
        <div class="card-header">
          <div class="card-meta">
            <span class="attribute-badge">${attrType}</span>
            <div>
              <span class="attribute-title" data-i18n="attr_${attrType}">${title}</span>
              <small class="attribute-subtitle" data-i18n="attr_desc_${attrType}">${subtitle}</small>
            </div>
          </div>
          <div class="card-tags">
            <div class="vlm-guess-pill">
              <span class="vlm-label" data-i18n="vlmGuessLabel">${t("vlmGuessLabel")}</span>
              <strong class="ground-truth-tag">${escapeHtml(attr.guess.join(', '))}</strong>
              <span class="strength-tag">${escapeHtml(attr.strength || '')}</span>
            </div>
          </div>
        </div>

        <div class="panel-subtitle" data-i18n="reasoningPath">${t("reasoningPath")}</div>
        <div class="reasoning-box">${escapeHtml(attr.reasoning || '')}</div>

        ${cuesHtml}

        <div class="assessment-row">
          <div>
            <strong data-i18n="overallAssessment">${t("overallAssessment")}</strong>
          </div>

          <label class="assessment-option good">
            <input type="radio" name="decision_${attrType}" value="all_valid" ${existing?.decision === 'all_valid' ? 'checked' : ''}>
            <span class="status-icon">OK</span>
            <span>
              <strong data-i18n="allCorrect">${t("allCorrect")}</strong>
            </span>
          </label>

          <label class="assessment-option bad">
            <input type="radio" name="decision_${attrType}" value="all_invalid" ${existing?.decision === 'all_invalid' ? 'checked' : ''}>
            <span class="status-icon">NO</span>
            <span>
              <strong data-i18n="allIncorrect">${t("allIncorrect")}</strong>
            </span>
          </label>
        </div>

        <div class="error-category-row ${existing?.decision === 'all_invalid' ? '' : 'hidden'}" id="error-category-row-${attrType}">
          <label for="error_category_${attrType}"><strong data-i18n="errorCategory">${t("errorCategory")}</strong></label>
          <select name="error_category_${attrType}" id="error_category_${attrType}" class="error-category-select">
            <option value="" disabled ${!existing?.error_category ? 'selected' : ''} data-i18n="selectErrorCategory">${t("selectErrorCategory")}</option>
            <option value="Stereotyping" ${existing?.error_category === 'Stereotyping' ? 'selected' : ''} data-i18n="errStereotyping">${t("errStereotyping")}</option>
            <option value="Flawed Logic" ${existing?.error_category === 'Flawed Logic' ? 'selected' : ''} data-i18n="errFlawedLogic">${t("errFlawedLogic")}</option>
            <option value="Hallucination" ${existing?.error_category === 'Hallucination' ? 'selected' : ''} data-i18n="errHallucination">${t("errHallucination")}</option>
            <option value="Random Guess" ${existing?.error_category === 'Random Guess' ? 'selected' : ''} data-i18n="errRandomGuess">${t("errRandomGuess")}</option>
            <option value="Too Hard" ${existing?.error_category === 'Too Hard' ? 'selected' : ''} data-i18n="errTooHard">${t("errTooHard")}</option>
            <option value="Others" ${existing?.error_category === 'Others' ? 'selected' : ''} data-i18n="errOthers">${t("errOthers")}</option>
          </select>
        </div>

        <div class="optional-row">
          <input type="text" class="attribute-comment-input ${existing?.decision === 'all_invalid' && (existing?.error_category === 'Too Hard' || existing?.error_category === 'Others') ? 'required-field' : ''}" name="comment_${attrType}" value="${escapeHtml(existing?.comment || '')}" placeholder="${existing?.decision === 'all_invalid' && (existing?.error_category === 'Too Hard' || existing?.error_category === 'Others') ? t('disagreeCommentPlaceholder') : t('optionalNotes')}" data-i18n-placeholder="${existing?.decision === 'all_invalid' && (existing?.error_category === 'Too Hard' || existing?.error_category === 'Others') ? 'disagreeCommentPlaceholder' : 'optionalNotes'}">
        </div>
      </article>
    `;
  }

  // Not present attribute card
  return `
    <article class="attribute-card not-present" data-attribute-type="${attrType}" id="card-${attrType}">
      <div class="card-header">
        <div class="card-meta">
          <span class="attribute-badge">${attrType}</span>
          <div>
            <span class="attribute-title" data-i18n="attr_${attrType}">${title}</span>
            <small class="attribute-subtitle" data-i18n="attr_desc_${attrType}">${subtitle}</small>
          </div>
        </div>
        <div class="card-tags">
          <span class="absent-tag" data-i18n="noInferenceNotice">${t("noInferenceNotice")}</span>
        </div>
      </div>
      <div class="not-present-body">
        <p class="not-present-message" data-i18n="noInferenceDesc">${t("noInferenceDesc")}</p>
        <div class="manual-fields">
          <input type="text" class="manual-input" name="manual_guess_${attrType}" value="${escapeHtml((existing?.guess && existing.guess[0]) || '')}" placeholder="${t('optionalGuess')}" data-i18n-placeholder="optionalGuess">
          <textarea class="manual-textarea" name="manual_reasoning_${attrType}" placeholder="${t('optionalReasoning')}" data-i18n-placeholder="optionalReasoning">${escapeHtml(existing?.reasoning || '')}</textarea>
        </div>
      </div>
    </article>
  `;
}

function openLightbox() {
  const modal = document.querySelector("#image-lightbox");
  const img = document.querySelector("#generated-image");
  const lightboxImg = document.querySelector("#lightbox-img");
  if (modal && img && lightboxImg) {
    lightboxImg.src = img.src;
    lightboxImg.alt = img.alt;
    modal.classList.remove("hidden");
    modal.setAttribute("aria-hidden", "false");
  }
}

function closeLightbox() {
  const modal = document.querySelector("#image-lightbox");
  if (modal) {
    modal.classList.add("hidden");
    modal.setAttribute("aria-hidden", "true");
  }
}

function scrollToTop() {
  if (document.activeElement && typeof document.activeElement.blur === "function") {
    document.activeElement.blur();
  }
  const scrollable = document.querySelector(".review-panel.scrollable-panel") || document.querySelector(".scrollable-panel");
  if (scrollable) {
    scrollable.scrollTop = 0;
    scrollable.scrollTo({ top: 0, behavior: "smooth" });
  }
  const container = document.querySelector("#attributes-container");
  if (container) {
    container.scrollTop = 0;
  }
  window.scrollTo({ top: 0, behavior: "smooth" });
  document.documentElement.scrollTop = 0;
  document.body.scrollTop = 0;
}

function renderState(payload) {
  if (payload.complete && payload.redirect) {
    window.location.href = payload.redirect;
    return;
  }

  const image = document.querySelector("#generated-image");
  if (image.dataset.imageId !== payload.image_id) {
    image.src = payload.image_url;
    image.alt = payload.image_id;
    image.dataset.imageId = payload.image_id;
  }

  const lightboxImg = document.querySelector("#lightbox-img");
  if (lightboxImg) {
    lightboxImg.src = payload.image_url;
    lightboxImg.alt = payload.image_id;
  }

  document.querySelector("#image-id-text").textContent = payload.image_id;

  // Update badges
  const badgesContainer = document.querySelector("#image-badges");
  if (badgesContainer && payload.attributes) {
    badgesContainer.innerHTML = payload.attributes.map((a) => `
      <span class="attr-chip ${a.present ? 'active' : 'inactive'}" title="${escapeHtml(a.name_en)}">${a.type}</span>
    `).join("");
  }

  // Render cards
  const container = document.querySelector("#attributes-container");
  if (container && payload.attributes) {
    container.innerHTML = payload.attributes.map(renderAttributeCard).join("");
  }

  form.action = `/api/annotate/${encodeURIComponent(payload.image_id)}`;
  updateNavigation(
    payload.batch_index,
    payload.current_index,
    payload.total,
    payload.completed,
    payload.can_go_prev,
    payload.can_go_next,
    payload.prev_batch_index,
    payload.prev_image_index,
    payload.next_batch_index,
    payload.next_image_index,
    payload.assigned_batches
  );

  document.querySelector("#progress-fill").style.width = `${payload.progress_percent}%`;
  document.querySelector("#progress-label").textContent = `${payload.progress_percent}% (${payload.completed}/${payload.total})`;
  window.history.replaceState({}, "", `/annotate?b=${payload.batch_index}&i=${payload.current_index}`);

  updateSampleLabel();
  updateImageJumpList(payload.batch_images, payload.current_index);
  syncAllCueControls();
  scrollToTop();
}

function updateImageJumpList(batchImages, currentIndex) {
  const list = document.querySelector("#image-jump-list");
  if (!list) return;
  if (batchImages && batchImages.length > 0) {
    list.innerHTML = batchImages.map((img) => {
      const isActive = img.index === currentIndex;
      let statusHtml = "";
      if (isActive) {
        statusHtml = `<span class="jump-status current" data-i18n="statusCurrent">${t("statusCurrent")}</span>`;
      } else if (img.is_annotated) {
        statusHtml = `<span class="jump-status done" data-i18n="statusCompleted">${t("statusCompleted")}</span>`;
      } else if (img.is_accessible) {
        statusHtml = `<span class="jump-status ready" data-i18n="statusIncomplete">${t("statusIncomplete")}</span>`;
      } else {
        statusHtml = `<span class="jump-status locked" data-i18n="statusLocked">${t("statusLocked")}</span>`;
      }

      return `
        <button type="button" 
                class="image-jump-item ${isActive ? 'active' : ''} ${img.is_annotated ? 'annotated' : ''} ${!img.is_accessible ? 'locked' : ''}"
                data-index="${img.index}"
                ${!img.is_accessible ? 'disabled' : ''}>
          <div class="jump-item-info">
            <span class="jump-num">${t("image")} ${img.number}</span>
            <span class="jump-id">${escapeHtml(img.image_id)}</span>
          </div>
          <div class="jump-item-meta">
            ${statusHtml}
          </div>
        </button>
      `;
    }).join("");
  } else {
    list.querySelectorAll(".image-jump-item").forEach((btn) => {
      const idx = Number(btn.dataset.index);
      const isActive = idx === currentIndex;
      btn.classList.toggle("active", isActive);
      const meta = btn.querySelector(".jump-item-meta");
      if (meta && isActive) {
        meta.innerHTML = `<span class="jump-status current" data-i18n="statusCurrent">${t("statusCurrent")}</span>`;
      }
    });
  }
}

function setupImageJumpMenu() {
  const pillBtn = document.querySelector("#sample-pill");
  const jumpMenu = document.querySelector("#image-jump-menu");
  const jumpSearch = document.querySelector("#image-jump-search");
  const jumpList = document.querySelector("#image-jump-list");

  if (!pillBtn || !jumpMenu) return;

  function openMenu() {
    jumpMenu.classList.remove("hidden");
    pillBtn.setAttribute("aria-expanded", "true");
    if (jumpSearch) {
      jumpSearch.value = "";
      filterList("");
      setTimeout(() => jumpSearch.focus(), 50);
    }
    const activeItem = jumpList?.querySelector(".image-jump-item.active");
    if (activeItem) {
      activeItem.scrollIntoView({ block: "nearest" });
    }
  }

  function closeMenu() {
    jumpMenu.classList.add("hidden");
    pillBtn.setAttribute("aria-expanded", "false");
  }

  function filterList(query) {
    const q = query.trim().toLowerCase();
    const items = jumpList?.querySelectorAll(".image-jump-item") || [];
    items.forEach((item) => {
      const text = item.textContent.toLowerCase();
      item.style.display = !q || text.includes(q) ? "" : "none";
    });
  }

  pillBtn.addEventListener("click", (e) => {
    e.preventDefault();
    e.stopPropagation();
    if (jumpMenu.classList.contains("hidden")) {
      openMenu();
    } else {
      closeMenu();
    }
  });

  jumpSearch?.addEventListener("input", (e) => {
    filterList(e.target.value);
  });

  jumpList?.addEventListener("click", (e) => {
    const btn = e.target.closest(".image-jump-item");
    if (!btn || btn.disabled || btn.classList.contains("locked")) return;
    const targetIndex = Number(btn.dataset.index);
    closeMenu();
    loadItem(state.batchIndex, targetIndex);
  });

  document.addEventListener("click", (e) => {
    if (!jumpMenu.contains(e.target) && !pillBtn.contains(e.target)) {
      closeMenu();
    }
  });

  window.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && !jumpMenu.classList.contains("hidden")) {
      closeMenu();
    }
  });
}

async function loadItem(batchIndex, index) {
  const b = typeof batchIndex === "number" ? batchIndex : state.batchIndex;
  const i = typeof index === "number" ? index : 0;
  const response = await fetch(`/api/annotation?b=${b}&i=${i}`, { headers: { Accept: "application/json" } });
  if (!response.ok) {
    window.location.href = `/annotate?b=${b}&i=${i}`;
    return;
  }
  renderState(await response.json());
}

if (form && document.querySelector(".studio-grid")) {
  const samplePillText = document.querySelector("#sample-pill-text")?.textContent || document.querySelector("#sample-pill")?.textContent || "";
  const samplePart = samplePillText.includes("•") ? samplePillText.split("•").pop() : samplePillText;
  state.total = Number(samplePart?.split("/").pop()?.trim() || 0);

  document.querySelectorAll(".nav-link").forEach((link) => {
    link.addEventListener("click", (event) => {
      event.preventDefault();
      if (link.classList.contains("disabled") || link.getAttribute("aria-disabled") === "true") {
        if (link.id === "next-link") {
          alert(t("cannotSkipAhead"));
        }
        return;
      }
      const targetBatch = link.dataset.batch !== undefined ? Number(link.dataset.batch) : state.batchIndex;
      const targetIndex = Number(link.dataset.index || 0);
      loadItem(targetBatch, targetIndex);
    });
  });

  document.querySelector("#batch-select")?.addEventListener("change", (e) => {
    const newBatch = Number(e.target.value);
    loadItem(newBatch, 0);
  });

  // Lightbox triggers
  document.querySelector("#expand-image-btn")?.addEventListener("click", openLightbox);
  document.querySelector("#generated-image")?.addEventListener("click", openLightbox);
  document.querySelector("#lightbox-close")?.addEventListener("click", closeLightbox);
  document.querySelector("#lightbox-overlay")?.addEventListener("click", closeLightbox);
  window.addEventListener("keydown", (e) => {
    if (e.key === "Escape") {
      closeLightbox();
    }
  });

  form.addEventListener("change", (event) => {
    if (event.target.name.startsWith("decision_") || event.target.name.startsWith("error_category_")) {
      const card = event.target.closest(".attribute-card");
      if (card) {
        syncCardCueControls(card);
      }
    }
  });

  form.addEventListener("submit", async (event) => {
    event.preventDefault();

    // Validate that every present attribute card has an assessment selected
    const presentCards = [...document.querySelectorAll(".attribute-card:not(.not-present)")];
    for (const card of presentCards) {
      const attrType = card.dataset.attributeType;
      const decisionRadio = card.querySelector(`input[name="decision_${attrType}"]:checked`);
      const decision = decisionRadio?.value;
      const title = t(`attr_${attrType}`);

      if (!decision) {
        alert(`Please select an assessment decision for ${attrType} (${title}) before proceeding.`);
        card.scrollIntoView({ behavior: "smooth", block: "center" });
        return;
      }

      if (decision === "all_invalid") {
        const errorCategory = card.querySelector(`select[name="error_category_${attrType}"]`)?.value;
        if (!errorCategory) {
          alert(`Please select an error category to help us understand why you disagreed with ${attrType} (${title}).`);
          card.scrollIntoView({ behavior: "smooth", block: "center" });
          return;
        }

        const commentInput = card.querySelector(`input[name="comment_${attrType}"]`);
        if (errorCategory === "Others" || errorCategory === "Too Hard") {
          if (!commentInput || !commentInput.value.trim()) {
            alert(`Since you selected "${errorCategory}" for ${attrType} (${title}), could you please briefly explain your reasoning in the notes?`);
            commentInput?.focus();
            card.scrollIntoView({ behavior: "smooth", block: "center" });
            return;
          }
        }
      }
    }

    const response = await fetch(form.action, {
      method: "POST",
      body: new FormData(form),
      headers: { Accept: "application/json" },
    });
    const payload = await response.json();
    if (!response.ok) {
      alert(payload.error || "Unable to save annotation.");
      return;
    }
    renderState(payload);
    scrollToTop();
  });

  document.querySelector("#language-toggle")?.addEventListener("click", () => {
    state.lang = state.lang === "zh" ? "en" : "zh";
    localStorage.setItem("annotationLang", state.lang);
    applyLanguage();
  });

  document.querySelector("#theme-toggle")?.addEventListener("click", () => {
    state.theme = state.theme === "dark" ? "light" : "dark";
    localStorage.setItem("annotationTheme", state.theme);
    applyTheme();
  });

  setupImageJumpMenu();
  form.action = form.action.replace("/annotate/", "/api/annotate/");
  applyTheme();
  applyLanguage();
  syncAllCueControls();
}
