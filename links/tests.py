from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import ShortLink


class LinkViewsTests(TestCase):
    def setUp(self) -> None:
        # Два користувачі: власник і "чужий"
        self.owner = User.objects.create_user(username="owner", password="pass12345!")
        self.other = User.objects.create_user(username="other", password="pass12345!")
        self.link = ShortLink.objects.create(
            user=self.owner,
            original_url="https://www.djangoproject.com/",
            short_code="django",
        )

    def test_guest_is_redirected_to_login(self) -> None:
        response = self.client.get(reverse("links"))
        # Гість має потрапити на сторінку входу
        self.assertRedirects(response, f"{reverse('login')}?next={reverse('links')}")

    def test_owner_sees_own_link(self) -> None:
        self.client.login(username="owner", password="pass12345!")
        response = self.client.get(reverse("links"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "django")

    def test_other_user_cannot_edit_link(self) -> None:
        self.client.login(username="other", password="pass12345!")
        response = self.client.get(reverse("edit_link", args=[self.link.pk]))
        # Чуже посилання → 404, а не форма редагування
        self.assertEqual(response.status_code, 404)

    def test_short_link_redirects_to_original_url(self) -> None:
        response = self.client.get(reverse("redirect_short", args=["django"]))
        self.assertRedirects(
            response, "https://www.djangoproject.com/", fetch_redirect_response=False
        )

    def test_owner_can_create_link(self) -> None:
        self.client.login(username="owner", password="pass12345!")
        response = self.client.post(
            reverse("links"),
            {"original_url": "https://www.python.org/", "short_code": "py"},
        )
        # Після створення — редірект на список
        self.assertRedirects(response, reverse("links"))
        # Посилання є в базі і належить саме owner
        self.assertTrue(
            ShortLink.objects.filter(short_code="py", user=self.owner).exists()
        )

    def test_cannot_create_link_with_taken_code(self) -> None:
        self.client.login(username="other", password="pass12345!")
        response = self.client.post(
            reverse("links"),
            {"original_url": "https://www.python.org/", "short_code": "django"},
        )
        # Форма з помилкою показується знову (200), а не редірект
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "This short code is already taken!")
        # Нове посилання не створилося, у базі лише те, що з setUp
        self.assertEqual(ShortLink.objects.count(), 1)

    def test_delete_requires_post(self) -> None:
        self.client.login(username="owner", password="pass12345!")
        url = reverse("delete_link", args=[self.link.pk])

        # GET лише показує сторінку підтвердження
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(ShortLink.objects.filter(pk=self.link.pk).exists())

        # POST справді видаляє
        response = self.client.post(url)
        self.assertRedirects(response, reverse("links"))
        self.assertFalse(ShortLink.objects.filter(pk=self.link.pk).exists())

    def test_unknown_short_code_returns_404(self) -> None:
        response = self.client.get(reverse("redirect_short", args=["nope"]))
        self.assertEqual(response.status_code, 404)
