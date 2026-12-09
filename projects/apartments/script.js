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

  var now = new Date();
  var today = new Date(now.getTime() - now.getTimezoneOffset() * 60000).toISOString().slice(0, 10);
  document.querySelectorAll('input[name="arrival"]').forEach(function (arrival) {
    var departure = arrival.form && arrival.form.elements.namedItem("departure");
    if (!departure) return;
    arrival.min = today;
    departure.min = today;
    arrival.addEventListener("change", function () {
      departure.min = arrival.value || today;
      if (departure.value && departure.value <= arrival.value) departure.value = "";
    });
  });

  var params = new URLSearchParams(location.search);
  ["arrival", "departure", "guests", "stay"].forEach(function (name) {
    var value = params.get(name);
    if (!value) return;
    document.querySelectorAll('[name="' + name + '"]').forEach(function (field) {
      field.value = value;
    });
  });

  var filter = document.getElementById("stay-filter");
  var resultCount = document.querySelector("[data-result-count]");
  function setResultCount(count) {
    if (!resultCount) return;
    if (window.currentSiteLanguage && window.currentSiteLanguage() === "ru") {
      resultCount.textContent = count + (count === 1 ? " вариант" : count < 5 ? " варианта" : " вариантов");
    } else if (window.currentSiteLanguage && window.currentSiteLanguage() === "uk") {
      resultCount.textContent = count + (count === 1 ? " варіант" : count < 5 ? " варіанти" : " варіантів");
    } else {
      resultCount.textContent = count + (count === 1 ? " residence" : " residences");
    }
  }
  document.addEventListener("site-language-change", function () {
    setResultCount(document.querySelectorAll(".stay-card:not([hidden])").length);
  });
  if (filter) {
    filter.addEventListener("change", function () {
      var visible = 0;
      document.querySelectorAll(".stay-card").forEach(function (card) {
        var matches = filter.value === "all" || card.dataset.type === filter.value;
        card.hidden = !matches;
        if (matches) visible += 1;
      });
      setResultCount(visible);
    });
  }

  var search = document.querySelector("[data-stay-search]");
  if (search) {
    search.addEventListener("submit", function (event) {
      event.preventDefault();
      var query = new URLSearchParams(new FormData(search));
      location.href = "?" + query.toString() + "#enquire";
    });
  }

  document.querySelectorAll("[data-select-stay]").forEach(function (link) {
    link.addEventListener("click", function () {
      var select = document.getElementById("guest-stay");
      if (select) select.value = link.dataset.selectStay;
    });
  });

  document.querySelectorAll("[data-email-form]").forEach(function (form) {
    form.addEventListener("submit", function (event) {
      event.preventDefault();
      var data = new FormData(form);
      var arrival = String(data.get("arrival") || "");
      var departure = String(data.get("departure") || "");
      var status = form.querySelector("[data-form-status]");
      if (arrival < today || departure <= arrival) {
        if (status) status.textContent = window.siteTranslate("Please choose a future arrival date and a later departure date.");
        return;
      }

      var englishMessage = [
        "Stay enquiry",
        "",
        "Name: " + data.get("name"),
        "Email: " + data.get("email"),
        "Arrival: " + arrival,
        "Departure: " + departure,
        "Guests: " + data.get("guests"),
        "Apartment: " + (data.get("stay") || "No preference"),
        "",
        "Message: " + (data.get("message") || "No additional message")
      ].join("\n");
      var russianMessage = [
        "Запрос по проживанию",
        "",
        "Имя: " + data.get("name"),
        "Электронная почта: " + data.get("email"),
        "Заезд: " + arrival,
        "Выезд: " + departure,
        "Гости: " + data.get("guests"),
        "Апартаменты: " + (data.get("stay") || "Без предпочтений"),
        "",
        "Сообщение: " + (data.get("message") || "Без дополнительного сообщения")
      ].join("\n");
      var ukrainianMessage = [
        "Запит щодо проживання",
        "",
        "Ім'я: " + data.get("name"),
        "Електронна пошта: " + data.get("email"),
        "Заїзд: " + arrival,
        "Виїзд: " + departure,
        "Гості: " + data.get("guests"),
        "Апартаменти: " + (data.get("stay") || "Без побажань"),
        "",
        "Повідомлення: " + (data.get("message") || "Без додаткового повідомлення")
      ].join("\n");
      var currentLanguage = window.currentSiteLanguage ? window.currentSiteLanguage() : "en";
      var message = currentLanguage === "ru" ? russianMessage : currentLanguage === "uk" ? ukrainianMessage : englishMessage;
      var subject = (currentLanguage === "ru" ? "Запрос об апартаментах — " : currentLanguage === "uk" ? "Запит щодо апартаментів — " : "Apartment stay enquiry — ") + (data.get("name") || (currentLanguage === "ru" ? "Гость" : currentLanguage === "uk" ? "Гість" : "Guest"));
      var recipient = form.dataset.recipient || "hello@example.com";
      if (status) status.textContent = window.siteTranslate("Opening your email app with the enquiry. Send the draft to contact the property.");
      location.href = "mailto:" + recipient + "?subject=" + encodeURIComponent(subject) + "&body=" + encodeURIComponent(message);
    });
  });

  document.querySelectorAll("[data-year]").forEach(function (year) {
    year.textContent = String(new Date().getFullYear());
  });
})();
