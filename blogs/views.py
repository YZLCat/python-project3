"""Blog views.

Access rules implemented here:
* the homepage and every post detail page are public;
* creating a post requires a signed-in user;
* editing a post requires a signed-in user *and* that user must be its owner.
"""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import get_object_or_404, redirect, render

from .forms import BlogPostForm
from .models import BlogPost


def index(request):
    """Homepage: author introduction + every post, newest first."""
    posts = BlogPost.objects.select_related("owner").order_by("-date_added", "-id")
    return render(request, "blogs/index.html", {"posts": posts})


def post_detail(request, post_id):
    """Full text of one post.  Anyone (including a guest) may read it."""
    post = get_object_or_404(BlogPost.objects.select_related("owner"), pk=post_id)
    # The template shows the edit link only when this flag is true.  The real
    # protection still lives in edit_post() below -- hiding a link is not
    # security.
    can_edit = request.user.is_authenticated and post.owner_id == request.user.id
    return render(
        request,
        "blogs/post_detail.html",
        {"post": post, "can_edit": can_edit},
    )


@login_required
def new_post(request):
    """Create a post and make the signed-in user its owner."""
    if request.method == "POST":
        form = BlogPostForm(request.POST)
        if form.is_valid():
            # commit=False lets us add the owner before the row is saved.
            post = form.save(commit=False)
            post.owner = request.user
            post.save()
            messages.success(request, "文章已发布。")
            return redirect("blogs:post_detail", post_id=post.id)
    else:
        form = BlogPostForm()
    return render(
        request,
        "blogs/post_form.html",
        {"form": form, "page_title": "写新文章"},
    )


@login_required
def edit_post(request, post_id):
    """Edit an existing post, but only if the signed-in user owns it.

    The ownership check runs before the form is processed, so another
    signed-in user gets HTTP 403 even when they send a crafted POST request.
    """
    post = get_object_or_404(BlogPost.objects.select_related("owner"), pk=post_id)

    # Crucial ownership check: compare the post's owner with request.user.
    if post.owner_id != request.user.id:
        raise PermissionDenied("只有文章的作者可以编辑这篇文章。")

    if request.method == "POST":
        # Bind the form to the existing row, so saving updates it in place.
        form = BlogPostForm(request.POST, instance=post)
        if form.is_valid():
            post = form.save(commit=False)
            # The owner never changes during an edit.
            post.owner = request.user
            post.save()
            messages.success(request, "修改已保存。")
            return redirect("blogs:post_detail", post_id=post.id)
    else:
        # GET: pre-fill the form with the existing title and text.
        form = BlogPostForm(instance=post)
    return render(
        request,
        "blogs/post_form.html",
        {"form": form, "post": post, "page_title": "编辑文章"},
    )
