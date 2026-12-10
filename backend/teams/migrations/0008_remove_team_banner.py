from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [('teams', '0007_team_age_category')]

    operations = [migrations.RemoveField(model_name='team', name='banner')]
