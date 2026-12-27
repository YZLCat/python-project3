"""Automated tests for the blog.

Run with:  python manage.py test

They cover the three behaviours required by Project 3:
1. every post is public;
2. a signed-in author can publish and edit;
3. only the owner may edit, and guests are sent to the login page.
"""

from datetime import timedelta
from urllib.parse import parse_qs, urlparse

from django.contrib.admin.sites import AdminSite
from django.contrib.auth.models import User
from django.test import RequestFactory, TestCase
from django.urls import reverse
from django.utils import timezone

from .admin import BlogPostAdmin
from .models import BlogPost


class BlogPostModelTests(TestCase):
    """Small checks on the model itself."""

    @classmethod
    def setUpTestData(cls):
        cls.author = User.objects.create_user(
            username="mina",
            password="test-pass-123",
            first_name="Mina",
            last_name="Lin",
        )

    def test_str_returns_the_title(self):
        post = BlogPost.objects.create(title="标题", text="正文", owner=self.author)
        self.assertEqual(str(post), "标题")
        self.assertEqual(post.get_absolute_url(), reverse("blogs:post_detail", args=[post.pk]))

    def test_date_added_is_set_automatically(self):
        before = timezone.now()
        post = BlogPost.objects.create(title="自动日期", text="正文", owner=self.author)
        self.assertIsNotNone(post.date_added)
        self.assertGreaterEqual(post.date_added, before)

    def test_author_name_prefers_full_name_then_username(self):
        post = BlogPost.objects.create(title="作者", text="正文", owner=self.author)
        self.assertEqual(post.author_name, "Mina Lin")

        plain_user = User.objects.create_user(username="kai", password="test-pass-123")
        post.owner = plain_user
        self.assertEqual(post.author_name, "kai")

    def test_posts_are_ordered_newest_first(self):
        old = BlogPost.objects.create(
            title="较早",
            text="正文",
            owner=self.author,
            date_added=timezone.now() - timedelta(days=2),
        )
        new = BlogPost.objects.create(
            title="较新",
            text="正文",
            owner=self.author,
            date_added=timezone.now(),
        )
        self.assertEqual(list(BlogPost.objects.all()), [new, old])

    def test_admin_sets_owner_to_the_signed_in_user(self):
        admin_user = User.objects.create_superuser(
            username="admin", email="", password="test-pass-123"
        )
        request = RequestFactory().post("/admin/blogs/blogpost/add/")
        request.user = admin_user
        post = BlogPost(title="后台文章", text="正文")
        BlogPostAdmin(BlogPost, AdminSite()).save_model(
            request, post, form=None, change=False
        )
        self.assertEqual(post.owner, admin_user)
        self.assertTrue(BlogPost.objects.filter(pk=post.pk, owner=admin_user).exists())


class PublicPageTests(TestCase):
    """Guests can read everything; editing needs login."""

    @classmethod
    def setUpTestData(cls):
        cls.author = User.objects.create_user(
            username="mina",
            password="test-pass-123",
            first_name="Mina",
            last_name="Lin",
        )
        cls.other = User.objects.create_user(username="kai", password="test-pass-123")
        cls.post = BlogPost.objects.create(
            title="公开文章",
            text="第一段。\n\n第二段。",
            owner=cls.author,
        )

    def test_guest_can_read_homepage_and_post_detail(self):
        home = self.client.get(reverse("blogs:index"))
        self.assertEqual(home.status_code, 200)
        self.assertContains(home, "公开文章")
        self.assertContains(home, "Mina Lin")

        detail = self.client.get(self.post.get_absolute_url())
        self.assertEqual(detail.status_code, 200)
        self.assertContains(detail, "公开文章")
        self.assertContains(detail, "第一段。")
        self.assertContains(detail, "第二段。")
        self.assertNotContains(detail, "编辑这篇文章")

    def test_homepage_lists_all_posts_newest_first(self):
        older = BlogPost.objects.create(
            title="更早的文章",
            text="旧正文",
            owner=self.author,
            date_added=timezone.now() - timedelta(days=1),
        )
        response = self.client.get(reverse("blogs:index"))
        titles = [post.title for post in response.context["posts"]]
        self.assertEqual(titles, ["公开文章", "更早的文章"])
        self.assertContains(response, older.title)

    def test_guest_is_redirected_to_login_for_new_post(self):
        url = reverse("blogs:new_post")
        response = self.client.get(url)
        self.assertEqual(response.status_code, 302)
        self._assert_login_redirect(response, url)

        response = self.client.post(url, {"title": "游客文章", "text": "不能保存"})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(BlogPost.objects.count(), 1)

    def test_guest_is_redirected_to_login_for_edit(self):
        url = reverse("blogs:edit_post", args=[self.post.pk])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 302)
        self._assert_login_redirect(response, url)

        response = self.client.post(url, {"title": "游客修改", "text": "不能保存"})
        self.assertEqual(response.status_code, 302)
        self.post.refresh_from_db()
        self.assertEqual(self.post.title, "公开文章")

    def _assert_login_redirect(self, response, expected_next):
        parts = urlparse(response.url)
        self.assertEqual(parts.path, reverse("login"))
        self.assertEqual(parse_qs(parts.query)["next"][0], expected_next)

    def test_edit_link_is_shown_only_to_the_owner(self):
        url = self.post.get_absolute_url()
        self.assertNotContains(self.client.get(url), url + "edit/")

        self.client.force_login(self.other)
        self.assertNotContains(self.client.get(url), "编辑这篇文章")

        self.client.force_login(self.author)
        self.assertContains(self.client.get(url), "编辑这篇文章")


class AuthorActionTests(TestCase):
    """A signed-in author can publish and edit their own posts."""

    @classmethod
    def setUpTestData(cls):
        cls.author = User.objects.create_user(
            username="mina",
            password="test-pass-123",
            first_name="Mina",
            last_name="Lin",
        )
        cls.other = User.objects.create_user(username="kai", password="test-pass-123")

    def test_author_can_create_a_post_and_becomes_its_owner(self):
        self.client.force_login(self.author)
        url = reverse("blogs:new_post")
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.context["form"].is_bound)

        response = self.client.post(
            url, {"title": "新文章", "text": "这是刚发布的正文。"}
        )
        self.assertEqual(response.status_code, 302)
        post = BlogPost.objects.get(title="新文章")
        self.assertEqual(post.owner, self.author)
        self.assertIsNotNone(post.date_added)
        self.assertRedirects(response, post.get_absolute_url())

    def test_author_can_edit_own_post_in_place(self):
        post = BlogPost.objects.create(title="旧标题", text="旧正文", owner=self.author)
        original_date = post.date_added
        self.client.force_login(self.author)

        form_page = self.client.get(reverse("blogs:edit_post", args=[post.pk]))
        self.assertContains(form_page, "旧标题")
        self.assertContains(form_page, "旧正文")

        response = self.client.post(
            reverse("blogs:edit_post", args=[post.pk]),
            {"title": "新标题", "text": "新正文"},
        )
        self.assertRedirects(response, post.get_absolute_url())
        post.refresh_from_db()
        self.assertEqual(post.title, "新标题")
        self.assertEqual(post.text, "新正文")
        self.assertEqual(post.owner, self.author)
        self.assertEqual(post.date_added, original_date)
        self.assertEqual(BlogPost.objects.count(), 1)

    def test_other_signed_in_user_cannot_edit_someone_elses_post(self):
        post = BlogPost.objects.create(title="Mina 的文章", text="原文", owner=self.author)
        self.client.force_login(self.other)
        edit_url = reverse("blogs:edit_post", args=[post.pk])

        response = self.client.get(edit_url)
        self.assertEqual(response.status_code, 403)
        self.assertContains(response, "只有文章的作者可以编辑这篇文章", status_code=403)

        response = self.client.post(edit_url, {"title": "Kai 的修改", "text": "改了"})
        self.assertEqual(response.status_code, 403)
        post.refresh_from_db()
        self.assertEqual(post.title, "Mina 的文章")
        self.assertEqual(post.text, "原文")

    def test_invalid_form_shows_errors_and_does_not_create_a_post(self):
        self.client.force_login(self.author)
        response = self.client.post(reverse("blogs:new_post"), {"title": "", "text": ""})
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "请填写文章标题。")
        self.assertContains(response, "请填写文章正文。")
        self.assertEqual(BlogPost.objects.count(), 0)
