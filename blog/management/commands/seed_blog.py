from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from blog.models import Comment, Post, Tag


class Command(BaseCommand):
    help = "Populate the blog with demo content if the database is empty."

    def handle(self, *args, **options):
        if Post.objects.exists():
            self.stdout.write(self.style.SUCCESS("Blog already contains posts."))
            return

        user_model = get_user_model()
        author, _ = user_model.objects.get_or_create(
            username="demo_author",
            defaults={
                "email": "demo@example.com",
                "first_name": "Demo",
                "last_name": "Author",
            },
        )

        django_tag, _ = Tag.objects.get_or_create(name="django", slug="django")
        python_tag, _ = Tag.objects.get_or_create(name="python", slug="python")
        web_tag, _ = Tag.objects.get_or_create(name="web", slug="web")

        posts_data = [
            {
                "title": "My first post",
                "slug": "my-first-post",
                "body": (
                    "Этот пост показывает, как выглядит стартовая публикация в учебном блоге.\n\n"
                    "После деплоя на Render сайт сразу будет наполнен контентом, поэтому ссылку уже можно показывать другим людям."
                ),
                "tags": [django_tag, web_tag, python_tag],
            },
            {
                "title": "My Second Post",
                "slug": "my-second-post",
                "body": (
                    "Во втором посте можно показать работу тегов, комментариев и поиска.\n\n"
                    "Такая подготовка особенно полезна для демонстрации преподавателю."
                ),
                "tags": [django_tag, python_tag],
            },
            {
                "title": "Пост с Markdown разметкой",
                "slug": "post-s-markdown-razmetkoj",
                "body": (
                    "# Заголовок\n\n"
                    "Здесь можно использовать **Markdown**, списки и обычный текст.\n\n"
                    "- комментарии\n"
                    "- похожие посты\n"
                    "- RSS и sitemap"
                ),
                "tags": [django_tag, python_tag],
            },
        ]

        created_posts = []
        for index, item in enumerate(posts_data):
            post = Post.objects.create(
                title=item["title"],
                slug=item["slug"],
                author=author,
                body=item["body"],
                publish=timezone.now() - timezone.timedelta(days=2 - index),
                status=Post.Status.PUBLISHED,
            )
            post.tags.set(item["tags"])
            created_posts.append(post)

        Comment.objects.create(
            post=created_posts[0],
            name="Алексей",
            email="aleksey@example.com",
            body="Отличный пример стартового поста для демонстрации проекта.",
            active=True,
        )
        Comment.objects.create(
            post=created_posts[1],
            name="Мария",
            email="maria@example.com",
            body="Хорошо видно, как работает система комментариев.",
            active=True,
        )
        Comment.objects.create(
            post=created_posts[2],
            name="Иван",
            email="ivan@example.com",
            body="Markdown на странице отображается аккуратно и читаемо.",
            active=True,
        )

        self.stdout.write(self.style.SUCCESS("Demo blog content created."))
