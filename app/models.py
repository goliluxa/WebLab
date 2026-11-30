from django.db import models
from django.core.validators import FileExtensionValidator
from django.contrib.auth.models import User
from django.urls import reverse
from django.utils import timezone


# ЛР №7. Практическое задание: модель статьи блога.
class Blog(models.Model):
    title = models.CharField(max_length=100, unique_for_date='posted',
                             verbose_name='Заголовок')
    description = models.TextField(verbose_name='Краткое содержание')
    content = models.TextField(verbose_name='Полное содержание')
    posted = models.DateTimeField(default=timezone.now, db_index=True,
                                  verbose_name='Опубликована')

    # ЛР №7. Самостоятельная работа: связь многие статьи — один автор.
    author = models.ForeignKey(User, null=True, blank=True,
                               on_delete=models.SET_NULL, verbose_name='Автор')

    # ЛР №9: необязательное изображение, старые записи остаются без картинки.
    image = models.ImageField(upload_to="posts/", blank=True,
        validators=[FileExtensionValidator(["jpg", "jpeg", "png", "webp"])],
        verbose_name="Изображение")

    def get_absolute_url(self):
        return reverse('blogpost', args=[self.pk])

    def __str__(self):
        return self.title

    class Meta:
        db_table = 'Posts'
        ordering = ['-posted']
        verbose_name = 'статья блога'
        verbose_name_plural = 'статьи блога'


# ЛР №8, задание 2: комментарии к отдельным статьям.
class Comment(models.Model):
    text = models.TextField(max_length=2000, verbose_name='Комментарий')
    date = models.DateTimeField(default=timezone.now, db_index=True,
                                verbose_name='Дата добавления')
    author = models.ForeignKey(User, on_delete=models.CASCADE,
                               verbose_name='Автор')
    post = models.ForeignKey(Blog, on_delete=models.CASCADE,
                             related_name='comments', verbose_name='Статья')

    def __str__(self):
        return self.text[:60]

    class Meta:
        db_table = 'Comments'
        ordering = ['-date', '-id']
        verbose_name = 'комментарий'
        verbose_name_plural = 'комментарии'
