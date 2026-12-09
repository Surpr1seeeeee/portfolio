const navToggle = document.querySelector('.nav-toggle');
const nav = document.querySelector('.main-nav');
const themeToggle = document.querySelector('.theme-toggle');
const body = document.body;
const langButtons = document.querySelectorAll('.lang-btn');
 
const translations = {
  en: {
    'theme-night': 'Night',
    'theme-day': 'Day',
    'nav-about': 'About',
    'nav-services': 'Services',
    'nav-projects': 'Projects',
    'nav-pricing': 'Pricing',
    'nav-reviews': 'Reviews',
    'nav-contact': 'Contact',
    'hero-eyebrow': 'Web Developer • Bot Builder',
    'hero-title-line1': 'I build clean, modern websites',
    'hero-title-line2': 'that feel premium.',
    'hero-lead': 'I’m Surpr1se, a web developer from Kyiv, Ukraine. I create modern websites and practical Telegram and Discord bots for small businesses.',
    'btn-projects': 'View projects',
    'btn-contact': 'Contact me',
    'stat-python': 'Years Python',
    'stat-frontend': 'Year frontend',
    'stat-projects': 'Projects',
    'status-freelance': 'Available for freelance',
    'profile-title': 'Web projects',
    'section-about': 'About me',
    'about-title': 'Design meets logic.',
    'about-p1': 'I’ve been creating websites for about a year, starting with my own design ideas and learning how to turn them into real, usable digital experiences. I enjoy building modern interfaces that are simple, attractive and effective.',
    'about-p2': 'My style is usually minimal and clean, but I can easily adapt to other visual directions depending on the project. I especially like making landing pages that feel premium and trustworthy, while still staying easy for the user to understand.',
    'about-p3': 'I also studied at Logika School, where I developed my foundation in programming and deepened my understanding of logic, structure, and problem solving.',
    'card-location': 'Location',
    'card-location-value': 'Kyiv, Ukraine',
    'card-age': 'Age',
    'card-stack': 'Stack',
    'card-languages': 'Languages',
    'card-languages-value': 'Ukrainian · Russian · English',
    'card-learning': 'Learning',
    'section-education': 'Education',
    'education-title': 'Experience and certificates.',
    'cert-tag-school': 'School',
    'cert-logika': 'Logika',
    'cert-logika-text': 'Studied in a programming-oriented school where I built my basics in logic, problem solving, and structured thinking.',
    'cert-tag-python': 'Python',
    'cert-python-years': '3–4 years',
    'cert-python-text': 'Worked with Python for several years, developing analytical thinking and understanding of coding logic and algorithms.',
    'cert-tag-frontend': 'Frontend',
    'cert-frontend-years': '1 year',
    'cert-frontend-text': 'Focused on frontend development for the last year, creating landing pages, interactive elements, and visual interfaces.',
    'section-projects': 'Projects',
    'projects-title': 'My work.',
    'project-type-landing': 'Landing page',
    'project-grad-title': 'Graduation site',
    'project-grad-text': 'A memorable graduation website with a polished layout, modern sections, and a visually strong presentation for an event.',
    'project-grad-li1': 'Event-focused structure',
    'project-grad-li2': 'Modern presentation',
    'project-grad-li3': 'Responsive design',
    'project-view': 'View GitHub project',
    'project-type-commercial': 'Commercial site',
    'project-pulse-text': 'A sales-oriented website built to showcase a product and present value in a clean, attractive way.',
    'project-pulse-li1': 'Product presentation',
    'project-pulse-li2': 'Sales-focused design',
    'project-pulse-li3': 'Visual hierarchy',
    'project-type-interactive': 'Interactive app',
    'project-quiz-title': 'Quiz',
    'project-quiz-text': 'An engaging quiz project built with JavaScript, where the experience is driven by interactivity and instant user feedback.',
    'project-quiz-li1': 'Dynamic logic',
    'project-quiz-li2': 'Interactive UI',
    'project-quiz-li3': 'Fast user feedback',
    'project-type-business': 'Business',
    'project-olmek-text': 'A business-focused website created for a brand presentation and service showcase, built with a clean structure and strong commercial layout.',
    'project-olmek-li1': 'Business website',
    'project-olmek-li2': 'Brand presentation',
    'project-olmek-li3': 'Commercial structure',
    'section-skills': 'Skills',
    'skills-title': 'What I work with.',
    'skill-responsive': 'Responsive design',
    'skill-ui': 'UI design',
    'skill-bots': 'Telegram / Discord bots',
    'section-workflow': 'Workflow',
    'workflow-title': 'Simple and effective.',
    'step-research-title': 'Research',
    'step-research-text': 'I study the target audience and the business goal before design.',
    'step-design-title': 'Design',
    'step-design-text': 'I create a clean structure with a strong visual hierarchy and style.',
    'step-build-title': 'Build',
    'step-build-text': 'I turn the design into a responsive website using HTML, CSS and JS.',
    'footer-contact': 'Contact',
    'footer-heading': 'Let’s build something great.',
    'section-services': 'Services',
    'services-title': 'Useful digital work, built with care.',
    'services-intro': 'Clear scope, responsive design and a direct line to the person building your project.',
    'service-web-title': 'Websites for small businesses',
    'service-web-text': 'Landing pages and compact business sites designed to explain your offer and make it easy to contact you.',
    'service-bot-title': 'Telegram & Discord bots',
    'service-bot-text': 'Practical bots for FAQs, requests, review collection, notifications and simple admin workflows.',
    'service-review-title': 'Review workflows',
    'service-review-text': 'Collect feedback privately, review it yourself and publish only the reviews you approve.',
    'section-templates': 'Website concepts',
    'templates-title': 'Eight ideas, ready to explore.',
    'templates-intro': 'These are original portfolio demos, not client endorsements. Open each complete responsive site.',
    'template-apartments-type': 'Stays & apartments',
    'template-apartments-text': 'A warm, booking-focused concept for serviced apartments and short stays.',
    'template-cleaning-type': 'Local services',
    'template-cleaning-text': 'A confident lead-generation website for a residential cleaning company.',
    'template-venues-type': 'Events & venues',
    'template-venues-text': 'An editorial event-venue concept with enquiry-led customer journeys.',
    'template-clinic-type': 'Healthcare',
    'template-clinic-text': 'A calm, accessible website concept for an independent dental practice.',
    'template-electrician-type': 'Local trades',
    'template-electrician-text': 'A fast, trust-led concept for electricians and mobile repair businesses.',
    'template-barber-type': 'Beauty & grooming',
    'template-barber-text': 'A bold booking-focused concept for barbershops and grooming studios.',
    'template-auto-type': 'Automotive',
    'template-auto-text': 'A clear diagnostic and repair concept for independent garages.',
    'template-realestate-type': 'Real estate',
    'template-realestate-text': 'An editorial property concept for agents and local brokerages.',
    'template-bot-title': 'Telegram bot can be connected',
    'template-bot-text': 'Receive requests, owner alerts and two-way follow-up without losing leads.',
    'template-bot-link': 'View bot example',
    'template-open': 'Open demo',
    'section-pricing': 'Starting prices',
    'pricing-title': 'A clear place to start.',
    'pricing-intro': 'Indicative starting prices in UAH. Final quote depends on scope, content and integrations.',
    'price-landing-title': 'Landing page',
    'price-landing-text': 'One responsive page with a strong visual presentation.',
    'price-landing-value': 'from ₴3,500',
    'price-business-title': 'Business website',
    'price-business-text': 'A compact website with up to 5 pages.',
    'price-business-value': 'from ₴5,500',
    'price-store-title': 'Online store',
    'price-store-text': 'A store catalog with product and order flows.',
    'price-store-value': 'from ₴12,000',
    'price-telegram-title': 'Telegram bot',
    'price-telegram-text': 'Menu, requests and broadcasts.',
    'price-telegram-value': 'from ₴2,000',
    'price-telegram-plus-title': 'Advanced Telegram bot',
    'price-telegram-plus-text': 'Payments, booking and admin panel.',
    'price-telegram-plus-value': 'from ₴5,000',
    'price-discord-title': 'Discord bot',
    'price-discord-text': 'Server commands and practical workflows.',
    'price-discord-value': 'from ₴1,800',
    'price-script-title': 'Program or script',
    'price-script-text': 'Application, parser or automation script.',
    'price-script-value': 'from ₴1,500',
    'price-figma-title': 'Landing design in Figma',
    'price-figma-text': 'A polished desktop and mobile concept.',
    'price-figma-value': 'from ₴3,000',
    'price-animation-title': 'Website animations',
    'price-animation-text': 'Motion and interaction for an existing site.',
    'price-animation-value': 'from ₴1,000',
    'time-landing': '5–10 days',
    'time-business': '7–14 days',
    'time-store': 'from 3 weeks',
    'time-telegram': '2–5 days',
    'time-telegram-plus': '5–10 days',
    'time-discord': '2–5 days',
    'time-script': 'from 2 days',
    'time-figma': '3–7 days',
    'time-animation': 'from 1 day',
    'price-ask': 'Discuss a project',
    'pricing-note': 'Starting prices cover only the scope described above. Hosting, custom integrations, payments, AI and extra content are quoted separately.',
    'section-reviews': 'Reviews',
    'reviews-title': 'Feedback, shared with permission.',
    'reviews-intro': 'Reviews are checked by me before they appear here. No demo or unapproved testimonials.',
    'reviews-empty': 'No approved reviews yet. Approved feedback will appear here.',
    'reviews-contact': 'Message me on Telegram',
    'order-eyebrow': 'Project configurator',
    'order-title': 'Build the scope in 30 seconds.',
    'order-intro': 'Choose what you need. I’ll prepare the exact scope and get back to you personally.',
    'order-trust-1': 'Direct Telegram reply',
    'order-trust-2': 'Clear starting quote',
    'order-trust-3': 'No obligation',
    'order-project-type': 'What should we build?',
    'order-choice-lp': 'Landing page',
    'order-choice-lp-desc': 'One-page presentation',
    'order-choice-business': 'Business website',
    'order-choice-business-desc': 'Up to 4 pages',
    'order-addons': 'Useful add-ons',
    'order-addon-tg': 'Requests, FAQ and notifications',
    'order-addon-ds': 'Commands and server workflows',
    'order-addon-accounts': 'Customer accounts',
    'order-addon-accounts-desc': 'Login, profile and private area',
    'order-addon-language': 'Full localization',
    'order-addon-language-desc': 'EN · UK · RU',
    'order-name': 'Your name',
    'order-contact': 'Telegram or email',
    'order-estimate': 'Starting estimate',
    'order-submit': 'Send project request',
    'order-disclaimer': 'The estimate is a starting scope, not a binding contract.'
  },
  uk: {
    'theme-night': 'Ніч',
    'theme-day': 'День',
    'nav-about': 'Про мене',
    'nav-services': 'Послуги',
    'nav-projects': 'Проєкти',
    'nav-pricing': 'Ціни',
    'nav-reviews': 'Відгуки',
    'nav-contact': 'Контакти',
    'hero-eyebrow': 'Веброзробник • Створюю ботів',
    'hero-title-line1': 'Створюю сучасні сайти',
    'hero-title-line2': 'які виглядають преміально.',
    'hero-lead': 'Я Surpr1se, веброзробник із Києва. Створюю сучасні сайти та практичні Telegram і Discord боти для малого бізнесу.',
    'btn-projects': 'Подивитися проєкти',
    'btn-contact': 'Зв’язатися',
    'stat-python': 'Роки Python',
    'stat-frontend': 'Рік frontend',
    'stat-projects': 'Проєкти',
    'status-freelance': 'Відкритий до замовлень',
    'profile-title': 'Вебпроєкти',
    'section-about': 'Про мене',
    'about-title': 'Дизайн зустрічається з логікою.',
    'about-p1': 'Я створюю сайти вже близько року: починав із власних дизайнерських ідей і навчився перетворювати їх на реальні, зручні цифрові рішення. Мені подобається будувати сучасні інтерфейси, які прості, привабливі та ефективні.',
    'about-p2': 'Мій стиль зазвичай мінімалістичний і чистий, але я легко адаптуюся до різних візуальних напрямків залежно від проєкту. Особливо люблю створювати лендинги, які виглядають преміально та викликають довіру, але залишаються зрозумілими користувачу.',
    'about-p3': 'Також я навчався в програмній школі Logika, де сформував основу в програмуванні та поглибив розуміння логіки, структури й розв’язання задач.',
    'card-location': 'Місто',
    'card-location-value': 'Київ, Україна',
    'card-age': 'Вік',
    'card-stack': 'Стек',
    'card-languages': 'Мови',
    'card-languages-value': 'Українська · Російська · Англійська',
    'card-learning': 'Навчаюсь',
    'section-education': 'Освіта',
    'education-title': 'Досвід і сертифікати.',
    'cert-tag-school': 'Школа',
    'cert-logika': 'Logika',
    'cert-logika-text': 'Навчання в програмній школі стало основою для логіки, розв’язання задач і структурного мислення.',
    'cert-tag-python': 'Python',
    'cert-python-years': '3–4 роки',
    'cert-python-text': 'Кілька років працював із Python, розвиваючи аналітичне мислення та розуміння коду й алгоритмів.',
    'cert-tag-frontend': 'Frontend',
    'cert-frontend-years': '1 рік',
    'cert-frontend-text': 'Останній рік зосереджений на frontend-розробці: лендинги, інтерактивні елементи й візуальні інтерфейси.',
    'section-projects': 'Проєкти',
    'projects-title': 'Мої роботи.',
    'project-type-landing': 'Лендинг',
    'project-grad-title': 'Сайт випускного',
    'project-grad-text': 'Пам’ятний сайт випускного з продуманою версткою, сучасними секціями та виразною подачею події.',
    'project-grad-li1': 'Структура для події',
    'project-grad-li2': 'Сучасна подача',
    'project-grad-li3': 'Адаптивний дизайн',
    'project-view': 'Відкрити проєкт на GitHub',
    'project-type-commercial': 'Комерційний сайт',
    'project-pulse-text': 'Сайт із акцентом на продажі, який стисло й привабливо показує цінність продукту.',
    'project-pulse-li1': 'Презентація продукту',
    'project-pulse-li2': 'Дизайн для продажів',
    'project-pulse-li3': 'Візуальна ієрархія',
    'project-type-interactive': 'Інтерактивний додаток',
    'project-quiz-title': 'Квіз',
    'project-quiz-text': 'Інтерактивний JavaScript-проєкт із динамічною логікою та миттєвим результатом.',
    'project-quiz-li1': 'Динамічна логіка',
    'project-quiz-li2': 'Інтерактивний інтерфейс',
    'project-quiz-li3': 'Швидкий зворотний зв’язок',
    'project-type-business': 'Бізнес',
    'project-olmek-text': 'Бізнес-сайт для презентації бренду й послуг із чистою структурою та сильною комерційною подачею.',
    'project-olmek-li1': 'Бізнес-сайт',
    'project-olmek-li2': 'Презентація бренду',
    'project-olmek-li3': 'Комерційна структура',
    'section-skills': 'Навички',
    'skills-title': 'З чим я працюю.',
    'skill-responsive': 'Адаптивний дизайн',
    'skill-ui': 'UI-дизайн',
    'skill-bots': 'Telegram і Discord боти',
    'section-workflow': 'Процес',
    'workflow-title': 'Просто й ефективно.',
    'step-research-title': 'Дослідження',
    'step-research-text': 'Перед дизайном я вивчаю цільову аудиторію та мету бізнесу.',
    'step-design-title': 'Дизайн',
    'step-design-text': 'Створюю зрозумілу структуру зі сильною візуальною ієрархією та стилем.',
    'step-build-title': 'Розробка',
    'step-build-text': 'Перетворюю макет на адаптивний сайт із HTML, CSS і JavaScript.',
    'section-services': 'Послуги',
    'services-title': 'Корисні цифрові рішення.',
    'services-intro': 'Чіткий обсяг роботи, адаптивний дизайн і прямий зв’язок із розробником.',
    'service-web-title': 'Сайти для малого бізнесу',
    'service-web-text': 'Лендинги та компактні сайти, які пояснюють пропозицію та спрощують звернення.',
    'service-bot-title': 'Telegram і Discord боти',
    'service-bot-text': 'Боти для запитів, FAQ, відгуків, сповіщень та простої адмінки.',
    'service-review-title': 'Система відгуків',
    'service-review-text': 'Збір відгуків і публікація лише після схвалення власником.',
    'section-templates': 'Концепти сайтів',
    'templates-title': 'Вісім ідей — оберіть і адаптуйте.',
    'templates-intro': 'Авторські демонстраційні проєкти. Відкрийте повний адаптивний приклад.',
    'template-apartments-type': 'Апартаменти та проживання',
    'template-apartments-text': 'Теплий сайт для апартаментів із акцентом на запит бронювання.',
    'template-cleaning-type': 'Місцеві послуги',
    'template-cleaning-text': 'Впевнений сайт для клінингової компанії, який допомагає отримувати заявки.',
    'template-venues-type': 'Події та майданчики',
    'template-venues-text': 'Стильний концепт майданчика для заходів із продуманою формою запиту.',
    'template-clinic-type': 'Охорона здоров’я',
    'template-clinic-text': 'Спокійний і доступний сайт-концепт для приватної стоматології.',
    'template-electrician-type': 'Місцеві ремесла',
    'template-electrician-text': 'Швидкий концепт електрика, який формує довіру та спрощує виклик майстра.',
    'template-barber-type': 'Краса та догляд',
    'template-barber-text': 'Сильний концепт барбершопу з акцентом на онлайн-запис.',
    'template-auto-type': 'Автосервіс',
    'template-auto-text': 'Зрозумілий концепт діагностики та ремонту для незалежного гаража.',
    'template-realestate-type': 'Нерухомість',
    'template-realestate-text': 'Редакційний сайт-концепт для агента чи локального агентства нерухомості.',
    'template-bot-title': 'Можна підключити Telegram-бот',
    'template-bot-text': 'Отримуйте заявки, сповіщення власнику та двосторонню відповідь без втрати лідів.',
    'template-bot-link': 'Подивитися приклад бота',
    'template-open': 'Відкрити демо',
    'section-pricing': 'Стартові ціни',
    'pricing-title': 'Прозора точка старту.',
    'pricing-intro': 'Орієнтовна вартість у гривнях. Остаточна пропозиція залежить від обсягу.',
    'price-landing-title': 'Лендинг',
    'price-landing-text': 'Одна адаптивна сторінка з виразною візуальною подачею.',
    'price-landing-value': 'від ₴3 500',
    'price-business-title': 'Сайт для бізнесу',
    'price-business-text': 'Компактний адаптивний сайт до 5 сторінок.',
    'price-business-value': 'від ₴5 500',
    'price-store-title': 'Інтернет-магазин',
    'price-store-text': 'Каталог товарів із процесом замовлення.',
    'price-store-value': 'від ₴12 000',
    'price-telegram-title': 'Telegram-бот',
    'price-telegram-text': 'Меню, заявки та розсилки.',
    'price-telegram-value': 'від ₴2 000',
    'price-telegram-plus-title': 'Розширений Telegram-бот',
    'price-telegram-plus-text': 'Оплата, запис і адмінпанель.',
    'price-telegram-plus-value': 'від ₴5 000',
    'price-discord-title': 'Discord-бот',
    'price-discord-text': 'Серверні команди та практичні сценарії.',
    'price-discord-value': 'від ₴1 800',
    'price-script-title': 'Програма або скрипт',
    'price-script-text': 'Додаток, парсер або скрипт автоматизації.',
    'price-script-value': 'від ₴1 500',
    'price-figma-title': 'Дизайн лендингу у Figma',
    'price-figma-text': 'Сучасна концепція для desktop і mobile.',
    'price-figma-value': 'від ₴3 000',
    'price-animation-title': 'Анімації для сайту',
    'price-animation-text': 'Рух і інтерактив для готового сайту.',
    'price-animation-value': 'від ₴1 000',
    'time-landing': '5–10 днів',
    'time-business': '7–14 днів',
    'time-store': 'від 3 тижнів',
    'time-telegram': '2–5 днів',
    'time-telegram-plus': '5–10 днів',
    'time-discord': '2–5 днів',
    'time-script': 'від 2 днів',
    'time-figma': '3–7 днів',
    'time-animation': 'від 1 дня',
    'price-ask': 'Обговорити проєкт',
    'pricing-note': 'Стартові ціни стосуються лише описаного обсягу. Хостинг, платні інтеграції, платежі, ШІ та додатковий контент оцінюються окремо.',
    'section-reviews': 'Відгуки',
    'reviews-title': 'Відгуки із дозволу клієнтів.',
    'reviews-intro': 'Кожен відгук перевіряється перед публікацію. Тут немає демонстраційних або несхвалених відгуків.',
    'reviews-empty': 'Схвалених відгуків ще немає.',
    'reviews-contact': 'Написати в Telegram',
    'footer-contact': 'Контакти',
    'footer-heading': 'Створимо щось сильне.',
    'order-eyebrow': 'Конструктор проєкту',
    'order-title': 'Зберіть обсяг за 30 секунд.',
    'order-intro': 'Оберіть потрібні рішення — я уточню вимоги та відповім особисто.',
    'order-trust-1': 'Пряма відповідь у Telegram',
    'order-trust-2': 'Прозорий стартовий кошторис',
    'order-trust-3': 'Без зобов’язань',
    'order-project-type': 'Що потрібно створити?',
    'order-choice-lp': 'Лендинг',
    'order-choice-lp-desc': 'Односторінкова презентація',
    'order-choice-business': 'Сайт для бізнесу',
    'order-choice-business-desc': 'До 4 сторінок',
    'order-addons': 'Корисні доповнення',
    'order-addon-tg': 'Заявки, FAQ і сповіщення',
    'order-addon-ds': 'Команди та серверні сценарії',
    'order-addon-accounts': 'Кабінети клієнтів',
    'order-addon-accounts-desc': 'Вхід, профіль і приватна зона',
    'order-addon-language': 'Повна локалізація',
    'order-addon-language-desc': 'EN · UK · RU',
    'order-name': 'Ваше ім’я',
    'order-contact': 'Telegram або email',
    'order-estimate': 'Стартова оцінка',
    'order-submit': 'Надіслати запит',
    'order-disclaimer': 'Це орієнтовна оцінка, не фінальна угода.'
  },
  ru: {
    'theme-night': 'Ночь',
    'theme-day': 'День',
    'nav-about': 'Обо мне',
    'nav-services': 'Услуги',
    'nav-projects': 'Проекты',
    'nav-pricing': 'Цены',
    'nav-reviews': 'Отзывы',
    'nav-contact': 'Контакты',
    'hero-eyebrow': 'Веб-разработчик • Создатель ботов',
    'hero-title-line1': 'Создаю современные сайты',
    'hero-title-line2': 'которые выглядят премиально.',
    'hero-lead': 'Я Surpr1se, веб-разработчик из Киева. Создаю современные сайты и практичные Telegram- и Discord-боты для малого бизнеса.',
    'btn-projects': 'Посмотреть проекты',
    'btn-contact': 'Связаться со мной',
    'stat-python': 'Лет Python',
    'stat-frontend': 'Год frontend',
    'stat-projects': 'Проекты',
    'status-freelance': 'Доступен для фриланса',
    'profile-title': 'Веб-проекты',
    'section-about': 'Обо мне',
    'about-title': 'Дизайн встречает логику.',
    'about-p1': 'Я создаю сайты уже около года, начиная с собственных идей и учась превращать их в реальные, удобные цифровые решения. Мне нравится создавать современные интерфейсы, которые простые, привлекательные и эффективные.',
    'about-p2': 'Мой стиль обычно минималистичный и чистый, но я легко могу адаптироваться под другие визуальные направления в зависимости от проекта. Особенно мне нравятся лендинги, которые выглядят премиально и вызывают доверие, оставаясь понятными пользователю.',
    'about-p3': 'Также я учился в школе Logika, где заложил основу в программировании и углубил понимание логики, структуры и решения задач.',
    'card-location': 'Город',
    'card-location-value': 'Киев, Украина',
    'card-age': 'Возраст',
    'card-stack': 'Стек',
    'card-languages': 'Языки',
    'card-languages-value': 'Украинский · Русский · Английский',
    'card-learning': 'Изучаю',
    'section-education': 'Образование',
    'education-title': 'Опыт и сертификаты.',
    'cert-tag-school': 'Школа',
    'cert-logika': 'Logika',
    'cert-logika-text': 'Учился в программной школе, где заложил основу логики, решения задач и структурного мышления.',
    'cert-tag-python': 'Python',
    'cert-python-years': '3–4 года',
    'cert-python-text': 'Работал с Python несколько лет, развивая аналитическое мышление и понимание логики кода и алгоритмов.',
    'cert-tag-frontend': 'Frontend',
    'cert-frontend-years': '1 год',
    'cert-frontend-text': 'Фокусировался на frontend-разработке в течение последнего года, создавая лендинги, интерактивные элементы и визуальные интерфейсы.',
    'section-projects': 'Проекты',
    'projects-title': 'Мои работы.',
    'project-type-landing': 'Лэндинг',
    'project-grad-title': 'Сайт выпускного',
    'project-grad-text': 'Памятный сайт выпускного с продуманной структурой, современными секциями и выразительной визуальной подачей для мероприятия.',
    'project-grad-li1': 'Структура под событие',
    'project-grad-li2': 'Современная подача',
    'project-grad-li3': 'Адаптивный дизайн',
    'project-view': 'Посмотреть проект на GitHub',
    'project-type-commercial': 'Коммерческий сайт',
    'project-pulse-text': 'Сайт, ориентированный на продажи, чтобы показать продукт и выгодно представить его ценность в чистом и привлекательном виде.',
    'project-pulse-li1': 'Презентация продукта',
    'project-pulse-li2': 'Дизайн под продажи',
    'project-pulse-li3': 'Иерархия визуального акцента',
    'project-type-interactive': 'Интерактивное приложение',
    'project-quiz-title': 'Квиз',
    'project-quiz-text': 'Занимательный квиз-проект на JavaScript, где пользовательский опыт строится на интерактивности и мгновенной обратной связи.',
    'project-quiz-li1': 'Динамическая логика',
    'project-quiz-li2': 'Интерактивный интерфейс',
    'project-quiz-li3': 'Быстрая обратная связь',
    'project-type-business': 'Бизнес',
    'project-olmek-text': 'Бизнес-сайт, созданный для презентации бренда и демонстрации услуг, с чистой структурой и сильной коммерческой подачей.',
    'project-olmek-li1': 'Бизнес-сайт',
    'project-olmek-li2': 'Презентация бренда',
    'project-olmek-li3': 'Коммерческая структура',
    'section-skills': 'Навыки',
    'skills-title': 'С чем я работаю.',
    'skill-responsive': 'Адаптивный дизайн',
    'skill-ui': 'UI-дизайн',
    'skill-bots': 'Telegram- и Discord-боты',
    'section-workflow': 'Процесс',
    'workflow-title': 'Просто и эффективно.',
    'step-research-title': 'Исследование',
    'step-research-text': 'Сначала изучаю целевую аудиторию и бизнес-цель перед работой над дизайном.',
    'step-design-title': 'Дизайн',
    'step-design-text': 'Создаю понятную структуру с сильной визуальной иерархией и стилем.',
    'step-build-title': 'Разработка',
    'step-build-text': 'Преобразую дизайн в адаптивный сайт с использованием HTML, CSS и JS.',
    'footer-contact': 'Контакты',
    'footer-heading': 'Давайте создадим что-то крутое.',
    'section-services': 'Услуги',
    'services-title': 'Полезные цифровые решения с вниманием к деталям.',
    'services-intro': 'Понятный объём работ, адаптивный дизайн и прямая связь с разработчиком.',
    'service-web-title': 'Сайты для малого бизнеса',
    'service-web-text': 'Лендинги и компактные сайты, которые объясняют предложение и помогают клиентам связаться с вами.',
    'service-bot-title': 'Telegram- и Discord-боты',
    'service-bot-text': 'Боты для ответов на вопросы, заявок, сбора отзывов, уведомлений и простых задач администратора.',
    'service-review-title': 'Система отзывов',
    'service-review-text': 'Сбор отзывов в личном сообщении, проверка владельцем и публикация только после одобрения.',
    'section-templates': 'Концепты сайтов',
    'templates-title': 'Восемь идей — откройте демо.',
    'templates-intro': 'Это авторские демонстрационные сайты, а не отзывы клиентов. Посмотрите каждый адаптивный сайт целиком.',
    'template-apartments-type': 'Апартаменты и проживание',
    'template-apartments-text': 'Уютный сайт для апартаментов с акцентом на запрос бронирования.',
    'template-cleaning-type': 'Местные услуги',
    'template-cleaning-text': 'Сайт для клининговой компании, который помогает получать заявки.',
    'template-venues-type': 'Мероприятия и площадки',
    'template-venues-text': 'Выразительный сайт площадки для мероприятий с формой запроса.',
    'template-clinic-type': 'Здоровье',
    'template-clinic-text': 'Спокойный и доступный сайт-концепт для частной стоматологии.',
    'template-electrician-type': 'Местные мастера',
    'template-electrician-text': 'Быстрый доверительный концепт для электрика или выездного мастера.',
    'template-barber-type': 'Красота и уход',
    'template-barber-text': 'Сильный концепт барбершопа с акцентом на онлайн-запись.',
    'template-auto-type': 'Автосервис',
    'template-auto-text': 'Понятный концепт диагностики и ремонта для независимого гаража.',
    'template-realestate-type': 'Недвижимость',
    'template-realestate-text': 'Редакционный концепт для агента или локального агентства недвижимости.',
    'template-bot-title': 'Можно подключить Telegram-бот',
    'template-bot-text': 'Получайте заявки, уведомления владельцу и двустороннюю связь без потери лидов.',
    'template-bot-link': 'Посмотреть пример бота',
    'template-open': 'Открыть демо',
    'section-pricing': 'Стартовые цены',
    'pricing-title': 'Понятная отправная точка.',
    'pricing-intro': 'Ориентировочная стоимость в гривнах. Итог зависит от объёма, материалов и интеграций.',
    'price-landing-title': 'Лендинг',
    'price-landing-text': 'Одна адаптивная страница с выразительной подачей.',
    'price-landing-value': 'от 3 500 ₴',
    'price-business-title': 'Сайт для бизнеса',
    'price-business-text': 'Компактный адаптивный сайт до 5 страниц.',
    'price-business-value': 'от 5 500 ₴',
    'price-store-title': 'Интернет-магазин',
    'price-store-text': 'Каталог товаров с процессом оформления заказа.',
    'price-store-value': 'от 12 000 ₴',
    'price-telegram-title': 'Telegram-бот',
    'price-telegram-text': 'Меню, заявки и рассылки.',
    'price-telegram-value': 'от 2 000 ₴',
    'price-telegram-plus-title': 'Расширенный Telegram-бот',
    'price-telegram-plus-text': 'Оплата, запись и админ-панель.',
    'price-telegram-plus-value': 'от 5 000 ₴',
    'price-discord-title': 'Discord-бот',
    'price-discord-text': 'Серверные команды и практичные сценарии.',
    'price-discord-value': 'от 1 800 ₴',
    'price-script-title': 'Программа или скрипт',
    'price-script-text': 'Приложение, парсер или скрипт автоматизации.',
    'price-script-value': 'от 1 500 ₴',
    'price-figma-title': 'Дизайн лендинга в Figma',
    'price-figma-text': 'Современная концепция для desktop и mobile.',
    'price-figma-value': 'от 3 000 ₴',
    'price-animation-title': 'Анимации для сайта',
    'price-animation-text': 'Движение и интерактив для готового сайта.',
    'price-animation-value': 'от 1 000 ₴',
    'time-landing': '5–10 дней',
    'time-business': '7–14 дней',
    'time-store': 'от 3 недель',
    'time-telegram': '2–5 дней',
    'time-telegram-plus': '5–10 дней',
    'time-discord': '2–5 дней',
    'time-script': 'от 2 дней',
    'time-figma': '3–7 дней',
    'time-animation': 'от 1 дня',
    'price-ask': 'Обсудить проект',
    'pricing-note': 'Стартовая цена действует только для указанного объёма. Хостинг, интеграции, платежи, ИИ и дополнительное наполнение оцениваются отдельно.',
    'section-reviews': 'Отзывы',
    'reviews-title': 'Публикую отзывы с разрешения.',
    'reviews-intro': 'Я проверяю каждый отзыв перед публикацией. Здесь нет демонстрационных или неодобренных отзывов.',
    'reviews-empty': 'Пока нет одобренных отзывов. После подтверждения они появятся здесь.',
    'reviews-contact': 'Написать мне в Telegram',
    'order-eyebrow': 'Конструктор проекта',
    'order-title': 'Соберите объём за 30 секунд.',
    'order-intro': 'Выберите нужные решения — я уточню требования и отвечу лично.',
    'order-trust-1': 'Прямой ответ в Telegram',
    'order-trust-2': 'Прозрачная стартовая оценка',
    'order-trust-3': 'Без обязательств',
    'order-project-type': 'Что нужно создать?',
    'order-choice-lp': 'Лендинг',
    'order-choice-lp-desc': 'Одностраничная презентация',
    'order-choice-business': 'Сайт для бизнеса',
    'order-choice-business-desc': 'До 4 страниц',
    'order-addons': 'Полезные дополнения',
    'order-addon-tg': 'Заявки, FAQ и уведомления',
    'order-addon-ds': 'Команды и серверные сценарии',
    'order-addon-accounts': 'Кабинеты клиентов',
    'order-addon-accounts-desc': 'Вход, профиль и приватная зона',
    'order-addon-language': 'Полная локализация',
    'order-addon-language-desc': 'EN · UK · RU',
    'order-name': 'Ваше имя',
    'order-contact': 'Telegram или email',
    'order-estimate': 'Стартовая оценка',
    'order-submit': 'Отправить запрос',
    'order-disclaimer': 'Оценка является стартовой и не является договором.'
  }
};
 
function applyTheme(theme) {
  const isDark = theme === 'dark';
  body.classList.toggle('theme-dark', isDark);
  body.classList.toggle('theme-light', !isDark);
 
  if (themeToggle) {
    themeToggle.setAttribute('aria-pressed', String(isDark));
    const label = themeToggle.querySelector('.toggle-label');
    if (label) {
      label.textContent = isDark ? translations[currentLang]['theme-day'] : translations[currentLang]['theme-night'];
    }
  }
 
  localStorage.setItem('portfolio-theme', theme);
}
 
function applyTranslations(lang) {
  currentLang = lang;
  document.documentElement.lang = lang === 'uk' ? 'uk' : lang;
  document.querySelectorAll('[data-i18n]').forEach((element) => {
    const key = element.dataset.i18n;
    const value = translations[lang][key] || translations.en[key];
    if (value) {
      element.textContent = value;
    }
  });
 
  langButtons.forEach((button) => {
    button.classList.toggle('active', button.dataset.lang === lang);
  });
 
  if (themeToggle) {
    const label = themeToggle.querySelector('.toggle-label');
    if (label) {
      const theme = body.classList.contains('theme-dark') ? 'dark' : 'light';
      label.textContent = theme === 'dark' ? translations[lang]['theme-day'] : translations[lang]['theme-night'];
    }
  }
 
  localStorage.setItem('portfolio-lang', lang);
}
 
const savedTheme = localStorage.getItem('portfolio-theme') || 'light';
let currentLang = localStorage.getItem('portfolio-lang') || 'en';
 
applyTheme(savedTheme);
applyTranslations(currentLang);
 
if (navToggle && nav) {
  navToggle.addEventListener('click', () => {
    const isOpen = nav.classList.toggle('is-open');
    navToggle.setAttribute('aria-expanded', String(isOpen));
  });
 
  nav.querySelectorAll('a').forEach((link) => {
    link.addEventListener('click', () => {
      nav.classList.remove('is-open');
      navToggle.setAttribute('aria-expanded', 'false');
    });
  });
}
 
if (themeToggle) {
  themeToggle.addEventListener('click', () => {
    const nextTheme = body.classList.contains('theme-dark') ? 'light' : 'dark';
    applyTheme(nextTheme);
  });
}
 
langButtons.forEach((button) => {
  button.addEventListener('click', () => {
    const nextLang = button.dataset.lang;
    applyTranslations(nextLang);
  });
});

const projectOrder = document.querySelector('#project-order');
const orderTotal = document.querySelector('#order-total');

function formatUAH(value) {
  return `₴${new Intl.NumberFormat('en-US').format(value)}`;
}

function updateOrderTotal() {
  if (!projectOrder || !orderTotal) return;
  const project = projectOrder.querySelector('input[name="project"]:checked');
  let total = project?.value === 'Business website' ? 5500 : 3500;
  projectOrder.querySelectorAll('input[name="addon"]:checked').forEach((addon) => {
    total += Number(addon.dataset.price || 0);
  });
  orderTotal.textContent = formatUAH(total);
}

if (projectOrder) {
  projectOrder.addEventListener('change', updateOrderTotal);
  projectOrder.addEventListener('submit', (event) => {
    event.preventDefault();
    const data = new FormData(projectOrder);
    const project = data.get('project');
    const addons = data.getAll('addon');
    const name = String(data.get('name') || '').trim();
    const contact = String(data.get('contact') || '').trim();
    updateOrderTotal();
    const estimate = orderTotal?.textContent || '';
    const projectCode = project === 'Business website' ? 'biz' : 'lp';
    const addonCodes = addons.map((addon) => {
      if (addon === 'Telegram bot') return 'tg';
      if (addon === 'Discord bot') return 'ds';
      if (addon === 'Customer accounts') return 'acc';
      if (addon === 'English, Russian & Ukrainian') return 'loc';
      return 'addon';
    });
    const estimateNumber = String(Number(String(orderTotal?.textContent || '5000').replace(/[^\d]/g, '')));
    const compactContact = contact.replace(/\s/g, '').slice(0, 24);
    const rawPayload = `order-${projectCode}|${addonCodes.join(',') || 'none'}|${estimateNumber}|${compactContact}`;
    const botPayload = encodeURIComponent(rawPayload).slice(0, 64);
    const message = [
      'New website project request',
      `Name: ${name}`,
      `Contact: ${contact}`,
      `Project: ${project}`,
      `Add-ons: ${addons.length ? addons.join(', ') : 'None'}`,
      `Starting estimate: ${estimate}`,
      `Language: ${currentLang.toUpperCase()}`
    ].join('\n');
    const botUrl = `https://t.me/Surpr1seeeeee_bot?start=${botPayload}`;
    window.open(botUrl, '_blank', 'noopener,noreferrer');
    const fallback = document.createElement('p');
    fallback.className = 'order-sent';
    fallback.textContent =
      currentLang === 'uk'
        ? 'Запит передано в Telegram. Напишіть боту, якщо вікно не відкрилося.'
        : currentLang === 'ru'
          ? 'Запрос передан в Telegram. Напишите боту, если окно не открылось.'
          : 'The request was opened in Telegram. Message the bot if the window did not open.';
    const previous = projectOrder.querySelector('.order-sent');
    if (previous) previous.remove();
    projectOrder.append(fallback);
  });
  updateOrderTotal();
}

const reviewList = document.querySelector('[data-review-list]');
if (reviewList) {
  fetch('reviews.json', { cache: 'no-store' })
    .then((response) => {
      if (!response.ok) throw new Error(`Reviews request failed: ${response.status}`);
      return response.json();
    })
    .then((reviews) => {
      if (!Array.isArray(reviews) || reviews.length === 0) return;
      reviewList.replaceChildren();
      reviews.forEach((review) => {
        if (!review || typeof review.text !== 'string' || typeof review.name !== 'string') return;
        const card = document.createElement('article');
        card.className = 'review-card reveal visible';
        const stars = document.createElement('p');
        stars.className = 'review-stars';
        stars.setAttribute('aria-label', `${review.rating} out of 5`);
        stars.textContent = '★'.repeat(Math.max(0, Math.min(5, Number(review.rating) || 0)));
        const quote = document.createElement('blockquote');
        quote.textContent = review.text;
        const author = document.createElement('p');
        author.className = 'review-author';
        author.textContent = review.name;
        card.append(stars, quote, author);
        reviewList.append(card);
      });
    })
    .catch((error) => {
      console.warn('Approved reviews could not be loaded.', error);
    });
}
 
const revealItems = document.querySelectorAll('.reveal');
const observer = new IntersectionObserver(
  (entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        entry.target.classList.add('visible');
        observer.unobserve(entry.target);
      }
    });
  },
  {
    threshold: 0.15,
  }
);
 
revealItems.forEach((item) => observer.observe(item));
 
window.addEventListener('load', () => {
  setTimeout(() => {
    document.body.classList.add('page-ready');
  }, 1800);
});