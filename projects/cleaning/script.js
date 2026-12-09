(function () {
  "use strict";
  var menu = document.querySelector(".menu-toggle");
  var nav = document.getElementById("site-nav");
  function closeMenu() {
    if (!menu || !nav) return;
    menu.setAttribute("aria-expanded", "false");
    nav.classList.remove("is-open");
  }
  if (menu && nav) {
    menu.addEventListener("click", function () {
      var open = menu.getAttribute("aria-expanded") === "true";
      menu.setAttribute("aria-expanded", String(!open));
      nav.classList.toggle("is-open", !open);
    });
    nav.addEventListener("click", function (event) {
      if (event.target.closest("a")) closeMenu();
    });
    document.addEventListener("keydown", function (event) {
      if (event.key === "Escape") closeMenu();
    });
  }
  document.querySelectorAll("[data-service]").forEach(function (link) {
    link.addEventListener("click", function () {
      var select = document.getElementById("service-type");
      if (select) select.value = link.dataset.service;
    });
  });
  document.querySelectorAll("[data-email-form]").forEach(function (form) {
    form.addEventListener("submit", function (event) {
      event.preventDefault();
      var data = new FormData(form);
      var englishMessage = [
        "Cleaning quote request",
        "",
        "Name: " + data.get("name"),
        "Email: " + data.get("email"),
        "Service: " + data.get("service"),
        "Postcode: " + data.get("postcode"),
        "Approximate size: " + (data.get("size") || "Not specified"),
        "Preferred timing: " + (data.get("timing") || "Flexible"),
        "",
        "Notes: " + (data.get("message") || "No additional notes")
      ].join("\n");
      var russianMessage = [
        "Запрос расчёта стоимости уборки",
        "",
        "Имя: " + data.get("name"),
        "Электронная почта: " + data.get("email"),
        "Услуга: " + window.siteTranslate(data.get("service")),
        "Почтовый индекс: " + data.get("postcode"),
        "Примерный размер: " + (data.get("size") ? window.siteTranslate(data.get("size")) : "Не указан"),
        "Удобное время: " + (data.get("timing") ? window.siteTranslate(data.get("timing")) : "Можно согласовать"),
        "",
        "Примечания: " + (data.get("message") || "Нет дополнительных примечаний")
      ].join("\n");
      var ukrainianMessage = [
        "Запит кошторису на прибирання",
        "",
        "Ім'я: " + data.get("name"),
        "Електронна пошта: " + data.get("email"),
        "Послуга: " + window.siteTranslate(data.get("service")),
        "Поштовий індекс: " + data.get("postcode"),
        "Приблизний розмір: " + (data.get("size") ? window.siteTranslate(data.get("size")) : "Не вказано"),
        "Зручний час: " + (data.get("timing") ? window.siteTranslate(data.get("timing")) : "Можна узгодити"),
        "",
        "Примітки: " + (data.get("message") || "Немає додаткових приміток")
      ].join("\n");
      var currentLanguage = window.currentSiteLanguage ? window.currentSiteLanguage() : "en";
      var message = currentLanguage === "ru" ? russianMessage : currentLanguage === "uk" ? ukrainianMessage : englishMessage;
      var recipient = form.dataset.recipient || "hello@example.com";
      var subject = (currentLanguage === "ru" ? "Запрос расчёта уборки — " : currentLanguage === "uk" ? "Запит кошторису прибирання — " : "Cleaning quote request — ") + (data.get("name") || (currentLanguage === "ru" ? "Новый запрос" : currentLanguage === "uk" ? "Новий запит" : "New enquiry"));
      var status = form.querySelector("[data-form-status]");
      if (status) status.textContent = window.siteTranslate("Opening your email app with the quote request. Send the draft to contact the cleaning team.");
      location.href = "mailto:" + recipient + "?subject=" + encodeURIComponent(subject) + "&body=" + encodeURIComponent(message);
    });
  });
  document.querySelectorAll("[data-year]").forEach(function (element) {
    element.textContent = String(new Date().getFullYear());
  });
})();
