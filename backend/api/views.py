from datetime import timedelta

from django.shortcuts import redirect  # Redireciona o navegador para outra rota.
from django.urls import reverse  # Obtém a URL a partir do nome de uma rota.
from django.utils import timezone
from django_filters.rest_framework import DjangoFilterBackend

from rest_framework import viewsets, status # Classes base para criação dos endpoints (CRUD) da api e os códigos de status HTTP do DRF.
from rest_framework.decorators import action
from rest_framework.renderers import BrowsableAPIRenderer, JSONRenderer  # Renderiza a API em HTML e JSON.
from rest_framework.response import Response

from .models import Station, Observation
from .serializers import StationSerializer, ObservationPointSerializer
from .filters import StationFilter
from .renderers import SeriesBrowsableRenderer
from .schemas import (station_series_schema, station_summary_schema,)


# Unidade de cada métrica.
UNIT_BY_METRIC = {
    Observation.Metric.LEVEL: Observation.Unit.METERS,
    Observation.Metric.RAIN: Observation.Unit.MM_PER_HOUR,
}

DEFAULT_HOURS = 24
MIN_HOURS = 1
MAX_HOURS = 72


# Fornece endpoints padrão (list, retrieve, create, update, destroy) pelo ModelViewSet,
class StationViewSet(viewsets.ModelViewSet):
    queryset = Station.objects.all() # Retorna todos os objetos da tabela station
    serializer_class = StationSerializer # Indica a classe responsável para transformar os dados em formato JSON.

    filter_backends = [DjangoFilterBackend]  # Habilita filtragem via django-filter
    filterset_class = StationFilter

    # GET /api/stations/{id}/summary
    @station_summary_schema
    @action(detail=True, methods=["get"], url_path="summary")
    def summary(self, request, pk=None):
        station = self.get_object() # Identifica a estação pelo ID informado na URL e retorna HTTP 404 caso a estação não exista.
        latest_readings = {} # Armazena a última leitura encontrada de cada métrica.

        for metric in (Observation.Metric.LEVEL, Observation.Metric.RAIN):
            observation = (
                Observation.objects.filter(station=station, metric=metric) # Filtra as observações pela estação e pela métrica.
                .order_by("-observed_at", "-id") # Ordena da mais recente para a mais antiga.
                .first() # Recupera somente o primeiro registro.
            )

            # Se existir uma observação, armazena seus dados.Caso contrário, retorna None para indicar ausência de leitura.
            latest_readings[metric] = (
                {
                    "value": observation.value,
                    "unit": observation.unit,
                    "observed_at": observation.observed_at,
                }
                if observation is not None
                else None
            )

        return Response({
            "is_simulated": True,
            "station": self.get_serializer(station).data,
            "latest_readings": latest_readings,
        })

    # Adiciona query params padrão (metric e hours) na action "Series" do DRF para evitar erro 400.
    def get_extra_action_url_map(self):
        urls = super().get_extra_action_url_map()
        for name, url in list(urls.items()):
            if name.lower() == 'series':
                urls[name] = f'{url}?metric=level&hours={DEFAULT_HOURS}'
        return urls


    # GET /api/stations/{id}/series?metric=level&hours=24 
    # GET /api/stations/{id}/series?metric=rain&hours=24
    @station_series_schema
    @action(
        detail=True,
        methods=['get'],
        url_path='series',
        renderer_classes=[JSONRenderer, SeriesBrowsableRenderer],  # JSON normal + tela do DRF com formulário.
    )
    def series(self, request, pk=None):
        """
        Histórico de nível ou chuva de uma estação (dados simulados).

        Parâmetros na URL:
        - metric: 'level' (nível, em m) ou 'rain' (chuva, em mm/h). Obrigatório.
        - hours: janela em horas, de 1 a 72. Padrão: 24.

        Exemplo: /api/stations/EST-01/series?metric=level&hours=24
        Para um formulário interativo, use /api/docs/.
        """
        station = self.get_object() # 404 automático se a estação não existe.

        # Valida a métrica (obrigatória).
        metric = request.query_params.get('metric')
        if metric not in Observation.Metric.values:
            return Response(
                {'error': "Parâmetro 'metric' obrigatório e deve ser 'level' ou 'rain'."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # Valida a janela de horas (opcional, padrão 24, entre 1 e 72).
        try:
            hours = int(request.query_params.get('hours', DEFAULT_HOURS))
        except ValueError:
            hours = None
        if hours is None or not (MIN_HOURS <= hours <= MAX_HOURS):
            return Response(
                {'error': f"Parâmetro 'hours' deve ser um número inteiro entre {MIN_HOURS} e {MAX_HOURS}."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        since = timezone.now() - timedelta(hours=hours) # Define o horário de início da busca.
        observations = (
            station.observations # Acessa apenas as observações vinculadas a esta estação específica.
            .filter(metric=metric, observed_at__gte=since) # Filtra pela métrica desejada e pega apenas registros feitos a partir da data de corte (maior ou igual).
            .order_by('observed_at') # Ordena os resultados do mais antigo para o mais recente (ordem cronológica).
        )

        return Response({
            'station_id': station.id,
            'metric': metric,
            'unit': UNIT_BY_METRIC[metric],
            'hours': hours,
            'simulated': True, # Dados fictícios.
            'source': Observation.Source.SYNTHETIC,
            'points': ObservationPointSerializer(observations, many=True).data, 
        })

    # Personaliza a resposta filtro id.
    def list(self, request, *args, **kwargs):

        station_id = request.query_params.get('id')

        is_browsable = isinstance(
            request.accepted_renderer,
            BrowsableAPIRenderer
        )

        if station_id and is_browsable:

            station = self.get_queryset().filter(
                pk=station_id
            ).first()

            if station:
                url = reverse(
                    'station-detail',
                    kwargs={'pk': station.pk}
                )

                return redirect(url)

        return super().list(request, *args, **kwargs)