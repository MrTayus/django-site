from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Comment, Post, Tag


class BlogProjectTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="tester", password="secret123")
        self.tag = Tag.objects.create(name="django", slug="django")
        self.post = Post.objects.create(
            title="Test post",
            slug="test-post",
            author=self.user,
            body="Text about Django blog project",
            publish=timezone.now(),
            status=Post.Status.PUBLISHED,
        )
        self.post.tags.add(self.tag)

    def test_post_list_works(self):
        response = self.client.get(reverse("blog:post_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.post.title)

    def test_tag_filter_works(self):
        response = self.client.get(reverse("blog:post_list_by_tag", args=[self.tag.slug]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.post.title)

    def test_search_page_works(self):
        response = self.client.get(reverse("blog:post_search"), {"query": "Django"})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.post.title)

    def test_comment_can_be_created(self):
        response = self.client.post(
            reverse("blog:post_comment", args=[self.post.id]),
            {"name": "Ann", "email": "ann@example.com", "body": "Nice post"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(Comment.objects.filter(post=self.post, name="Ann").exists())
