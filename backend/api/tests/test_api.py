# Utilitários de data/hora e precisão numérica.
from datetime import datetime, timedelta, timezone as datetime_timezone
from decimal import Decimal

from django.utils import timezone # Utilitário de fuso horário do Django.

# Ferramentas de teste e status HTTP do DRF.
from rest_framework import status
from rest_framework.test import APITestCase

from api.models import Observation, Station


class StationSummaryTests(APITestCase):

    # MÉTODOS AUXILIARES

    def setUp(self):
        """Cria a estação e define a URL do endpoint."""
        self.station = Station.objects.create(
            id="EST-T1",
            name="Estação Teste",
            river="Rio Teste",
            municipality="Município Teste",
        )
        self.url = f"/api/stations/{self.station.pk}/summary"

    def create_observation(self, metric, value, unit, observed_at):
        """Cria uma observação com data e fuso UTC."""
        return Observation.objects.create(
            station=self.station,
            metric=metric,
            value=value,
            unit=unit,
            observed_at=datetime.fromisoformat(observed_at).replace(
                tzinfo=datetime_timezone.utc
            ),
        )

    # TESTES DO ENDPOINT SUMMARY

    def test_summary_returns_station_and_latest_reading_of_each_metric(self):
        """Valida os dados da estação e as últimas leituras."""
        self.create_observation(
            Observation.Metric.LEVEL, 1.2, Observation.Unit.METERS,
            "2026-11-08T10:00:00",
        )
        self.create_observation(
            Observation.Metric.LEVEL, 1.7, Observation.Unit.METERS,
            "2026-11-09T10:00:00",
        )
        self.create_observation(
            Observation.Metric.RAIN, 3.5, Observation.Unit.MM_PER_HOUR,
            "2026-11-09T09:00:00",
        )

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data["is_simulated"])
        self.assertEqual(response.data["station"]["river"], "Rio Teste")
        self.assertEqual(response.data["station"]["municipality"], "Município Teste")
        self.assertEqual(response.data["latest_readings"]["level"]["value"], 1.7)
        self.assertEqual(response.data["latest_readings"]["level"]["unit"], "m")
        self.assertEqual(response.data["latest_readings"]["rain"]["value"], 3.5)
        self.assertEqual(response.data["latest_readings"]["rain"]["unit"], "mm/h")

    def test_summary_returns_null_when_a_metric_has_no_observations(self):
        """Valida o retorno None quando uma métrica não possui registros."""
        self.create_observation(
            Observation.Metric.LEVEL, 1.2, Observation.Unit.METERS,
            "2026-11-09T10:00:00",
        )

        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIsNone(response.data["latest_readings"]["rain"])

    def test_summary_returns_null_when_station_has_no_observations(self):
        """Valida o retorno None quando não existem observações."""
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIsNone(response.data["latest_readings"]["level"])
        self.assertIsNone(response.data["latest_readings"]["rain"])

    def test_summary_returns_404_for_unknown_station(self):
        """Valida o HTTP 404 para uma estação inexistente."""
        response = self.client.get("/api/stations/999999/summary")

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)


class StationSeriesTests(APITestCase):

    # MÉTODOS AUXILIARES

    def setUp(self):
        """Cria a estação e define a URL do endpoint."""
        self.station = Station.objects.create(
            id="EST-T2",
            name="Estação Série",
            river="Rio Série",
            municipality="Município Teste",
        )
        self.url = f"/api/stations/{self.station.pk}/series"

    def create_observation(self, metric, value, unit, hours_ago):
        """Cria uma observação com horário relativo ao momento atual."""
        return Observation.objects.create(
            station=self.station,
            metric=metric,
            value=value,
            unit=unit,
            observed_at=timezone.now() - timedelta(hours=hours_ago),
        )

    # TESTES DO ENDPOINT SERIES

    def test_series_returns_level_observations(self):
        """Valida o retorno das observações de nível."""
        self.create_observation(
            Observation.Metric.LEVEL, 1.2,
            Observation.Unit.METERS, 5,
        )
        self.create_observation(
            Observation.Metric.LEVEL, 1.7,
            Observation.Unit.METERS, 2,
        )

        response = self.client.get(
            self.url,
            {"metric": "level", "hours": 24},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["station_id"], self.station.id)
        self.assertEqual(response.data["metric"], "level")
        self.assertEqual(response.data["unit"], "m")
        self.assertEqual(response.data["hours"], 24)
        self.assertTrue(response.data["simulated"])

        self.assertEqual(len(response.data["points"]), 2)

        values = [
            Decimal(str(point["value"]))
            for point in response.data["points"]
        ]

        self.assertEqual(values, [Decimal("1.2"), Decimal("1.7")])

    def test_series_returns_rain_observations(self):
        """Valida o retorno das observações de chuva."""
        self.create_observation(
            Observation.Metric.RAIN, 3.5,
            Observation.Unit.MM_PER_HOUR, 4,
        )
        self.create_observation(
            Observation.Metric.RAIN, 5.2,
            Observation.Unit.MM_PER_HOUR, 1,
        )

        response = self.client.get(
            self.url,
            {"metric": "rain", "hours": 24},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["metric"], "rain")
        self.assertEqual(response.data["unit"], "mm/h")
        self.assertEqual(len(response.data["points"]), 2)

        values = [
            Decimal(str(point["value"]))
            for point in response.data["points"]
        ]

        self.assertEqual(values, [Decimal("3.5"), Decimal("5.2")])

    def test_series_filters_observations_by_hours(self):
        """Valida o filtro de observações pelo período solicitado."""
        self.create_observation(
            Observation.Metric.LEVEL, 1.0,
            Observation.Unit.METERS, 30,
        )
        self.create_observation(
            Observation.Metric.LEVEL, 1.5,
            Observation.Unit.METERS, 10,
        )
        self.create_observation(
            Observation.Metric.LEVEL, 2.0,
            Observation.Unit.METERS, 2,
        )

        response = self.client.get(
            self.url,
            {"metric": "level", "hours": 24},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["points"]), 2)

        values = [
            Decimal(str(point["value"]))
            for point in response.data["points"]
        ]

        self.assertEqual(values, [Decimal("1.5"), Decimal("2.0")])

    def test_series_returns_observations_in_chronological_order(self):
        """Valida a ordenação cronológica dos pontos."""
        self.create_observation(
            Observation.Metric.LEVEL, 3.0,
            Observation.Unit.METERS, 2,
        )
        self.create_observation(
            Observation.Metric.LEVEL, 1.0,
            Observation.Unit.METERS, 10,
        )
        self.create_observation(
            Observation.Metric.LEVEL, 2.0,
            Observation.Unit.METERS, 5,
        )

        response = self.client.get(
            self.url,
            {"metric": "level", "hours": 24},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)

        values = [
            Decimal(str(point["value"]))
            for point in response.data["points"]
        ]

        self.assertEqual(
            values,
            [Decimal("1.0"), Decimal("2.0"), Decimal("3.0")],
        )

    def test_series_uses_default_hours_when_parameter_is_omitted(self):
        """Valida a utilização do período padrão de 24 horas."""
        self.create_observation(
            Observation.Metric.LEVEL, 1.0,
            Observation.Unit.METERS, 30,
        )
        self.create_observation(
            Observation.Metric.LEVEL, 2.0,
            Observation.Unit.METERS, 2,
        )

        response = self.client.get(
            self.url,
            {"metric": "level"},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["hours"], 24)
        self.assertEqual(len(response.data["points"]), 1)

    def test_series_returns_empty_points_when_no_observations_exist(self):
        """Valida o retorno de uma lista vazia sem observações."""
        response = self.client.get(
            self.url,
            {"metric": "level", "hours": 24},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["points"], [])

    def test_series_returns_400_when_metric_is_missing(self):
        """Valida o HTTP 400 quando a métrica não é informada."""
        response = self.client.get(
            self.url,
            {"hours": 24},
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_series_returns_400_when_metric_is_invalid(self):
        """Valida o HTTP 400 para uma métrica inválida."""
        response = self.client.get(
            self.url,
            {"metric": "temperature", "hours": 24},
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_series_returns_400_when_hours_is_not_an_integer(self):
        """Valida o HTTP 400 quando hours não é um número inteiro."""
        response = self.client.get(
            self.url,
            {"metric": "level", "hours": "abc"},
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_series_returns_400_when_hours_is_below_minimum(self):
        """Valida o HTTP 400 para períodos inferiores a uma hora."""
        response = self.client.get(
            self.url,
            {"metric": "level", "hours": 0},
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_series_returns_400_when_hours_exceeds_maximum(self):
        """Valida o HTTP 400 para períodos superiores a 72 horas."""
        response = self.client.get(
            self.url,
            {"metric": "level", "hours": 73},
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_series_returns_404_for_unknown_station(self):
        """Valida o HTTP 404 para uma estação inexistente."""
        response = self.client.get(
            "/api/stations/EST-999/series",
            {"metric": "level", "hours": 24},
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
