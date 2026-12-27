"""Create the demo accounts and the two initial posts.

Usage:
    python manage.py migrate
    python manage.py seed_demo

It creates the superuser/author ``liuzhongyi``, the two ordinary accounts
``mina`` and ``kai``, and the two short posts that the assignment asks for.
The third post used for the edit/ownership demonstration is published in the
browser (see README.md), so this command always starts from the same
"two posts" state.

The command is idempotent: running it again keeps existing rows and only fills
in what is missing.  Demo passwords can be overridden with BLOG_DEMO_PASSWORD.
"""

import os
from datetime import timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone

from blogs.models import BlogPost

DEFAULT_PASSWORD = "BlogDemo2026!"


class Command(BaseCommand):
    help = "Create demo users (liuzhongyi, mina, kai) and sample blog posts."

    def handle(self, *args, **options):
        password = os.environ.get("BLOG_DEMO_PASSWORD", DEFAULT_PASSWORD)

        # 1) Superuser: the blog owner.  The two initial posts are owned by
        #    this account, as if they had been added in the Django admin.
        owner = self._ensure_user(
            username="liuzhongyi",
            password=password,
            first_name="刘中益",
            last_name="",
            is_staff=True,
            is_superuser=True,
            email="liuzhongyi@example.com",
        )
        # 2) Two ordinary accounts used to demonstrate the access rules.
        self._ensure_user(
            username="mina",
            password=password,
            first_name="Mina",
            last_name="Lin",
            email="mina@example.com",
        )
        self._ensure_user(
            username="kai",
            password=password,
            first_name="Kai",
            last_name="Chen",
            email="kai@example.com",
        )

        local_now = timezone.localtime()
        first_date = (local_now - timedelta(days=7)).replace(
            hour=20, minute=30, second=0, microsecond=0
        )
        second_date = (local_now - timedelta(days=3)).replace(
            hour=9, minute=15, second=0, microsecond=0
        )

        # The two posts the assignment asks for.
        self._ensure_post(
            owner,
            "从零开始：把学到的东西写下来",
            (
                "这个博客是我的 Python 课程项目。首页很简单：先介绍我是谁，"
                "再按时间列出所有文章。\n\n"
                "以前我习惯把笔记散落在不同的文件里，过几天就找不到。开一个自己的"
                "博客，把每次遇到的问题、最后的解决办法和踩过的坑写下来，回头复习会"
                "轻松很多。\n\n"
                "第一篇文章不打算讲大道理。就从这里开始，慢慢把每周学到的东西放进来。"
            ),
            first_date,
        )
        self._ensure_post(
            owner,
            "为什么给博客加上登录和作者权限",
            (
                "只读的博客很好做，难的是让“写”这件事也安全。这个项目里，游客可以"
                "自由阅读所有文章；登录用户可以发布新文章；但编辑一篇文章之前，程序"
                "会先检查当前用户是不是它的作者。\n\n"
                "我把新增和编辑拆成两个页面：新增时把当前登录用户设为作者，编辑时只"
                "更新原来那一条记录。哪怕有人手动拼出编辑文章的网址或伪造 POST 请求，"
                "只要不是作者，服务器也会返回 403。"
            ),
            second_date,
        )

        self.stdout.write(self.style.SUCCESS("演示数据已准备好（2 位普通用户 + 2 篇初始文章）。"))
        self.stdout.write(f"  超级用户 / 作者: liuzhongyi  (密码: {password})")
        self.stdout.write(f"  普通作者:        mina        (密码: {password})")
        self.stdout.write(f"  另一个普通用户:  kai         (密码: {password})")
        self.stdout.write("  登录地址: http://127.0.0.1:8000/accounts/login/")
        self.stdout.write("  后台地址: http://127.0.0.1:8000/admin/")

    # ------------------------------------------------------------------
    # helpers
    # ------------------------------------------------------------------
    def _ensure_user(
        self,
        *,
        username,
        password,
        first_name="",
        last_name="",
        email="",
        is_staff=False,
        is_superuser=False,
    ):
        user, created = User.objects.get_or_create(username=username)
        user.first_name = first_name
        user.last_name = last_name
        user.email = email
        user.is_staff = is_staff
        user.is_superuser = is_superuser
        # Keep the demo password predictable when the command is re-run.
        user.set_password(password)
        user.save()
        state = "created" if created else "updated"
        self.stdout.write(f"[users] {username} ({state})")
        return user

    def _ensure_post(self, owner, title, text, date_added):
        post, created = BlogPost.objects.get_or_create(
            title=title,
            owner=owner,
            defaults={"text": text, "date_added": date_added},
        )
        state = "created" if created else "kept"
        self.stdout.write(f"[posts] {post.pk}: {title} ({state})")
        return post
