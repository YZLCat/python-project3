"""
Django settings for the Blog project (Project 3 - personal blog).

The settings are intentionally kept simple and local-development friendly:
SQLite database, Django's default user model and the template/static folders
at the repository root.  See README.md for run instructions.
"""

import os
from pathlib import Path

# Repository root: the folder that contains manage.py, templates/ and static/.
BASE_DIR = Path(__file__).resolve().parent.parent

# SECURITY WARNING: a development key is fine for this course project.  Set
# DJANGO_SECRET_KEY in the environment if the project is ever deployed.
SECRET_KEY = os.environ.get(
    "DJANGO_SECRET_KEY",
    "django-insecure-dev-only-8$3k2z!q7w4t1y6u9i0o5p2s8d3f6g7h4j1l0m9c",
)

# Debug is on by default so the teaching team can run the project locally.
# Set DJANGO_DEBUG=0 for a production-like run.
DEBUG = os.environ.get("DJANGO_DEBUG", "1") == "1"

# Local development host names.  Keep "testserver" for Django's test client.
ALLOWED_HOSTS = os.environ.get(
    "DJANGO_ALLOWED_HOSTS", "127.0.0.1,localhost,testserver"
).split(",")

# Application definition
INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    # Project app: BlogPost model, public pages and author-only editing.
    "blogs.apps.BlogsConfig",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "Blog.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        # Project-level templates are shared by blogs and the login page.
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "Blog.wsgi.application"

# SQLite keeps the project self-contained and easy to reproduce.
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

# Django's default password validators.
AUTH_PASSWORD_VALIDATORS = [
    {"NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator"},
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]

# Chinese UI, China time zone (post dates on the homepage are local time).
LANGUAGE_CODE = "zh-hans"
TIME_ZONE = "Asia/Shanghai"
USE_I18N = True
USE_TZ = True

# Static files (CSS written for this project; no external CDN or images).
STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]
STATIC_ROOT = BASE_DIR / "staticfiles"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

# Authentication flow: guests are sent to /accounts/login/?next=... and
# signed-in users return to the homepage after login or logout.
LOGIN_URL = "login"
LOGIN_REDIRECT_URL = "blogs:index"
LOGOUT_REDIRECT_URL = "blogs:index"
