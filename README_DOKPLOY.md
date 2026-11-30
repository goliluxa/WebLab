# WebLab — Dokploy

1. Распакуйте этот ZIP в корень ЛР9 через `unzip -o ~/Downloads/LR9_Dokploy.zip`.
2. Выполните `git add . && git commit -m 'Add Dokploy deployment' && git push` (если репозиторий уже настроен).
3. Dokploy: Create Service → Compose → Docker Compose (не Stack), GitHub, main, путь ./docker-compose.yml.
4. В Environment задайте DJANGO_SECRET_KEY (сгенерируйте `openssl rand -hex 48`), DJANGO_ALLOWED_HOSTS=weblab.goliluha.ru, DJANGO_CSRF_TRUSTED_ORIGINS=https://weblab.goliluha.ru. Домен можно заменить своим.
5. Domains: nginx, container port 80, HTTPS / Let's Encrypt. DNS должен указывать на сервер Dokploy.
6. Deploy. В консоли контейнера web: `python manage.py createsuperuser`. База автоматически мигрируется при старте.
7. База нового деплоя пустая. Локальная база не публикуется в GitHub. Для переноса используйте резервную копию SQLite и медиа, остановив web перед заменой базы, либо экспорт/импорт данных Django.
8. Постоянные тома database и media не удаляйте. Бэкап базы и загруженных файлов обязателен. Не включайте удаление томов при остановке.

Сайт работает за HTTPS-прокси Dokploy; при прямом HTTP secure cookies не будут отправляться. Nginx доступен через домен, Gunicorn не публикует порт на хосте. Два видео копируются в media при старте, если отсутствуют.
