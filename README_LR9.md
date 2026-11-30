# WebLab — ЛР №9. Разработка онлайн-журнала (часть 2)

## Локальный запуск (WebStorm, macOS)
Распакуйте полный архив в отдельную папку, не поверх проекта ЛР8. Перед переносом базы остановите старый сервер. Скопируйте db.sqlite3 из ЛР8 в корень ЛР9 (если база есть). Не копируйте .venv и не удаляйте исходную БД. Миграции 0001–0003 сохранены; 0004 добавляет необязательное поле image.

```bash
cd ~/Desktop/WebLab_Django_LR9
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 manage.py check && python3 manage.py makemigrations --check --dry-run && python3 manage.py migrate && python3 manage.py test
python3 manage.py runserver
```
Если на Python 3.15 установка зависимостей не проходит, используйте Python 3.12/3.13, пересоздав только виртуальное окружение. Для пустой БД: `python3 manage.py createsuperuser`.

## Практическое задание
1. Войти на сайт под суперпользователем. Открыть «Добавить статью» (/newpost/).
2. Заголовок: «Изображения в Django». Краткое содержание: «Загрузка файлов через форму и вывод медиа на сайте». Полный текст: «Django сохраняет загруженные изображения в MEDIA_ROOT. Поле ImageField хранит путь к файлу. Шаблон использует image.url, а CSS сохраняет пропорции изображения.»
3. Выбрать готовый файл media/videos/django-poster.jpg (или собственный JPG/PNG/WebP до 5 МБ). Нажать «Опубликовать статью». Проверить переход в блог, открыть статью, проверить изображение и добавить комментарий.
4. Выйти, войти обычным пользователем. Пункт публикации должен исчезнуть, прямой /newpost/ должен вернуть 403. Гость перенаправляется на вход.
5. Открыть «Видео» (/video/). Два оригинальных учебных ролика-слайдшоу, по 15 секунд, H.264 MP4, 960×540, без звука. Проверить обе заставки и воспроизведение.

## Самостоятельная работа — GitHub
Создайте пустой публичный репозиторий WebLab (без README, .gitignore и лицензии). В папке проекта:

```bash
git init
git add .
git status --short
git commit -m "Complete WebLab Django lab 9"
git branch -M main
git remote add origin https://github.com/GITHUB_USER/WebLab.git
git push -u origin main
```
Замените GITHUB_USER на свой логин. Если origin уже есть, вместо add используйте `git remote set-url origin ...`. Для HTTPS используйте GitHub CLI (`gh auth login`) или токен, не пароль аккаунта. Не добавляйте токены в файлы проекта. .gitignore исключает SQLite, .venv, секреты, загружаемые статьи и collected static; два учебных видео и заставки включаются в Git.

## PythonAnywhere (ручное развёртывание)
Документация: https://help.pythonanywhere.com/pages/DeployExistingDjangoProject/
1. Создать аккаунт, открыть Bash. В примерах заменить GITHUB_USER и PA_USER своими именами. Выбрать Python 3.12 или 3.13, доступный в панели Web и Bash; версии должны совпадать.

```bash
cd ~
git clone https://github.com/GITHUB_USER/WebLab.git
cd ~/WebLab
mkvirtualenv --python=python3.12 weblab
pip install -r requirements.txt
```
2. Создать приватный JSON с настройками (вне Git). Команды Bash:

```bash
python - <<'PY2'
import json, secrets
from pathlib import Path
p = Path.home() / '.weblab-config.json'
if not p.exists():
    p.write_text(json.dumps({'DJANGO_SECRET_KEY': secrets.token_urlsafe(64),
        'DJANGO_DEBUG': '0', 'DJANGO_ALLOWED_HOSTS': 'PA_USER.pythonanywhere.com',
        'DJANGO_CSRF_TRUSTED_ORIGINS': 'https://PA_USER.pythonanywhere.com'}))
    p.chmod(0o600)
PY2
```
Вставьте свой PA_USER перед выполнением. Если используется другой домен (например, европейский), укажите реальный адрес из Web. Для команд управления:

```bash
export DJANGO_DEBUG=0
export DJANGO_SECRET_KEY="$(python -c 'import json,pathlib; print(json.loads((pathlib.Path.home()/".weblab-config.json").read_text())["DJANGO_SECRET_KEY"])')"
export DJANGO_ALLOWED_HOSTS=PA_USER.pythonanywhere.com
export DJANGO_CSRF_TRUSTED_ORIGINS=https://PA_USER.pythonanywhere.com
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py createsuperuser
```
Для переноса существующих статей и комментариев: вместо новой БД можно загрузить копию db.sqlite3 из локального проекта через Files (вне Git), до migrate, затем migrate. Загруженные изображения из media/posts также перенести через Files. Не перезаписывайте уже используемую БД без резервной копии. Для чистой базы создайте записи заново.

3. Web → Add a new web app → Manual configuration → Python 3.12 (или выбранная версия). Virtualenv: `/home/PA_USER/.virtualenvs/weblab`. Source code: `/home/PA_USER/WebLab`.
4. Открыть WSGI configuration file на вкладке Web и заменить его содержимое:

```python
import os, sys, json
from pathlib import Path
home = Path('/home/PA_USER')
sys.path.insert(0, str(home / 'WebLab'))
os.environ.update(json.loads((home / '.weblab-config.json').read_text()))
os.environ['DJANGO_SETTINGS_MODULE'] = 'config.settings'
from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
```
5. Web → Static files, две записи:

| URL | Directory |
|---|---|
| /static/ | /home/PA_USER/WebLab/staticfiles |
| /media/ | /home/PA_USER/WebLab/media |

6. Включить Force HTTPS, нажать Reload, открыть HTTPS-адрес сайта. Проверить вход, блог, комментарии, публикацию с картинкой и видео. При обновлении: `git pull`, `workon weblab`, повторить export (выше), `pip install -r requirements.txt`, `python manage.py migrate`, `python manage.py collectstatic --noinput`, Reload. Не используйте --nuke: он может уничтожить данные.

7. Для отчёта сохранить ссылку GitHub, ссылку опубликованного сайта и скриншоты. До реального размещения самостоятельное задание не считается завершённым.
