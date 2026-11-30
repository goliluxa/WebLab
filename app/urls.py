"""URL-адреса пяти страниц сайта (практическое + самостоятельное)."""
from django.urls import path
from . import views
from .forms import BootstrapAuthenticationForm
from django.contrib.auth import views as auth_views

urlpatterns = [
    # ЛР №9: публикация статьи и страница видеоматериалов.
    path('newpost/', views.newpost, name='newpost'),
    path('video/', views.videopost, name='videopost'),
    # ЛР №7: просмотр статей; создание и редактирование — в admin.
    path('blog/', views.blog, name='blog'),
    path('blogpost/<int:parametr>/', views.blogpost, name='blogpost'),
    path('blog/<int:parametr>/', views.blogpost, name='blogpost_legacy'),  # старые ссылки ЛР7
    # ЛР №6. Регистрация, вход и выход.
    path('registration/', views.registration, name='registration'),
    path('login/', auth_views.LoginView.as_view(
        template_name='app/login.html',
        authentication_form=BootstrapAuthenticationForm,
        extra_context={'title': 'Авторизация'},
    ), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('contact/', views.contact, name='contact'),
    path('pool/', views.pool, name='pool'),  # ЛР №5: форма отзыва.
    path('links/', views.links, name='links'),  # САМОСТОЯТЕЛЬНАЯ РАБОТА.
]
