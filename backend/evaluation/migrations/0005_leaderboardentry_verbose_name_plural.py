from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('evaluation', '0004_leaderboardentry_rounds_breakdown'),
    ]

    operations = [
        migrations.AlterModelOptions(
            name='leaderboardentry',
            options={
                'ordering': ['rank'],
                'unique_together': {('tournament', 'round', 'team')},
                'verbose_name_plural': 'leaderboard entries',
            },
        ),
    ]
