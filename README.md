# Portfolio — Surpr1se

## Market shortlist

The strongest template niches for local lead generation are scored for repeat demand, need for trust, ease of lead capture and price flexibility:

1. **Cleaning** — recurring demand, strong photo-led trust, quote and scheduling forms.
2. **Electrician / local trades** — urgent and planned jobs, high callout value, easy phone and quote conversion.
3. **Barber / beauty booking** — repeated appointments, strong visual branding and simple calendar conversion.
4. **Automotive repair** — diagnostics and recurring maintenance, clear estimate-first workflow.
5. **Dental / healthcare** — high-intent enquiries and online booking, with stricter accuracy and compliance needs.
6. **Real estate** — valuable leads and strong listing presentation, but more data maintenance and integration complexity.
7. **Event venues** — premium projects and long enquiry cycles, visually impressive but geographically dependent.
8. **Apartments / short stays** — good booking value and strong imagery, but needs accurate availability and payment policy.

All portfolio projects are clearly marked as fictional concepts. Replace names, addresses, prices, testimonials, images and credentials before publication or resale.

Персональное портфолио веб-разработки: сайты для малого бизнеса, Telegram- и Discord-боты, примеры работ и ориентировочные цены.

## Запуск сайта локально на Mac

Из папки проекта:

```sh
python3 -m http.server 8000
```

Откройте `http://localhost:8000`. В `projects/` лежат автономные демонстрационные сайты; каждый можно также открыть отдельно через свой `index.html`.

## Боты и отзывы

В `bot/` находится исходный код Telegram/Discord-ботов. Боты работают на Mac с установленным Python 3; компьютер должен быть включён и подключён к интернету. Для работы 24/7 понадобится сервер или постоянно работающий хост.

Пользовательские отзывы сначала попадают в очередь. Только после подтверждения владельцем они записываются в `reviews.json` и отображаются на портфолио. Автоматический `git push` отключён по умолчанию. Настройте переменные из `bot/.env.example`; токены храните в локальном `.env`, не добавляйте его в Git. Подробная инструкция: `bot/README.md`.

## Перед публикацией

- Проверьте и при необходимости измените цены и описания услуг в портфолио и меню ботов.
- Обновите адреса контактов и ссылки на демо.
- Настройте Telegram- и Discord-ботов; код сам по себе не создаёт аккаунты ботов и не выдаёт токены.
- Проверьте лицензии изображений и замените демонстрационные материалы при необходимости.
