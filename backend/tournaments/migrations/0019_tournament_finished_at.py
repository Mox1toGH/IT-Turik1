from django.db import migrations, models
from django.db.models import F


def backfill_finished_at(apps, schema_editor):
    Tournament = apps.get_model('tournaments', 'Tournament')
    Tournament.objects.filter(status='finished', finished_at__isnull=True).update(
        finished_at=F('updated_at')
    )


class Migration(migrations.Migration):
    dependencies = [
        ('tournaments', '0018_tournament_banner'),
    ]

    operations = [
        migrations.AddField(
            model_name='tournament',
            name='finished_at',
            field=models.DateTimeField(blank=True, null=True),
        ),
        migrations.RunPython(backfill_finished_at, migrations.RunPython.noop),
    ]
