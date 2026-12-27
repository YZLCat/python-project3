"""Forms used by the new-post and edit-post pages."""

from django import forms

from .models import BlogPost


class BlogPostForm(forms.ModelForm):
    """Only title and text are editable; owner and date are set by the view.

    Keeping ``owner`` out of the form is important: a visitor cannot forge a
    POST field to claim somebody else's article.
    """

    class Meta:
        model = BlogPost
        fields = ["title", "text"]
        labels = {
            "title": "标题",
            "text": "正文",
        }
        widgets = {
            "title": forms.TextInput(
                attrs={
                    "class": "input",
                    "placeholder": "给文章起一个标题",
                    "autocomplete": "off",
                }
            ),
            "text": forms.Textarea(
                attrs={
                    "class": "textarea",
                    "placeholder": "写下你的正文。支持换行，内容会以纯文本安全地显示。",
                    "rows": 14,
                }
            ),
        }
        error_messages = {
            "title": {"required": "请填写文章标题。"},
            "text": {"required": "请填写文章正文。"},
        }
