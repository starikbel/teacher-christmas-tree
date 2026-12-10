# Cloudflare: публикация ёлки

Нужны Node.js, npm и бесплатный аккаунт Cloudflare. Команды ниже выполняются из папки `cloudflare`.

1. `npm install`
2. `npx wrangler login` — войдите через браузер.
3. `npx wrangler d1 create teacher-tree-db` — создайте базу. Впишите выданный `database_id` в `wrangler.jsonc` вместо `REPLACE_WITH_DATABASE_ID`.
4. `npx wrangler d1 execute teacher-tree-db --remote --file=./schema.sql` — создайте таблицы и пример.
5. `npx wrangler secret put ADMIN_PASSWORD` — введите длинный уникальный пароль администратора (не храните его в репозитории).
6. `npx wrangler secret put SESSION_SECRET` — введите отдельную длинную случайную строку.
7. `npx wrangler deploy` — команда выведет адрес workers.dev.

Вход: «Управление» или Ctrl+Shift+A. Изображения до 2 МБ загружаются в D1; неиспользуемые удалённые изображения и видео очищаются из базы. Базу нужно регулярно экспортировать для резервных копий.

Бесплатные квоты ограничены. Один голос на браузер не защищает от обхода и не является проверкой личности; для честного конкурса нужна авторизация. Перед публичным использованием проверьте доступность и условия сервиса в вашем регионе, защитите сайт от спама и протестируйте загрузку. 3D-библиотека загружается через CDN. Преподаватель и картинка — примеры. Изображения по уровням нужно подготовить вручную. Уровни условные.

Модели ёлок: [Realistic Christmas Tree](https://grab3d.com/models/nature/realistic-christmas-tree/) (оптимизирована, встроенная звезда удалена), [Spruce Tree](https://grab3d.com/models/nature/spruce-tree/) и [Pine Tree](https://grab3d.com/models/nature/pine-tree/) от Grab3D, CC0 1.0. В админке можно выбрать модель или прежнюю ёлку; посетителю загружается только выбранная модель.
