"""
Container de inyección de dependencias.

Implementa Dependency Injection pattern usando dependency-injector
siguiendo principios SOLID y el Zen de Python.

"Complex is better than complicated" - el DI container parece complejo
pero simplifica enormemente el testing y la modularidad del código.
"""
from typing import Protocol
from dependency_injector import containers, providers
from dependency_injector.wiring import Provide, inject

from src.config import SystemConfig, get_config, get_runtime_metrics
from src.protocols.parallel_protocol import ParallelStrategy
from src.protocols.display_protocol import DisplayRenderer
from src.protocols.metrics_protocol import MetricsCollector
from src.protocols.export_protocol import ExportHandler


class ApplicationContainer(containers.DeclarativeContainer):
    """
    Container principal de la aplicación.
    
    Centraliza la creación y configuración de todas las dependencias.
    Siguiendo "Explicit is better than implicit" - todas las dependencias
    están declaradas explícitamente aquí.
    """
    
    # Configuración como singleton
    config = providers.Singleton(get_config)
    runtime_metrics = providers.Singleton(get_runtime_metrics)
    
    # Estrategias de paralelismo (Strategy Pattern)
    process_strategy = providers.Factory(
        "src.algorithms.parallel_strategies.ProcessPoolStrategy",
        config=config,
        runtime_metrics=runtime_metrics
    )
    
    thread_strategy = providers.Factory(
        "src.algorithms.parallel_strategies.ThreadPoolStrategy", 
        config=config,
        runtime_metrics=runtime_metrics
    )
    
    # Factory para crear la estrategia apropiada
    parallel_strategy_factory = providers.Factory(
        "src.factories.component_factory.ParallelStrategyFactory",
        process_strategy=process_strategy,
        thread_strategy=thread_strategy,
        config=config
    )
    
    # Componentes de visualización (Abstract Factory)
    rich_display_factory = providers.Factory(
        "src.factories.component_factory.RichDisplayFactory",
        config=config,
        runtime_metrics=runtime_metrics
    )
    
    # Métricas y monitoreo
    metrics_collector = providers.Factory(
        "src.monitoring.metrics_collector.StructuredMetricsCollector",
        config=config,
        runtime_metrics=runtime_metrics
    )
    
    # Sistema de exportación
    json_exporter = providers.Factory(
        "src.export.json_exporter.JsonMetricsExporter",
        config=config
    )
    
    csv_exporter = providers.Factory(
        "src.export.csv_exporter.CsvMetricsExporter", 
        config=config
    )
    
    export_handler = providers.Factory(
        "src.export.export_handler.MultiFormatExportHandler",
        json_exporter=json_exporter,
        csv_exporter=csv_exporter,
        config=config
    )
    
    # Pipeline principal de ejecución
    execution_pipeline = providers.Factory(
        "src.execution.functional_pipeline.FunctionalExecutionPipeline",
        strategy_factory=parallel_strategy_factory,
        display_factory=rich_display_factory,
        metrics_collector=metrics_collector,
        export_handler=export_handler,
        config=config,
        runtime_metrics=runtime_metrics
    )


# Container global para la aplicación
# "There should be one-- and preferably only one --obvious way to do it."
container = ApplicationContainer()


def configure_container() -> None:
    """
    Configura el container de dependencias.
    
    Esta función debe ser llamada una sola vez al inicio de la aplicación.
    "Explicit is better than implicit" - configuración explícita.
    """
    container.wire(modules=[
        "main",
        "src.execution.functional_pipeline",
        "src.algorithms.parallel_strategies",
        "src.display.rich_renderer",
        "src.monitoring.metrics_collector",
        "src.export.export_handler"
    ])


# Decoradores utilitarios para inyección de dependencias
# Siguiendo "Don't repeat yourself" principle

def inject_config(func):
    """Decorador para inyectar configuración."""
    return inject(func)


def inject_strategy_factory(func):
    """Decorador para inyectar factory de estrategias.""" 
    return inject(func)


def inject_display_factory(func):
    """Decorador para inyectar factory de display."""
    return inject(func)


# Funciones utilitarias para obtener dependencias específicas
# "Simple is better than complex"

@inject
def get_execution_pipeline(
    pipeline: "FunctionalExecutionPipeline" = Provide[ApplicationContainer.execution_pipeline]
) -> "FunctionalExecutionPipeline":
    """Obtiene el pipeline de ejecución configurado."""
    return pipeline


@inject  
def get_metrics_collector(
    collector: MetricsCollector = Provide[ApplicationContainer.metrics_collector]
) -> MetricsCollector:
    """Obtiene el collector de métricas configurado."""
    return collector


@inject
def get_export_handler(
    handler: ExportHandler = Provide[ApplicationContainer.export_handler]  
) -> ExportHandler:
    """Obtiene el handler de exportación configurado."""
    return handler


class DIException(Exception):
    """
    Excepción específica para errores de inyección de dependencias.
    
    "Errors should never pass silently" - excepciones específicas
    ayudan a identificar problemas de configuración DI.
    """
    pass


def validate_container_configuration() -> bool:
    """
    Valida que el container esté correctamente configurado.
    
    Verifica que todas las dependencias críticas estén disponibles.
    "In the face of ambiguity, refuse the temptation to guess."
    """
    try:
        # Intentar obtener dependencias críticas
        config = container.config()
        metrics = container.runtime_metrics()
        pipeline = container.execution_pipeline()
        
        # Verificar que no sean None
        if any(dep is None for dep in [config, metrics, pipeline]):
            raise DIException("Una o más dependencias críticas son None")
            
        return True
        
    except Exception as e:
        raise DIException(f"Error validando configuración del container: {e}") from e