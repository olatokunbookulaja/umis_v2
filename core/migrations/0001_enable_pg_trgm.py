from __future__ import annotations

from django.db import migrations


def enable_pg_trgm(apps, schema_editor):
    try:
        if schema_editor.connection.vendor != "postgresql":
            return
        with schema_editor.connection.cursor() as cursor:
            cursor.execute("CREATE EXTENSION IF NOT EXISTS pg_trgm;")
    except Exception:
        # Non-fatal: search gracefully falls back without trigram support
        pass


def disable_pg_trgm(apps, schema_editor):
    try:
        if schema_editor.connection.vendor != "postgresql":
            return
        with schema_editor.connection.cursor() as cursor:
            cursor.execute("DROP EXTENSION IF EXISTS pg_trgm;")
    except Exception:
        pass


class Migration(migrations.Migration):
    dependencies = []

    operations = [
        migrations.RunPython(enable_pg_trgm, reverse_code=disable_pg_trgm),
    ]

