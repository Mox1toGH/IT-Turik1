from django.db import migrations


EMPTY_DOCUMENT = {'type': 'doc', 'content': []}


def backfill_round_rich_text(apps, schema_editor):
    Round = apps.get_model('tournaments', 'Round')
    database = schema_editor.connection.alias
    for field_name in ('description', 'tech_requirements', 'must_have_requirements'):
        field = Round.objects.using(database)
        field.filter(**{f'{field_name}__isnull': True}).update(**{field_name: EMPTY_DOCUMENT})
        field.filter(**{field_name: {}}).update(**{field_name: EMPTY_DOCUMENT})


class Migration(migrations.Migration):
    dependencies = [
        ('tournaments', '0019_tournament_finished_at'),
    ]

    operations = [
        migrations.RunPython(backfill_round_rich_text, migrations.RunPython.noop),
    ]
