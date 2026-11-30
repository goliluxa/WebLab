from django.db import migrations, models
from django.core.validators import FileExtensionValidator


class Migration(migrations.Migration):
    dependencies = [('app', '0003_comment')]
    operations = [
        migrations.AddField(
            model_name='blog', name='image',
            field=models.ImageField(blank=True, upload_to='posts/',
                validators=[FileExtensionValidator(['jpg', 'jpeg', 'png', 'webp'])],
                verbose_name='Изображение'),
        ),
    ]
