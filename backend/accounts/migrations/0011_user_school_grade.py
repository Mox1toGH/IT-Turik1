from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('accounts', '0010_user_benefits')]

    operations = [
        migrations.AddField(
            model_name='user',
            name='school_grade',
            field=models.CharField(blank=True, max_length=2),
        ),
    ]
