"""Root URL configuration: admin, authentication and the blog app."""

from django.contrib import admin
from django.contrib.auth import views as auth_views
from django.urls import include, path

urlpatterns = [
    # Django admin: the superuser creates the first two posts here.
    path("admin/", admin.site.urls),
    # Login / logout use Django's built-in views with our own templates.
    path(
        "accounts/login/",
        auth_views.LoginView.as_view(
            template_name="blogs/login.html", redirect_authenticated_user=True
        ),
        name="login",
    ),
    path("accounts/logout/", auth_views.LogoutView.as_view(), name="logout"),
    # Homepage, post detail, new post and edit post.
    path("", include("blogs.urls")),
]
