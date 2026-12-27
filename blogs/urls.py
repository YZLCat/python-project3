"""URLs for the blog app (mounted at the site root by Blog/urls.py)."""

from django.urls import path

from . import views

app_name = "blogs"

urlpatterns = [
    # "/" -> public homepage with all posts.
    path("", views.index, name="index"),
    # "/posts/new/" -> new post form (login required).
    path("posts/new/", views.new_post, name="new_post"),
    # "/posts/<id>/" -> public full text of one post.
    path("posts/<int:post_id>/", views.post_detail, name="post_detail"),
    # "/posts/<id>/edit/" -> edit form (login + owner required).
    path("posts/<int:post_id>/edit/", views.edit_post, name="edit_post"),
]
