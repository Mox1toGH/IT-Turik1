from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('teams', '0006_alter_team_name_unique')]

    operations = [
        migrations.AddField(
            model_name='team',
            name='age_category',
            field=models.CharField(
                choices=[('younger', 'Younger (10-13)'), ('older', 'Older (14-17)')],
                default='younger',
                max_length=16,
            ),
        ),
    ]
