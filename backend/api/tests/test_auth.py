from django.contrib.auth import get_user_model
from django.urls import reverse

from rest_framework import status
from rest_framework.test import APITestCase


User = get_user_model()


class BrowsableApiAuthTests(APITestCase):
    """Login e logout (por sessão) no menu "Account" da Browsable API."""

    @classmethod
    def setUpTestData(cls):
        cls.password = "senha-de-teste-123"
        cls.user = User.objects.create_user(
            username="usuario_teste",
            password=cls.password,
            is_staff=True,
        )
        cls.list_url = "/api/stations"

    def get_html(self):
        """Pede a página HTML (Browsable API), como o navegador faz."""
        return self.client.get(self.list_url, HTTP_ACCEPT="text/html")

    # LOGIN E LOGOUT APARECEM NO MENU

    def test_anonymous_user_sees_login_link(self):
        """Sem autenticação, o menu oferece o link de login."""
        login_url = reverse("rest_framework:login")

        response = self.get_html()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertContains(response, f'href="{login_url}?next=')
        self.assertNotContains(response, reverse("rest_framework:logout"))

    def test_authenticated_user_sees_logout_form(self):
        """Autenticado, o menu mostra o usuário e o botão de logout."""
        self.client.login(username=self.user.username, password=self.password)

        response = self.get_html()

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertContains(response, self.user.username)
        self.assertContains(response, reverse("rest_framework:logout"))

    # FLUXO COMPLETO

    def test_login_view_authenticates_and_redirects_back(self):
        """O login pela tela do DRF cria a sessão e volta para a página de origem."""
        response = self.client.post(
            reverse("rest_framework:login"),
            {
                "username": self.user.username,
                "password": self.password,
                "next": self.list_url,
            },
        )

        self.assertRedirects(
            response, self.list_url, fetch_redirect_response=False
        )
        self.assertIn("_auth_user_id", self.client.session)

    def test_logout_ends_session_and_menu_shows_login_again(self):
        """O logout encerra a sessão e o menu volta a oferecer o login."""
        self.client.login(username=self.user.username, password=self.password)

        response = self.client.post(
            reverse("rest_framework:logout"),
            {"next": self.list_url},
        )

        self.assertRedirects(
            response, self.list_url, fetch_redirect_response=False
        )
        self.assertNotIn("_auth_user_id", self.client.session)
        self.assertContains(
            self.get_html(), reverse("rest_framework:login")
        )

    # COMPORTAMENTO SEM AUTENTICAÇÃO (não deve ter mudado)

    def test_anonymous_user_can_still_read_but_not_write(self):
        """GET continua público; escrita sem credenciais continua negada."""
        self.assertEqual(
            self.client.get(self.list_url).status_code, status.HTTP_200_OK
        )

        response = self.client.post(
            self.list_url,
            {"id": "EST-X", "name": "X", "river": "Rio X", "municipality": "Y"},
        )

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)