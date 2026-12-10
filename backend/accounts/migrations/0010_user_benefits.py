from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('accounts', '0009_user_school_name')]

    operations = [
        migrations.AddField(
            model_name='user',
            name='benefits',
            field=models.JSONField(blank=True, default=list),
        ),
        migrations.AddField(
            model_name='user',
            name='benefits_other',
            field=models.CharField(blank=True, max_length=500),
        ),
    ]
