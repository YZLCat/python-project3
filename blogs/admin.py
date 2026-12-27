"""Admin configuration: the superuser adds the first two posts here."""

from django.contrib import admin

from .models import BlogPost

# Text shown at the top of the Django admin site.
admin.site.site_header = "个人博客 · 管理后台"
admin.site.site_title = "个人博客"
admin.site.index_title = "内容管理"


@admin.register(BlogPost)
class BlogPostAdmin(admin.ModelAdmin):
    """List, add and inspect posts.  The author is filled in automatically."""

    list_display = ("title", "owner", "date_added")
    list_filter = ("owner", "date_added")
    search_fields = ("title", "text")
    date_hierarchy = "date_added"
    ordering = ("-date_added",)

    # The author is always the signed-in administrator for posts created in
    # the admin, and it is shown read-only afterwards so it cannot be changed
    # by accident.
    fields = ("title", "text", "date_added", "owner")
    readonly_fields = ("owner",)

    def save_model(self, request, obj, form, change):
        """Set owner to the current admin user when a post is first created."""
        if not obj.owner_id:
            obj.owner = request.user
        super().save_model(request, obj, form, change)
