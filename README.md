# Shorti.fy

A URL shortener I built with Django while learning backend development.
You sign up, paste a long link, and get a short one like `/s/my-link/` that redirects to the original page.


## What it does

- Sign up, log in, log out, change password, edit profile
- Create a short link with your own code (e.g. `/s/portfolio/`)
- See, edit and delete your links
- Redirect from `/s/<code>/` to the original URL
- Each user sees and edits only their own links

## Stack

Python 3.14, Django 6.1, SQLite, pytest, uv

## How to run

You need Python 3.12+ and [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/eva-maker/link-shortener.git
cd link-shortener
uv sync
cp .env.example .env
```

Open `.env` and set `SECRET_KEY` to any random string. You can generate one with:

```bash
uv run python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Then:

```bash
uv run python manage.py migrate
uv run python manage.py runserver
```

The app runs at http://127.0.0.1:8000/

## Tests

```bash
uv run pytest
```

There are 8 tests right now. They cover access to pages for guests and logged-in users,
creating, editing and deleting links, and redirects.

## What I worked through

- **Other users' links return 404, not 403.** Every query for a link is filtered by
  `user=request.user`, so someone else's link looks the same as a link that doesn't exist.
  A 403 would confirm that the link is there.
- **Logout works only through POST.** With a GET link, any page could log a user out
  just by embedding `/logout/` in an image tag. Now it's a form with a CSRF token.
- **Editing a link without changing its code.** The uniqueness check found the link
  itself in the database and said the code was taken. I fixed it with
  `.exclude(pk=self.instance.pk)`.
- **Deleting needs a confirmation page.** GET shows "Are you sure?", only POST deletes.
- **Secrets are not in the code.** `SECRET_KEY` and `DEBUG` come from `.env`,
  which is not committed.
- **Migrations.** At one point the model and the migrations went out of sync.
  I learned to add a new migration instead of deleting old ones.

## Plans

- Generate a short code automatically when the field is left empty
- Move views to class-based views
- Count clicks and show simple stats per link
- PostgreSQL, Docker and deployment
- REST API

## Author

Yeva Bykova · [GitHub](https://github.com/eva-maker)
