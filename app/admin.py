from django.contrib import admin
from .models import Blog

# Регистрация модели в административном разделе (ЛР №7).
@admin.register(Blog)
class BlogAdmin(admin.ModelAdmin):
    list_display = ('title', 'posted', 'author')
    list_filter = ('posted', 'author')
    search_fields = ('title', 'description')


from .models import Comment

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('post', 'author', 'date', 'text')
    list_filter = ('date', 'post')
    search_fields = ('text', 'author__username', 'post__title')
