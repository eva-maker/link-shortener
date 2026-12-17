from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404

from django.http import HttpRequest, HttpResponse

from .forms import RegisterForm, UpdateUserForm, ShortLinkForm
from .models import ShortLink


# 1) Головна
def home(request: HttpRequest) -> HttpResponse:
    return render(request, "home.html")


# 1) Сторінка "Про нас"
def about(request: HttpRequest) -> HttpResponse:
    return render(request, "about.html")


# 2) Реєстрація
def register(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("profile")
    else:
        form = RegisterForm()
    return render(request, "register.html", {"form": form})


def user_login(request: HttpRequest) -> HttpResponse:
    error = None

    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)
            return redirect("profile")
        else:
            error = "Неверное имя пользователя или пароль"

    return render(request, "login.html", {"error": error})


def user_logout(request: HttpRequest) -> HttpResponse:
    logout(request)
    return render(request, "logout.html")


# 4) Особистий кабінет + оновлення даних
@login_required
def profile(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        form = UpdateUserForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            return redirect("profile")
    else:
        form = UpdateUserForm(instance=request.user)

    return render(request, "profile.html", {
        "form": form,
    })


# 5–6) Сторінка з посиланнями
@login_required
def links_page(request: HttpRequest) -> HttpResponse:
    user_links = ShortLink.objects.filter(user=request.user).order_by("-created_at")

    if request.method == "POST":
        form = ShortLinkForm(request.POST)
        if form.is_valid():
            short_link = form.save(commit=False)
            short_link.user = request.user
            short_link.save()
            return redirect("links")
    else:
        form = ShortLinkForm()

    return render(request, "links.html", {
        "form": form,
        "links": user_links,
    })


@login_required
def redirect_short(request: HttpRequest, code: str) -> HttpResponse:
    link = get_object_or_404(ShortLink, short_code=code)
    return redirect(link.original_url)


@login_required
def edit_link(request: HttpRequest, pk: int) -> HttpResponse:
    # Шукаємо посилання з таким pk, яке належить саме цьому користувачу.
    # Якщо його немає або воно чуже, Django поверне сторінку 404.
    link = get_object_or_404(
        ShortLink, 
        pk=pk,
        user=request.user
    )

    if request.method == "POST":
        # Людина натиснула "Save": беремо введені дані (request.POST)
        # і кажемо формі, ЯКЕ посилання оновлювати (instance=link).
        form = ShortLinkForm(
            request.POST, 
            instance=link
        )
        if form.is_valid():
            form.save() # UPDATE 
            return redirect("links")
        # Якщо форма невалідна, йдемо далі вниз і показуємо її з помилками.
    else:
        # Людина просто відкрила сторінку: форма заповнена даними з бази.
        form = ShortLinkForm(instance=link)

    return render(request, "edit_link.html", {"form": form})

