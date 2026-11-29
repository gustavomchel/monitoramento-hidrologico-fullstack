from datetime import timedelta

# Utilitários do Django (usuário, rotas e fuso horário)
from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone

# Ferramentas de teste e status HTTP do DRF
from rest_framework import status
from rest_framework.test import APITestCase

from api.models import Station, Observation
from api.serializers import ObservationPointSerializer


User = get_user_model()


class StationViewSetTests(APITestCase):

    @classmethod
    def setUpTestData(cls):
        # Usuário para autenticação nos testes.
        cls.user = User.objects.create_user(
            username="test_admin",
            password="test_password",
            is_staff=True,
            is_superuser=True,
        )

        # Estação utilizada nos cenários.
        cls.station = Station.objects.create(
            id="EST-01",
            name="Estação Aurora",
            river="Rio Aurora",
            municipality="Vila Aurora",
        )

    def setUp(self):
        self.client.force_authenticate(user=self.user)

        self.series_url = reverse(
            "station-series",
            kwargs={"pk": self.station.pk},
        )

        self.summary_url = reverse(
            "station-summary",
            kwargs={"pk": self.station.pk},
        )

    # AUXILIAR: CRIAÇÃO DE OBSERVAÇÕES

    def create_observation(
        self,
        metric,
        value,
        unit,
        hours_ago=1,
    ):
        return Observation.objects.create(
            station=self.station,
            metric=metric,
            value=value,
            unit=unit,
            observed_at=(
                timezone.now() - timedelta(hours=hours_ago)
            ),
        )

    # TESTES DO ENDPOINT SUMMARY

    def test_summary_returns_latest_readings(self):
        """Retorna a leitura mais recente de cada métrica."""

        self.create_observation(
            Observation.Metric.LEVEL,
            2.0,
            Observation.Unit.METERS,
            hours_ago=3,
        )

        self.create_observation(
            Observation.Metric.LEVEL,
            3.5,
            Observation.Unit.METERS,
            hours_ago=1,
        )

        self.create_observation(
            Observation.Metric.RAIN,
            5.0,
            Observation.Unit.MM_PER_HOUR,
            hours_ago=2,
        )

        self.create_observation(
            Observation.Metric.RAIN,
            8.5,
            Observation.Unit.MM_PER_HOUR,
            hours_ago=1,
        )

        response = self.client.get(self.summary_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data["is_simulated"])

        readings = response.data["latest_readings"]

        self.assertEqual(readings["level"]["value"], 3.5)
        self.assertEqual(readings["level"]["unit"], "m")

        self.assertEqual(readings["rain"]["value"], 8.5)
        self.assertEqual(readings["rain"]["unit"], "mm/h")

    def test_summary_returns_none_when_no_observations_exist(self):
        """Retorna None quando não existem leituras."""

        response = self.client.get(self.summary_url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        readings = response.data["latest_readings"]

        self.assertIsNone(readings["level"])
        self.assertIsNone(readings["rain"])

    def test_summary_returns_404_for_nonexistent_station(self):
        """Retorna 404 quando a estação não existe."""

        url = reverse(
            "station-summary",
            kwargs={"pk": "EST-99"},
        )

        response = self.client.get(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND,
        )

    # TESTES DO ENDPOINT SERIES

    def test_series_returns_level_history(self):
        """Retorna corretamente o histórico de nível."""

        self.create_observation(
            Observation.Metric.LEVEL,
            2.5,
            Observation.Unit.METERS,
            hours_ago=2,
        )

        self.create_observation(
            Observation.Metric.LEVEL,
            3.0,
            Observation.Unit.METERS,
            hours_ago=1,
        )

        response = self.client.get(
            self.series_url,
            {"metric": "level", "hours": 24},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["station_id"], "EST-01")
        self.assertEqual(response.data["metric"], "level")
        self.assertEqual(response.data["unit"], "m")
        self.assertEqual(response.data["hours"], 24)
        self.assertTrue(response.data["simulated"])
        self.assertEqual(response.data["source"], "synthetic")
        self.assertEqual(len(response.data["points"]), 2)

    def test_series_accepts_rain_metric(self):
        """Aceita a métrica de chuva."""

        self.create_observation(
            Observation.Metric.RAIN,
            12.5,
            Observation.Unit.MM_PER_HOUR,
        )

        response = self.client.get(
            self.series_url,
            {"metric": "rain"},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["metric"], "rain")
        self.assertEqual(response.data["unit"], "mm/h")

    def test_series_returns_observations_in_chronological_order(self):
        """Retorna observações da mais antiga para a mais recente."""

        older = self.create_observation(
            Observation.Metric.LEVEL,
            2.0,
            Observation.Unit.METERS,
            hours_ago=3,
        )

        newer = self.create_observation(
            Observation.Metric.LEVEL,
            3.0,
            Observation.Unit.METERS,
            hours_ago=1,
        )

        response = self.client.get(
            self.series_url,
            {"metric": "level"},
        )

        expected = ObservationPointSerializer(
            [older, newer],
            many=True,
        ).data

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["points"], expected)

    def test_series_uses_default_hours(self):
        """Utiliza 24 horas quando hours não é informado."""

        response = self.client.get(
            self.series_url,
            {"metric": "level"},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["hours"], 24)

    def test_series_rejects_missing_metric(self):
        """Rejeita requisição sem métrica."""

        response = self.client.get(self.series_url)

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_series_rejects_invalid_metric(self):
        """Rejeita métricas não cadastradas."""

        response = self.client.get(
            self.series_url,
            {"metric": "temperature"},
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_series_rejects_non_integer_hours(self):
        """Rejeita valores de horas que não são inteiros."""

        response = self.client.get(
            self.series_url,
            {"metric": "level", "hours": "abc"},
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST,
        )

    def test_series_rejects_hours_outside_limits(self):
        """Rejeita horas inferiores a 1 ou superiores a 72."""

        for hours in ["0", "73", "-1"]:
            with self.subTest(hours=hours):
                response = self.client.get(
                    self.series_url,
                    {"metric": "level", "hours": hours},
                )

                self.assertEqual(
                    response.status_code,
                    status.HTTP_400_BAD_REQUEST,
                )

    def test_series_accepts_hours_at_boundaries(self):
        """Aceita os limites mínimo e máximo de horas."""

        for hours in ["1", "72"]:
            with self.subTest(hours=hours):
                response = self.client.get(
                    self.series_url,
                    {"metric": "level", "hours": hours},
                )

                self.assertEqual(
                    response.status_code,
                    status.HTTP_200_OK,
                )

    def test_series_filters_observations_by_time_window(self):
        """Não retorna observações anteriores à janela solicitada."""

        self.create_observation(
            Observation.Metric.LEVEL,
            2.0,
            Observation.Unit.METERS,
            hours_ago=23,
        )

        self.create_observation(
            Observation.Metric.LEVEL,
            4.0,
            Observation.Unit.METERS,
            hours_ago=25,
        )

        response = self.client.get(
            self.series_url,
            {"metric": "level", "hours": 24},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["points"]), 1)

    def test_series_returns_404_for_nonexistent_station(self):
        """Retorna 404 quando a estação não existe."""

        url = reverse(
            "station-series",
            kwargs={"pk": "EST-99"},
        )

        response = self.client.get(
            url,
            {"metric": "level"},
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND,
        )