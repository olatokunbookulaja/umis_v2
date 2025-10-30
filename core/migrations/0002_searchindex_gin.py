from __future__ import annotations

from django.db import migrations


def create_gin_index(apps, schema_editor):
    try:
        if schema_editor.connection.vendor != "postgresql":
            return
        with schema_editor.connection.cursor() as cur:
            cur.execute(
                "CREATE INDEX IF NOT EXISTS core_searchindex_search_vector_gin ON core_searchindex USING GIN (search_vector);"
            )
    except Exception:
        # Non-fatal in dev/non-PG environments
        pass


def drop_gin_index(apps, schema_editor):
    try:
        if schema_editor.connection.vendor != "postgresql":
            return
        with schema_editor.connection.cursor() as cur:
            cur.execute(
                "DROP INDEX IF EXISTS core_searchindex_search_vector_gin;"
            )
    except Exception:
        pass


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0001_enable_pg_trgm"),
    ]

    operations = [
        migrations.RunPython(create_gin_index, reverse_code=drop_gin_index),
    ]

