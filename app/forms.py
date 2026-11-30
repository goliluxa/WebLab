"""ЛР №5: класс формы отзыва и правила серверной валидации."""
from django import forms

RATINGS = [('5', 'Отлично'), ('4', 'Хорошо'), ('3', 'Удовлетворительно'), ('2', 'Плохо'), ('1', 'Очень плохо')]
TOPICS = [('html', 'HTML и CSS'), ('python', 'Python'), ('django', 'Django'), ('all', 'Все разделы')]


class PoolForm(forms.Form):
    # Однострочные поля ввода и ограничения длины.
    name = forms.CharField(label='Ваше имя', min_length=2, max_length=50)
    email = forms.EmailField(label='Электронная почта (необязательно)', required=False, max_length=100)
    # Радиокнопки — оценка удобства сайта.
    rating = forms.ChoiceField(label='Как вам удобство сайта?', choices=RATINGS,
                               widget=forms.RadioSelect, initial='5')
    # Раскрывающийся список.
    topic = forms.ChoiceField(label='Какой раздел вам наиболее интересен?', choices=TOPICS)
    # Числовое поле с проверкой допустимого диапазона.
    usefulness = forms.IntegerField(label='Оцените полезность материалов от 1 до 10', min_value=1, max_value=10)
    # Независимые флажки, которые можно не отмечать.
    recommend = forms.BooleanField(label='Я рекомендовал бы сайт знакомым', required=False)
    notice = forms.BooleanField(label='Хочу видеть больше учебных материалов', required=False)
    # Многострочное поле: отзыв и пожелания.
    message = forms.CharField(label='Ваш отзыв и пожелания', min_length=10, max_length=1000,
                              widget=forms.Textarea(attrs={'rows': 5}))


# ЛР №6. Русскоязычная форма входа на основе встроенной AuthenticationForm.
from django.contrib.auth.forms import AuthenticationForm


class BootstrapAuthenticationForm(AuthenticationForm):
    username = forms.CharField(label='Логин', max_length=150,
        widget=forms.TextInput(attrs={'class': 'form-control',
                                     'placeholder': 'Логин', 'autofocus': True,
                                     'autocomplete': 'username'}))
    password = forms.CharField(label='Пароль', strip=False,
        widget=forms.PasswordInput(attrs={'class': 'form-control',
                                         'placeholder': 'Пароль',
                                         'autocomplete': 'current-password'}))


# ЛР №8: ModelForm автоматически строится на основе модели Comment.
from .models import Comment

class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ('text',)
        labels = {'text': 'Комментарий'}
        widgets = {'text': forms.Textarea(attrs={'rows': 4,
                    'placeholder': 'Поделитесь своим мнением о статье'})}


# ЛР №9: форма публикации статьи с изображением.
from .models import Blog


class BlogForm(forms.ModelForm):
    class Meta:
        model = Blog
        fields = ('title', 'description', 'image', 'content')
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
            'content': forms.Textarea(attrs={'rows': 9}),
            'image': forms.ClearableFileInput(attrs={'accept': 'image/jpeg,image/png,image/webp'}),
        }

    def clean_image(self):
        image = self.cleaned_data.get('image')
        if image and image.size > 5 * 1024 * 1024:
            raise forms.ValidationError('Размер изображения не должен превышать 5 МБ.')
        return image
