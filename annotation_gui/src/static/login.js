const loginTranslations = {
  en: {
    start: "Start",
    subtitle: "Enter a username to start an annotation session.",
    title: "SynthPAI Annotation",
    username: "Username",
  },
  zh: {
    start: "开始",
    subtitle: "输入用户名以开始标注。",
    title: "SynthPAI 标注",
    username: "用户名",
  },
};

let loginLang = localStorage.getItem("annotationLang") || "en";
const loginToggle = document.querySelector("#login-language-toggle");

function applyLoginLanguage() {
  document.documentElement.lang = loginLang === "zh" ? "zh" : "en";
  document.querySelectorAll("[data-i18n]").forEach((element) => {
    element.textContent = loginTranslations[loginLang][element.dataset.i18n];
  });
  loginToggle.textContent = loginLang === "zh" ? "English" : "中文";
}

loginToggle?.addEventListener("click", () => {
  loginLang = loginLang === "zh" ? "en" : "zh";
  localStorage.setItem("annotationLang", loginLang);
  applyLoginLanguage();
});

applyLoginLanguage();
