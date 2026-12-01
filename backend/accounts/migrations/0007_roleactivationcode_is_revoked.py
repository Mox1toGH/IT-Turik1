from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('accounts', '0006_user_google_calendar_connected_and_more'),
    ]

    operations = [
        migrations.AddField(
            model_name='roleactivationcode',
            name='is_revoked',
            field=models.BooleanField(default=False),
        ),
    ]
