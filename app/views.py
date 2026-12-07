"""Представления (views) выводят страницы и задают русские заголовки."""
from django.shortcuts import render, redirect
from django.http import HttpResponseForbidden
from django.contrib.auth.forms import UserCreationForm
from django.utils import timezone
from .forms import PoolForm


def home(request):
    return render(request, 'app/index.html', {
        'title': 'Главная',
        'message': 'Практическое введение в HTML, CSS, Python и Django.',
    })


def about(request):
    return render(request, 'app/about.html', {
        'title': 'О сайте',
        'message': 'Об учебном проекте WebLab и его технологиях.',
    })


def contact(request):
    return render(request, 'app/contact.html', {
        'title': 'Контакты',
        'message': 'Информация об авторе учебного проекта.',
    })


def links(request):
    # САМОСТОЯТЕЛЬНАЯ РАБОТА: добавлен обработчик страницы "Полезные ресурсы".
    return render(request, 'app/links.html', {
        'title': 'Полезные ресурсы',
        'message': 'Три сайта для изучения Python и веб-разработки.',
    })


def pool(request):
    # ЛР №5: GET показывает пустую форму, POST принимает её данные.
    data = None
    if request.method == 'POST':
        form = PoolForm(request.POST)
        # Серверная валидация: при ошибке остаётся заполненная форма.
        if form.is_valid():
            cleaned = form.cleaned_data
            data = dict()
            data['name'] = cleaned['name']
            data['email'] = cleaned['email'] or 'Не указана'
            data['rating'] = dict(form.fields['rating'].choices)[cleaned['rating']]
            data['topic'] = dict(form.fields['topic'].choices)[cleaned['topic']]
            data['usefulness'] = cleaned['usefulness']
            data['recommend'] = 'Да' if cleaned['recommend'] else 'Нет'
            data['notice'] = 'Да' if cleaned['notice'] else 'Нет'
            data['message'] = cleaned['message']
            form = None  # Вместо формы шаблон показывает результат.
    else:
        form = PoolForm()
    return render(request, 'app/pool.html', {
        'title': 'Обратная связь', 'form': form, 'data': data,
    })


# ЛР №6. Регистрация обычного пользователя без административных прав.
def registration(request):
    if request.user.is_authenticated:
        return redirect('home')
    if request.method == 'POST':
        regform = UserCreationForm(request.POST)
        if regform.is_valid():
            reg_f = regform.save(commit=False)  # Пароль уже хеширован формой.
            reg_f.is_staff = False
            reg_f.is_active = True
            reg_f.is_superuser = False
            reg_f.date_joined = timezone.now()
            reg_f.save()
            return redirect('home')
    else:
        regform = UserCreationForm()
    return render(request, 'app/registration.html', {
        'title': 'Регистрация', 'regform': regform,
    })


# ЛР №8: лента и отдельный пост, обработка комментариев.
from django.shortcuts import get_object_or_404
from django.contrib.auth.views import redirect_to_login
from django.views.decorators.http import require_http_methods
from .models import Blog, Comment
from .forms import CommentForm


def blog(request):
    posts = Blog.objects.select_related('author').all()
    return render(request, 'app/blog.html', {'title': 'Блог', 'posts': posts})


@require_http_methods(['GET', 'POST'])
def blogpost(request, parametr):
    # Идентификатор статьи поступает из URL.
    post_1 = get_object_or_404(Blog.objects.select_related('author'), pk=parametr)
    comments = Comment.objects.filter(post=post_1).select_related('author')
    if request.method == 'POST':
        # Серверная проверка прав: скрыть форму в HTML недостаточно.
        # ЛР №8: добавлять комментарии может только администратор.
        if not request.user.is_authenticated or not request.user.is_superuser:
            return HttpResponseForbidden('Оставлять комментарии может только администратор.')
        form = CommentForm(request.POST)
        if form.is_valid():
            comment_f = form.save(commit=False)
            comment_f.author = request.user
            comment_f.date = timezone.now()
            comment_f.post = post_1
            comment_f.save()
            # POST/Redirect/GET: обновление страницы не повторяет отправку.
            return redirect('blogpost', parametr=post_1.id)
    else:
        form = CommentForm()
    return render(request, 'app/blogpost.html', {
        'title': post_1.title, 'post_1': post_1,
        'comments': comments, 'form': form,
    })


# ЛР №9: создание статьи только суперпользователем.
from django.core.exceptions import PermissionDenied
from .forms import BlogForm


@require_http_methods(['GET', 'POST'])
def newpost(request):
    if not request.user.is_authenticated:
        return redirect_to_login(request.get_full_path())
    if not request.user.is_superuser:
        raise PermissionDenied('Добавлять статьи может только администратор.')
    if request.method == 'POST':
        # request.FILES передаёт загруженный файл в ModelForm.
        form = BlogForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.author = request.user
            post.posted = timezone.now()
            post.save()
            return redirect('blog')
    else:
        form = BlogForm()
    return render(request, 'app/newpost.html', {'title': 'Добавление статьи', 'form': form})


def videopost(request):
    return render(request, 'app/videopost.html', {'title': 'Видео'})
