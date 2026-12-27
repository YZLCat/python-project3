"""Database model for a blog post.

One row in ``BlogPost`` is one article.  ``owner`` links the article to the
Django user who wrote it, which is what makes the private editing rule
possible (see ``views.edit_post``).
"""

from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils import timezone


class BlogPost(models.Model):
    """A single article shown on the homepage and on its own detail page."""

    # Fields required by the assignment: title, text, date_added, owner.
    title = models.CharField("标题", max_length=200)
    text = models.TextField("正文")
    # Records when the post was created.  The public form never exposes this
    # field; the admin can adjust it (useful for importing older articles).
    date_added = models.DateTimeField("发布时间", default=timezone.now)
    # The signed-in user who wrote the post.  Deleting a user deletes their
    # posts as well, which keeps the database consistent.
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="blog_posts",
        verbose_name="作者",
    )

    class Meta:
        verbose_name = "文章"
        verbose_name_plural = "文章"
        # Newest first.  The primary key is a stable tie-breaker for posts
        # created in the same second (e.g. during automated tests).
        ordering = ["-date_added", "-id"]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("blogs:post_detail", args=[self.pk])

    @property
    def author_name(self):
        """Display name: first/last name when available, username otherwise."""
        return self.owner.get_full_name() or self.owner.get_username()
