(function () {
  "use strict";
  var toggle = document.querySelector("[data-language-toggle]");
  var englishTranslations = window.siteRussianTranslations || {};
  var languagePacks = {
    en: {
      title: englishTranslations.englishTitle,
      englishTitle: englishTranslations.englishTitle,
      description: englishTranslations.englishDescription,
      englishDescription: englishTranslations.englishDescription,
      strings: {},
      attributes: {}
    },
    ru: englishTranslations,
    uk: window.siteUkrainianTranslations || {}
  };
  var textNodes = [];
  var attributes = ["alt", "aria-label", "placeholder"];
  var language = "en";
  try {
    language = localStorage.getItem("fieldwork-language") || "en";
  } catch (error) {
    language = "en";
  }

  function collectText(node) {
    if (node.nodeType === Node.TEXT_NODE) {
      if (node.nodeValue.trim()) textNodes.push({ node: node, original: node.nodeValue });
      return;
    }
    if (node.nodeType !== Node.ELEMENT_NODE || node.matches("script, style, noscript")) return;
    Array.prototype.forEach.call(node.childNodes, collectText);
  }

  collectText(document.body);

  function translateText(original, targetLanguage) {
    var dictionary = languagePacks[targetLanguage] && languagePacks[targetLanguage].strings;
    var value = original.trim();
    var translated = dictionary && dictionary[value];
    if (targetLanguage === "en" || !dictionary || translated === undefined) return original;
    return original.replace(value, translated);
  }

  window.siteTranslate = function (text) {
    var pack = languagePacks[language];
    return pack && pack.strings && pack.strings[text] !== undefined ? pack.strings[text] : text;
  };
  window.currentSiteLanguage = function () {
    return language;
  };

  window.setSiteLanguage = function (targetLanguage) {
    language = languagePacks[targetLanguage] ? targetLanguage : "en";
    var translations = languagePacks[language] || {};
    document.documentElement.lang = language;
    textNodes.forEach(function (entry) {
      entry.node.nodeValue = translateText(entry.original, language);
    });
    document.querySelectorAll("*").forEach(function (element) {
      attributes.forEach(function (attribute) {
        var original = element.getAttribute("data-original-" + attribute);
        if (original === null && element.hasAttribute(attribute)) {
          original = element.getAttribute(attribute);
          element.setAttribute("data-original-" + attribute, original);
        }
        if (original === null) return;
        var translated = language !== "en" && translations.attributes
          ? translations.attributes[original]
          : null;
        element.setAttribute(attribute, translated || original);
      });
    });
    if (translations.title) document.title = language === "en" ? translations.englishTitle : translations.title;
    var description = document.querySelector('meta[name="description"]');
    if (description && translations.description) {
      description.content = language === "en" ? translations.englishDescription : translations.description;
    }
    if (toggle) {
      toggle.value = language;
      toggle.setAttribute("aria-label", language === "uk" ? "Оберіть мову сайту" : language === "ru" ? "Выберите язык сайта" : "Choose the site language");
    }
    try {
      localStorage.setItem("fieldwork-language", language);
    } catch (error) {
      // Language switching still works when browser storage is unavailable.
    }
    document.dispatchEvent(new CustomEvent("site-language-change", { detail: { language: language } }));
  };

  if (toggle) {
    toggle.addEventListener("change", function () {
      window.setSiteLanguage(toggle.value);
    });
  }
  window.setSiteLanguage(language);
})();
