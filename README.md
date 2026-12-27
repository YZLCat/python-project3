# 个人博客（Personal Blog）— Python 程序设计项目三

用 Django 搭建的个人博客：首页介绍作者并按日期列出全部文章；游客无需登录即可阅读；登录作者可以发布新文章、编辑自己的文章；其他账号尝试编辑会被拒绝。

- 项目：`Blog`　应用：`blogs`　模型：`BlogPost`
- 技术栈：Python 3.12、Django 5.2.20、SQLite、Django 模板 + 手写 CSS
- 演示数据：`db.sqlite3` 已随仓库提交（3 篇文章、3 个账号），可直接运行检查
- 实验报告：`report/Project3_实验报告.pdf`
- GitHub 仓库：<https://github.com/YZLCat/python-project3>

---

## 1. 功能清单

| 功能 | 说明 |
| --- | --- |
| 公开首页 ` / ` | 介绍作者；按 `date_added` 倒序列出全部文章；显示标题、日期、作者、摘要与“阅读全文” |
| 文章详情 ` /posts/<id>/ ` | 游客可读全文；作者额外看到“你是作者”与“编辑这篇文章” |
| 新增文章 ` /posts/new/ ` | 需要登录；只提交标题和正文；保存时服务器端把 `owner` 设为 `request.user` |
| 编辑文章 ` /posts/<id>/edit/ ` | 需要登录且必须是文章作者；先校验 `owner` 再处理表单；只更新原记录 |
| 登录 / 退出 | Django 自带认证视图 + 自定义登录模板；退出使用 POST + CSRF |
| Django Admin ` /admin/ ` | 超级用户录入初始文章；`save_model` 自动填作者，`owner` 只读 |
| 403 页面 | 其他已登录用户访问编辑地址时返回 HTTP 403（不是简单的重定向或隐藏按钮） |
| 测试 | `blogs/tests.py` 共 14 个 TestCase，覆盖公开阅读、登录保护、作者新增/编辑、越权 403 等 |

## 2. 快速开始

环境：Python 3.12（已验证 3.12.14）、Django 5.2.20、SQLite。

> 注意：Django 5.2 LTS 官方支持 Python 3.10–3.13；本机验证使用 3.12.14。如果系统默认是 Python 3.14，请用 Python 3.12/3.13 创建虚拟环境，避免版本不兼容。

以下命令都在**仓库根目录**（与 `manage.py` 同一层）执行。

### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

如果 PowerShell 禁止激活脚本，也可以直接使用虚拟环境里的 Python：

```powershell
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_demo
.\.venv\Scripts\python.exe manage.py runserver
```

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

打开 <http://127.0.0.1:8000/>，后台为 <http://127.0.0.1:8000/admin/>。

> 仓库自带的 `db.sqlite3` 已经包含演示数据，执行 `migrate` 是安全的；不想使用自带数据时，删除 `db.sqlite3` 后再执行 `migrate` 和 `seed_demo`。
>
> `seed_demo` 会创建 3 个账号和 **2 篇初始文章**（日期为运行命令时的 7 天前与 3 天前）。报告里的第 3 篇文章是 Mina 通过 `/posts/new/` 表单发布的，仓库自带的数据库中保留了这次演示的结果。
>
> 当前仓库自带的 `db.sqlite3` 中，两篇初始文章是通过 Django Admin 的“增加 文章”录入的（`owner` 由 `save_model` 自动填为 `liuzhongyi`），第 3 篇由 Mina 通过前台表单发布。`seed_demo` 是在没有数据库时快速重建等价初始两篇的便捷方式（直接写库，作者同样是 `liuzhongyi`）。

## 3. 演示账号

| 用户名 | 密码 | 身份 | 用途 |
| --- | --- | --- | --- |
| `liuzhongyi` | `BlogDemo2026!` | 超级用户 / 作者（显示名“刘中益”） | 在 admin 中创建两篇初始文章 |
| `mina` | `BlogDemo2026!` | 普通用户（显示名 Mina Lin） | 报告里新增并编辑第 3 篇文章 |
| `kai` | `BlogDemo2026!` | 普通用户（显示名 Kai Chen） | 报告里尝试编辑 Mina 的文章，得到 403 |

以上账号仅用于本地演示。`seed_demo` 每次运行会重置这 3 个账号的密码；可用环境变量 `BLOG_DEMO_PASSWORD` 覆盖（例如 `$env:BLOG_DEMO_PASSWORD = "MyPassword123!"`）。

## 4. 页面与权限

| 地址 | 游客 | 登录作者 | 其他登录用户 |
| --- | --- | --- | --- |
| `/` 首页 | 200 可读 | 200 可读 | 200 可读 |
| `/posts/<id>/` 详情 | 200 可读 | 200 可读 | 200 可读 |
| `/posts/new/` 新增 | 302 → 登录页 | 200，可发布 | 200，可发布自己的文章 |
| `/posts/<id>/edit/` 编辑 | 302 → 登录页 | 200，仅自己的文章 | 403 拒绝 |
| `/accounts/login/` | 200 | 已登录时重定向首页 | 已登录时重定向首页 |
| `/admin/` | 302 → 登录页 | 非 staff 无权限 | 仅超级用户可用 |

登录保护使用 `@login_required`；编辑视图中的关键判断是：

```python
if post.owner_id != request.user.id:
    raise PermissionDenied("只有文章的作者可以编辑这篇文章。")
```

模板只对所有者显示编辑入口（`can_edit`），但真正的限制在服务器端。

## 5. 复现报告中的验证

以下步骤对应 `report/Project3_实验报告.pdf` 第 4–5 页的截图。若要得到与报告完全一致的“两篇初始文章”状态，先删除 `db.sqlite3`，重新执行 `migrate` 和 `seed_demo`（或者只删除 Mina 的那篇文章）。

1. **游客阅读**：不登录访问 `/`。首页显示两篇初始文章（`seed_demo` 的日期是运行命令时的 7 天前与 3 天前；报告截图对应 12 月 18 日 / 12 月 22 日），右上角只有“登录”，没有“写文章”。
2. **游客尝试写作**：直接访问 `/posts/new/`。应跳转到 `/accounts/login/?next=/posts/new/`；不是作者的已登录用户直接访问 `/posts/<id>/edit/` 会被拒绝。
3. **超级用户录入**：登录 `liuzhongyi`，打开 `/admin/blogs/blogpost/`，应看到两篇初始文章，作者列为 `liuzhongyi`。也可以用“增加 文章”再添加文章；`save_model` 会把作者自动设为当前管理员。
4. **作者发布**：退出后登录 `mina`，访问 `/posts/new/`，填写：
   - 标题：`Mina 的学习记录：先写下来`
   - 正文：`这是我第一次在别人的博客上发文章。写之前有点紧张，落笔之后才发现，记录的过程本身就是在整理思路。`（空一行）`先把想到的写下来，再回头修改标题和句子。这个博客的编辑功能正好可以做到这一点：改完保存，还是同一篇文章，只是内容更清楚了。`
   保存后文章总数从 2 变为 3。
5. **作者编辑**：在刚发布文章的详情页点击“编辑这篇文章”。编辑页应预填原标题和正文。把标题改为 `Mina 的学习记录：先写下来，再慢慢改` 并保存；页面回到同一篇文章，顶部出现“修改已保存。”，文章数仍为 3（更新原行，而不是新增）。
6. **其他账号编辑**：退出后登录 `kai`，访问 Mina 那篇文章的编辑地址（把 `/posts/<id>/edit/` 换成文章的实际 id）。应看到 403 页面“这里不能由你来修改”。
7. **游客再看首页**：退出后访问 `/`，应看到 3 篇文章，日期倒序，右上角只有“登录”。

截图原始文件在 `report/evidence/`（文件名按上面的步骤编号），报告中的标注图在 `report/figures/`。

## 6. 运行测试

```bash
python manage.py test
```

预期结果：

```text
Found 14 test(s).
...
Ran 14 tests in ...
OK
```

测试覆盖：

- 模型：`__str__`、自动时间、作者显示名、日期倒序、admin `save_model` 自动 owner
- 公开页面：游客可读首页/详情、按日期倒序、编辑链接仅作者可见
- 游客：新增/编辑被 302 到登录页，`next` 保留原地址
- 作者：通过表单新增（owner 自动为当前用户）、编辑预填、原地更新且 date/owner 不变
- 其他登录用户：GET/POST 编辑均 403，数据库内容不变
- 表单：空标题/空正文显示中文错误，不创建新记录

## 7. 目录结构

```text
python-project3/
├─ manage.py
├─ README.md
├─ requirements.txt
├─ .gitignore
├─ db.sqlite3                 # 自带演示数据（3 篇文章）
├─ Blog/                      # Django 项目配置
│  ├─ settings.py
│  ├─ urls.py
│  ├─ asgi.py
│  └─ wsgi.py
├─ blogs/                     # 博客应用
│  ├─ models.py               # BlogPost：title / text / date_added / owner
│  ├─ forms.py                # 只含 title、text 的 ModelForm
│  ├─ views.py                # 首页、详情、新增、编辑（含权限判断）
│  ├─ urls.py
│  ├─ admin.py                # 后台配置，自动填写 owner
│  ├─ tests.py                # 14 个测试
│  ├─ migrations/
│  └─ management/commands/seed_demo.py
├─ templates/
│  ├─ base.html
│  ├─ 403.html
│  └─ blogs/                  # index / post_detail / post_form / login
├─ static/css/style.css       # 手写样式，无外部 CDN/图片
└─ report/
   ├─ Project3_实验报告.pdf
   ├─ Project3_实验报告.docx
   ├─ figures/                # 流程图与标注后的报告插图
   └─ evidence/               # 真实运行截图
```

## 8. 关键实现说明

- `BlogPost` 字段与题面一致：`title`（标题）、`text`（全文）、`date_added`（发布时间）、`owner`（作者，外键）。
- 新增表单不包含 `owner`。视图先 `form.save(commit=False)` 再写 `post.owner = request.user`，因此客户端在 POST 里伪造 `owner` 不会生效。
- 编辑视图在绑定表单之前就比对 `post.owner_id` 与 `request.user.id`；不匹配直接 `PermissionDenied`（HTTP 403）。`BlogPostForm(request.POST, instance=post)` 保证更新同一行。
- `owner` 在编辑时保持不变；`date_added` 在新增时由 `timezone.now` 默认填写，公开表单不显示、不可改。后台可对 `date_added` 做调整（便于录入旧文章），但 `owner` 只读。
- `admin.py` 的 `save_model` 在新建时把 `owner` 设为当前管理员；`readonly_fields = ("owner",)` 防止误改。
- 页面使用 Django 模板自动转义；正文按纯文本用 `linebreaks` 显示，不渲染任意 HTML。
- 没有自注册页面：演示账号由 `seed_demo` 管理命令创建，也可以在 admin 的“用户”里维护。这是本课程作业范围内的有意取舍。

## 9. 配置与安全说明

`Blog/settings.py` 支持以下环境变量：

| 变量 | 默认 | 说明 |
| --- | --- | --- |
| `DJANGO_SECRET_KEY` | 开发用占位密钥 | 生产环境务必替换 |
| `DJANGO_DEBUG` | `1` | 设为 `0` 关闭调试 |
| `DJANGO_ALLOWED_HOSTS` | `127.0.0.1,localhost,testserver` | 逗号分隔 |
| `BLOG_DEMO_PASSWORD` | `BlogDemo2026!` | `seed_demo` 创建的账号密码 |

这是本地课程项目，默认 `DEBUG=True`、使用 SQLite，不应直接作为公网服务部署。若部署，请先关闭 DEBUG、设置随机 SECRET_KEY、配置 ALLOWED_HOSTS、换用正式数据库并执行 `collectstatic`。本项目未要求公网部署。

## 10. 参考资料与素材

- 课程资料：`项目三- Web开发-个人博客作业要求.pptx`、`项目提交要求 (2).png`（提交要求适用于全部 project）；其中引用的教材练习 19-1、19-5。
- Django 5.2 官方文档：<https://docs.djangoproject.com/en/5.2/>
- 素材：首页代码窗口插画为内联 SVG，页面样式、流程图、标注图均为本人编写/绘制；未使用外部图片、字体文件、CDN 或现成模板。

---

## English Quick Start

A Django personal blog for Project 3. Visitors can read every post; signed-in users can publish; only the post's owner may edit it.

Run these commands from the repository root (the folder containing `manage.py`):

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Open <http://127.0.0.1:8000/>. Demo accounts (all password `BlogDemo2026!`):

- `liuzhongyi` — superuser / blog owner; creates the two initial posts in Django Admin
- `mina` — ordinary author; publishes and edits the third post
- `kai` — ordinary user; gets HTTP 403 when trying to edit Mina's post

The included `db.sqlite3` already contains the demo state (three posts). Run `python manage.py test` to execute the 14 tests. The repository is <https://github.com/YZLCat/python-project3>; the report is at `report/Project3_实验报告.pdf`.
