from django.db import migrations, models


def copy_taggit_data(apps, schema_editor):
    connection = schema_editor.connection
    tables = set(connection.introspection.table_names())
    if "taggit_tag" not in tables or "taggit_taggeditem" not in tables:
        return

    with connection.cursor() as cursor:
        cursor.execute(
            "SELECT id FROM django_content_type WHERE app_label = %s AND model = %s",
            ["blog", "post"],
        )
        row = cursor.fetchone()
        if not row:
            return
        content_type_id = row[0]

        cursor.execute("SELECT id, name, slug FROM taggit_tag")
        for tag_id, name, slug in cursor.fetchall():
            cursor.execute(
                "INSERT OR IGNORE INTO blog_tag (id, name, slug) VALUES (%s, %s, %s)",
                [tag_id, name, slug],
            )

        cursor.execute(
            """
            SELECT object_id, tag_id
            FROM taggit_taggeditem
            WHERE content_type_id = %s
            """,
            [content_type_id],
        )
        for post_id, tag_id in cursor.fetchall():
            cursor.execute(
                "INSERT OR IGNORE INTO blog_post_tags (post_id, tag_id) VALUES (%s, %s)",
                [post_id, tag_id],
            )


class Migration(migrations.Migration):
    dependencies = [("blog", "0004_post_tags")]

    operations = [
        migrations.CreateModel(
            name="Tag",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("name", models.CharField(max_length=50, unique=True)),
                ("slug", models.SlugField(max_length=60, unique=True)),
            ],
            options={"ordering": ["name"]},
        ),
        migrations.AddField(
            model_name="post",
            name="tags",
            field=models.ManyToManyField(blank=True, related_name="posts", to="blog.tag"),
        ),
        migrations.RunPython(copy_taggit_data, migrations.RunPython.noop),
    ]
