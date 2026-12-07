"""Тесты для запуска после установки Django: python3 manage.py test."""
from django.test import TestCase
from django.urls import reverse


class WebLabPagesTests(TestCase):
    def test_all_pages_exist_and_use_shared_layout(self):
        for name in ('home', 'about', 'contact', 'links'):
            with self.subTest(page=name):
                response = self.client.get(reverse(name))
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, 'WebLab')
                self.assertContains(response, 'Логотип WebLab')
                self.assertContains(response, 'Полезные ресурсы')

    def test_logo_points_to_home(self):
        response = self.client.get(reverse('about'))
        self.assertContains(response, 'href="/" aria-label="WebLab — на главную"')

    def test_independent_work_links_and_logos(self):
        response = self.client.get(reverse('links'))
        for domain in ('www.python.org', 'docs.djangoproject.com', 'developer.mozilla.org'):
            self.assertContains(response, domain)
        for icon in ('python-mark.png', 'django-mark.png', 'mdn-mark.png'):
            self.assertContains(response, icon)


class FeedbackTests(TestCase):
    def valid_data(self):
        return {'name': 'Иван', 'email': 'ivan@example.com', 'rating': '5',
                'topic': 'django', 'usefulness': '9', 'recommend': 'on',
                'message': 'Хорошие учебные материалы.'}

    def test_get_empty_form_and_menu(self):
        response = self.client.get(reverse('pool'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'id="feedback-form"')
        self.assertContains(response, 'csrfmiddlewaretoken')
        self.assertFalse(response.context['form'].is_bound)
        self.assertContains(response, 'Обратная связь')

    def test_valid_post_shows_all_values(self):
        response = self.client.post(reverse('pool'), self.valid_data())
        self.assertEqual(response.status_code, 200)
        self.assertIsNone(response.context['form'])
        self.assertContains(response, 'Спасибо за ваш отзыв, Иван!')
        self.assertContains(response, 'Хорошие учебные материалы.')
        data = response.context['data']
        self.assertEqual(data['rating'], 'Отлично')
        self.assertEqual(data['topic'], 'Django')
        self.assertEqual(data['usefulness'], 9)
        self.assertEqual(data['recommend'], 'Да')
        self.assertEqual(data['notice'], 'Нет')

    def test_invalid_post_keeps_bound_form(self):
        for field, value in [('name', 'А'), ('email', 'wrong'), ('usefulness', '11'),
                             ('rating', '6'), ('topic', 'wrong'), ('message', 'Коротко')]:
            with self.subTest(field=field):
                data = self.valid_data()
                data[field] = value
                response = self.client.post(reverse('pool'), data)
                self.assertEqual(response.status_code, 200)
                self.assertIn(field, response.context['form'].errors)
                self.assertTrue(response.context['form'].is_bound)
                self.assertContains(response, 'id="feedback-form"')
                self.assertIsNone(response.context['data'])

    def test_optional_fields_can_be_empty(self):
        data = self.valid_data()
        data.pop('email')
        data.pop('recommend')
        response = self.client.post(reverse('pool'), data)
        self.assertIsNone(response.context['form'])
        self.assertEqual(response.context['data']['email'], 'Не указана')
        self.assertEqual(response.context['data']['recommend'], 'Нет')

    def test_csrf_required(self):
        from django.test import Client
        response = Client(enforce_csrf_checks=True).post(reverse('pool'), self.valid_data())
        self.assertEqual(response.status_code, 403)


class AccountsTests(TestCase):
    password = 'Test-WebLab!7462'

    def register(self, username='student_web'):
        return self.client.post(reverse('registration'), {
            'username': username, 'password1': self.password,
            'password2': self.password,
        })

    def test_guest_registration_and_login(self):
        from django.contrib.auth import get_user_model
        self.assertContains(self.client.get(reverse('registration')), 'csrfmiddlewaretoken')
        self.assertRedirects(self.register(), reverse('home'))
        user = get_user_model().objects.get(username='student_web')
        self.assertTrue(user.check_password(self.password))
        self.assertTrue(user.is_active)
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)
        self.assertIsNone(user.last_login)
        self.assertRedirects(self.client.post(reverse('login'), {
            'username': user.username, 'password': self.password,
        }), reverse('home'))
        page = self.client.get(reverse('home'))
        self.assertContains(page, 'Привет, student_web!')
        self.assertNotContains(page, 'href="/registration/"')
        self.assertEqual(self.client.get(reverse('logout')).status_code, 405)
        self.assertRedirects(self.client.post(reverse('logout')), reverse('home'))
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_registration_rejects_mismatched_passwords_and_duplicate(self):
        from django.contrib.auth import get_user_model
        response = self.client.post(reverse('registration'), {
            'username': 'bad', 'password1': self.password, 'password2': 'different',
        })
        self.assertIn('password2', response.context['regform'].errors)
        self.assertFalse(get_user_model().objects.filter(username='bad').exists())
        self.register()
        response = self.register()
        self.assertIn('username', response.context['regform'].errors)

    def test_admin_permissions_and_admin_created_user(self):
        from django.contrib.auth import get_user_model
        User = get_user_model()
        admin = User.objects.create_superuser('admin_test', password=self.password)
        self.client.force_login(admin)
        self.assertEqual(self.client.get(reverse('admin:index')).status_code, 200)
        self.assertEqual(self.client.get(reverse('admin:auth_user_change', args=[admin.pk])).status_code, 200)
        response = self.client.post(reverse('admin:auth_user_add'), {
            'username': 'admin_created', 'password1': self.password,
            'password2': self.password, 'usable_password': 'true', '_save': 'Save',
        })
        self.assertEqual(response.status_code, 302)
        self.client.post(reverse('logout'))
        self.assertRedirects(self.client.post(reverse('login'), {
            'username': 'admin_created', 'password': self.password,
        }), reverse('home'))
        user = User.objects.get(username='admin_created')
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)
        self.assertEqual(self.client.get(reverse('admin:index')).status_code, 302)

    def test_wrong_password_and_csrf(self):
        from django.test import Client
        self.register()
        response = self.client.post(reverse('login'), {
            'username': 'student_web', 'password': 'wrong',
        })
        self.assertTrue(response.context['form'].non_field_errors())
        self.assertNotIn('_auth_user_id', self.client.session)
        client = Client(enforce_csrf_checks=True)
        self.assertEqual(client.post(reverse('registration'), {}).status_code, 403)
        self.assertEqual(client.post(reverse('login'), {}).status_code, 403)
        self.assertEqual(client.post(reverse('logout')).status_code, 403)


class BlogTests(TestCase):
    def setUp(self):
        from django.contrib.auth.models import User
        from .models import Blog
        self.admin = User.objects.create_superuser('blog_admin', password='Test-WebLab!7462')
        self.author = User.objects.create_user('writer', password='Test-WebLab!7462')
        self.post = Blog.objects.create(title='Django ORM', description='Кратко',
                                        content='Текст статьи', author=self.author)

    def test_blog_urls_and_orm(self):
        from .models import Blog
        self.assertEqual(Blog.objects.filter(title__icontains='django').count(), 1)
        self.assertContains(self.client.get(reverse('blog')), 'Django ORM')
        self.assertContains(self.client.get(self.post.get_absolute_url()), 'Текст статьи')
        self.assertEqual(self.client.get(reverse('blogpost', args=[999])).status_code, 404)

    def test_author_nullable_and_set_null(self):
        from .models import Blog
        post = Blog.objects.create(title='HTML', description='Описание', content='Текст')
        self.assertIsNone(post.author)
        self.author.delete()
        self.post.refresh_from_db()
        self.assertIsNone(self.post.author)
        self.assertEqual(Blog.objects.count(), 2)

    def test_admin_add_and_edit_article(self):
        from .models import Blog
        from django.utils import timezone
        self.client.force_login(self.admin)
        now = timezone.localtime()
        data = {'title': 'CSS', 'description': 'Описание CSS', 'content': 'Стили страницы',
                'posted_0': now.date().isoformat(), 'posted_1': now.strftime('%H:%M:%S'),
                'author': self.author.pk, '_save': 'Save'}
        response = self.client.post(reverse('admin:app_blog_add'), data)
        self.assertEqual(response.status_code, 302)
        post = Blog.objects.get(title='CSS')
        self.assertEqual(post.author, self.author)
        data['title'] = 'CSS: стили'
        response = self.client.post(reverse('admin:app_blog_change', args=[post.pk]), data)
        self.assertEqual(response.status_code, 302)
        post.refresh_from_db()
        self.assertEqual(post.title, 'CSS: стили')


class OnlineJournalTests(TestCase):
    def setUp(self):
        from django.contrib.auth.models import User
        from .models import Blog
        self.reader = User.objects.create_user(username='reader', password='WebLab-test-84!')
        self.admin = User.objects.create_superuser(username='journal_admin', password='WebLab-test-84!')
        self.post = Blog.objects.create(title='Шаблоны', description='Кратко', content='Полная статья')
        self.other = Blog.objects.create(title='CSS', description='Описание', content='Стили')
        self.url = reverse('blogpost', kwargs={'parametr': self.post.pk})

    def test_feed_and_detail(self):
        self.assertContains(self.client.get(reverse('blog')), 'Читать далее')
        self.assertContains(self.client.get(self.url), 'Полная статья')
        self.assertContains(self.client.get(self.url), 'Назад')

    def test_anonymous_cannot_submit(self):
        from .models import Comment
        self.assertNotContains(self.client.get(self.url), 'id="comment-form"')
        response = self.client.post(self.url, {'text': 'Гостевой комментарий'})
        self.assertEqual(response.status_code, 403)
        self.assertEqual(Comment.objects.count(), 0)

    def test_regular_user_cannot_submit(self):
        from .models import Comment
        self.client.force_login(self.reader)
        self.assertNotContains(self.client.get(self.url), 'id="comment-form"')
        response = self.client.post(self.url, {'text': 'Комментарий пользователя'})
        self.assertEqual(response.status_code, 403)
        self.assertEqual(Comment.objects.count(), 0)

    def test_staff_without_superuser_cannot_submit(self):
        from .models import Comment
        self.reader.is_staff = True
        self.reader.save(update_fields=['is_staff'])
        self.client.force_login(self.reader)
        self.assertNotContains(self.client.get(self.url), 'id="comment-form"')
        self.assertEqual(self.client.post(self.url, {'text': 'Комментарий сотрудника'}).status_code, 403)
        self.assertEqual(Comment.objects.count(), 0)

    def test_admin_comment_and_order(self):
        from .models import Comment
        from django.utils import timezone
        from datetime import timedelta
        Comment.objects.create(post=self.post, author=self.reader, text='Старый', date=timezone.now()-timedelta(days=1))
        Comment.objects.create(post=self.other, author=self.reader, text='Чужая статья')
        self.client.force_login(self.admin)
        self.assertContains(self.client.get(self.url), 'id="comment-form"')
        response = self.client.post(self.url, {'text': 'Новый', 'author': 999, 'post': self.other.pk})
        self.assertRedirects(response, self.url)
        response = self.client.get(self.url)
        self.assertEqual([x.text for x in response.context['comments']], ['Новый', 'Старый'])
        self.assertEqual(Comment.objects.get(text='Новый').author, self.admin)
        self.assertNotContains(response, 'Чужая статья')
        self.client.logout()
        self.assertContains(self.client.get(self.url), 'Новый')
        self.client.force_login(self.reader)
        self.assertContains(self.client.get(self.url), 'Новый')

    def test_invalid_comment(self):
        from .models import Comment
        self.client.force_login(self.admin)
        response = self.client.post(self.url, {'text': '   '})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['form'].errors)
        self.assertEqual(Comment.objects.count(), 0)

    def test_carousel(self):
        response = self.client.get(reverse('home'))
        for name in ('banner1.svg', 'banner2.svg', 'banner3.svg', 'carousel.js'):
            self.assertContains(response, name)


class MediaTests(TestCase):
    def setUp(self):
        from django.contrib.auth.models import User
        from tempfile import TemporaryDirectory
        from django.test import override_settings
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        settings_override = override_settings(MEDIA_ROOT=self.tmp.name)
        settings_override.enable()
        self.addCleanup(settings_override.disable)
        self.admin = User.objects.create_superuser('media_admin', password='Test-WebLab!7462')
        self.reader = User.objects.create_user('media_reader', password='Test-WebLab!7462')

    def upload(self):
        from io import BytesIO
        from PIL import Image
        from django.core.files.uploadedfile import SimpleUploadedFile
        data = BytesIO()
        Image.new('RGB', (32, 24), '#5265db').save(data, format='PNG')
        return SimpleUploadedFile('cover.png', data.getvalue(), content_type='image/png')

    def test_guest_and_reader_cannot_publish(self):
        from .models import Blog
        url = reverse('newpost')
        self.assertEqual(self.client.get(url).status_code, 302)
        self.assertEqual(self.client.post(url, {'title': 'Запрещено'}).status_code, 302)
        self.client.force_login(self.reader)
        self.assertEqual(self.client.get(url).status_code, 403)
        self.assertEqual(self.client.post(url, {'title': 'Запрещено'}).status_code, 403)
        self.assertNotContains(self.client.get(reverse('home')), 'href="/newpost/"')
        self.assertEqual(Blog.objects.count(), 0)

    def test_admin_can_publish_image_and_comment(self):
        from .models import Blog, Comment
        self.client.force_login(self.admin)
        url = reverse('newpost')
        self.assertContains(self.client.get(url), 'multipart/form-data')
        self.assertContains(self.client.get(reverse('home')), 'href="/newpost/"')
        response = self.client.post(url, {'title': 'Медиа', 'description': 'Кратко',
                                    'content': 'Содержание', 'image': self.upload()})
        self.assertRedirects(response, reverse('blog'))
        post = Blog.objects.get(title='Медиа')
        self.assertEqual(post.author, self.admin)
        self.assertTrue(post.image.storage.exists(post.image.name))
        self.assertContains(self.client.get(post.get_absolute_url()), post.image.url)
        self.assertRedirects(self.client.post(post.get_absolute_url(), {'text': 'Хорошая статья!'}), post.get_absolute_url())
        self.assertTrue(Comment.objects.filter(post=post, author=self.admin).exists())

    def test_invalid_image_is_rejected(self):
        from django.core.files.uploadedfile import SimpleUploadedFile
        from .models import Blog
        self.client.force_login(self.admin)
        response = self.client.post(reverse('newpost'), {'title': 'Медиа', 'description': 'Кратко',
            'content': 'Текст', 'image': SimpleUploadedFile('bad.png', b'not image', content_type='image/png')})
        self.assertEqual(response.status_code, 200)
        self.assertIn('image', response.context['form'].errors)
        self.assertFalse(Blog.objects.exists())

    def test_video_page_and_existing_posts(self):
        from .models import Blog
        post = Blog.objects.create(title='Старая статья', description='Кратко', content='Текст')
        self.assertFalse(post.image)
        self.assertContains(self.client.get(post.get_absolute_url()), 'Старая статья')
        response = self.client.get(reverse('videopost'))
        for name in ('html', 'django'):
            self.assertContains(response, f'/media/videos/{name}.mp4')
            self.assertContains(response, f'/media/videos/{name}-poster.jpg')
