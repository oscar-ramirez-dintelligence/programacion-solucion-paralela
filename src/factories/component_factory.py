"""
Factories para componentes del sistema usando Abstract Factory Pattern.

Implementa familias cohesivas de objetos relacionados siguiendo principios SOLID.
"Namespaces are one honking great idea -- let's do more of those!"
"""
from abc import ABC, abstractmethod
from typing import Protocol, Dict, Any, Optional
import os

from src.config import SystemConfig, RuntimeMetrics
from src.protocols.display_protocol import (
    DisplayRenderer, 
    LayoutManager, 
    AnimationController,
    ConsoleManager
)
from src.protocols.metrics_protocol import (
    MetricsCollector,
    PerformanceAnalyzer, 
    SystemMonitor,
    MetricsValidator
)
from src.protocols.export_protocol import (
    ExportFormatter,
    FileExporter, 
    ExportHandler,
    ReportGenerator
)


class ComponentFactoryProtocol(Protocol):
    """
    Protocolo base para todas las factories de componentes.
    
    "Interface Segregation Principle" - protocolo específico para factories.
    Define el contrato que deben cumplir todas las factories del sistema.
    """
    
    @abstractmethod
    def create_components(self) -> Dict[str, Any]:
        """
        Crea familia completa de componentes relacionados.
        
        Returns:
            Diccionario con componentes creados
        """
        pass
    
    @abstractmethod
    def get_component_names(self) -> list[str]:
        """
        Obtiene nombres de componentes que puede crear esta factory.
        
        Returns:
            Lista de nombres de componentes
        """
        pass


class ParallelStrategyFactory:
    """
    🏭 Factory para crear estrategias de paralelización.
    
    Implementa el patrón Factory Method para crear instancias de estrategias
    de paralelización basándose en el tipo solicitado y la configuración.
    
    Attributes:
        process_strategy: Estrategia de paralelización con procesos
        thread_strategy: Estrategia de paralelización con threads  
        config: Configuración del sistema
    """
    
    def __init__(
        self,
        process_strategy,
        thread_strategy,
        config
    ):
        """
        Inicializa factory con estrategias preconfiguradas.
        
        Args:
            process_strategy: Instancia de ProcessPoolStrategy
            thread_strategy: Instancia de ThreadPoolStrategy
            config: Configuración del sistema
        """
        self.process_strategy = process_strategy
        self.thread_strategy = thread_strategy
        self.config = config
        
    def create_strategy(self, strategy_type: str = "process"):
        """
        Crea estrategia de paralelización del tipo especificado.
        
        Args:
            strategy_type: Tipo de estrategia ("process", "thread", "serial")
            
        Returns:
            Instancia de estrategia configurada
            
        Raises:
            ValueError: Si el tipo de estrategia no es válido
        """
        if strategy_type == "process":
            return self.process_strategy
        elif strategy_type == "thread":
            return self.thread_strategy
        elif strategy_type == "serial":
            from src.algorithms.parallel_strategies import SerialStrategy
            # Crear runtime_metrics temporal para serial
            from src.config import get_runtime_metrics
            runtime_metrics = get_runtime_metrics()
            return SerialStrategy(self.config, runtime_metrics)
        else:
            raise ValueError(f"Tipo de estrategia no válido: {strategy_type}")
    
    def get_available_strategies(self) -> list[str]:
        """
        Obtiene lista de estrategias disponibles.
        
        Returns:
            Lista con nombres de estrategias disponibles
        """
        return ["process", "thread", "serial"]
    
    def get_recommended_strategy(self, array_size: int = None) -> str:
        """
        Obtiene estrategia recomendada basándose en la configuración.
        
        Args:
            array_size: Tamaño del array (opcional, usa config.array_size si no se proporciona)
        
        Returns:
            Nombre de la estrategia recomendada
        """
        # Usar array_size del parámetro o de configuración
        size = array_size if array_size is not None else self.config.array_size
        
        # Para arrays grandes, procesos son más eficientes
        if size > 5000:
            return "process"
        # Para arrays pequeños, threads o serial pueden ser mejores
        elif size > 1000:
            return "thread" 
        else:
            return "serial"


class RichDisplayFactory:
    """
    Factory para componentes de visualización Rich.
    
    Crea familia cohesiva de componentes para display usando Rich.
    "Single Responsibility Principle" - se enfoca solo en componentes Rich.
    """
    
    def __init__(self, config: SystemConfig, runtime_metrics: RuntimeMetrics):
        """
        Inicializa factory con configuración inmutable.
        
        Args:
            config: Configuración del sistema
            runtime_metrics: Métricas de runtime
        """
        self._config = config
        self._runtime_metrics = runtime_metrics
    
    def create_components(self) -> Dict[str, Any]:
        """
        Crea familia completa de componentes Rich.
        
        Returns:
            Diccionario con todos los componentes Rich configurados
        """
        return {
            'display': {
                'renderer': self.create_display_renderer(),
                'animation_controller': self.create_animation_controller()
            }
        }
    
    def create_display_renderer(self) -> DisplayRenderer:
        """
        Crea renderer principal para visualización.
        
        "Explicit is better than implicit" - import lazy para evitar dependencias circulares.
        """
        from src.display.rich_renderer import RichDisplayRenderer
        return RichDisplayRenderer(self._config, self._runtime_metrics)
    
    def create_animation_controller(self) -> AnimationController:
        """Crea controlador de animaciones."""
        from src.display.animation_controller import RichAnimationController  
        return RichAnimationController(self._config, self._runtime_metrics)
    
    def get_component_names(self) -> list[str]:
        """Retorna nombres de componentes Rich."""
        return ['renderer', 'animation_controller']


class MetricsFactory:
    """
    Factory para componentes de métricas y monitoreo.
    
    Crea familia cohesiva de componentes para recolección y análisis de métricas.
    """
    
    def __init__(self, config: SystemConfig, runtime_metrics: RuntimeMetrics):
        """
        Inicializa factory de métricas.
        
        Args:
            config: Configuración del sistema
            runtime_metrics: Métricas de runtime
        """
        self._config = config
        self._runtime_metrics = runtime_metrics
    
    def create_components(self) -> Dict[str, Any]:
        """Crea familia completa de componentes de métricas."""
        return {
            'collector': self.create_metrics_collector(),
            'analyzer': self.create_performance_analyzer(),
            'monitor': self.create_system_monitor(),
            'validator': self.create_metrics_validator()
        }
    
    def create_metrics_collector(self) -> MetricsCollector:
        """Crea collector de métricas."""
        from src.monitoring.metrics_collector import StructuredMetricsCollector
        return StructuredMetricsCollector(self._config, self._runtime_metrics)
    
    def create_performance_analyzer(self) -> PerformanceAnalyzer:
        """Crea analizador de rendimiento."""
        from src.monitoring.performance_analyzer import AmdahlPerformanceAnalyzer
        return AmdahlPerformanceAnalyzer()
    
    def create_system_monitor(self) -> SystemMonitor:
        """Crea monitor del sistema."""
        from src.monitoring.system_monitor import PsutilSystemMonitor
        return PsutilSystemMonitor()
    
    def create_metrics_validator(self) -> MetricsValidator:
        """Crea validador de métricas."""
        from src.monitoring.metrics_validator import ComprehensiveMetricsValidator
        return ComprehensiveMetricsValidator()
    
    def get_component_names(self) -> list[str]:
        """Retorna nombres de componentes de métricas.""" 
        return ['collector', 'analyzer', 'monitor', 'validator']


class ExportFactory:
    """
    Factory para componentes de exportación.
    
    Crea familia cohesiva de componentes para exportación en múltiples formatos.
    """
    
    def __init__(self, config: SystemConfig):
        """
        Inicializa factory de exportación.
        
        Args:
            config: Configuración del sistema
        """
        self._config = config
    
    def create_components(self) -> Dict[str, Any]:
        """Crea familia completa de componentes de exportación."""
        return {
            'json_formatter': self.create_json_formatter(),
            'csv_formatter': self.create_csv_formatter(),
            'json_exporter': self.create_json_exporter(),
            'csv_exporter': self.create_csv_exporter(),
            'handler': self.create_export_handler(),
            'report_generator': self.create_report_generator()
        }
    
    def create_json_formatter(self) -> ExportFormatter:
        """Crea formateador JSON."""
        from src.export.formatters import JsonExportFormatter
        return JsonExportFormatter()
    
    def create_csv_formatter(self) -> ExportFormatter:
        """Crea formateador CSV."""
        from src.export.formatters import CsvExportFormatter
        return CsvExportFormatter()
    
    def create_json_exporter(self) -> FileExporter:
        """Crea exportador de archivos JSON."""
        from src.export.json_exporter import JsonMetricsExporter
        return JsonMetricsExporter(self._config)
    
    def create_csv_exporter(self) -> FileExporter:
        """Crea exportador de archivos CSV."""
        from src.export.csv_exporter import CsvMetricsExporter
        return CsvMetricsExporter(self._config)
    
    def create_export_handler(self) -> ExportHandler:
        """Crea handler coordinador de exportaciones."""
        from src.export.export_handler import MultiFormatExportHandler
        return MultiFormatExportHandler(
            json_exporter=self.create_json_exporter(),
            csv_exporter=self.create_csv_exporter(),
            config=self._config
        )
    
    def create_report_generator(self) -> ReportGenerator:
        """Crea generador de reportes."""
        from src.export.report_generator import ComprehensiveReportGenerator
        return ComprehensiveReportGenerator()
    
    def get_component_names(self) -> list[str]:
        """Retorna nombres de componentes de exportación."""
        return [
            'json_formatter', 'csv_formatter', 'json_exporter', 
            'csv_exporter', 'handler', 'report_generator'
        ]


class EnvironmentAwareFactory:
    """
    Abstract Factory que adapta creación según el entorno.
    
    "Adaptive Design" - crea componentes apropiados para el entorno de ejecución.
    """
    
    def __init__(self, config: SystemConfig, runtime_metrics: RuntimeMetrics):
        """
        Inicializa factory con detección automática de entorno.
        
        Args:
            config: Configuración del sistema
            runtime_metrics: Métricas de runtime
        """
        self._config = config
        self._runtime_metrics = runtime_metrics
        self._environment = self._detect_environment()
    
    def create_display_factory(self) -> RichDisplayFactory:
        """
        Crea factory de display apropiada para el entorno.
        
        En futuras versiones podría retornar diferentes factories
        según el entorno (terminal, web, etc.).
        """
        if self._environment['has_rich_support']:
            return RichDisplayFactory(self._config, self._runtime_metrics)
        else:
            # En implementación completa, retornaría factory alternativa
            # para entornos sin soporte Rich
            return RichDisplayFactory(self._config, self._runtime_metrics)
    
    def create_metrics_factory(self) -> MetricsFactory:
        """Crea factory de métricas apropiada para el entorno."""
        return MetricsFactory(self._config, self._runtime_metrics)
    
    def create_export_factory(self) -> ExportFactory:
        """Crea factory de exportación apropiada para el entorno."""
        return ExportFactory(self._config)
    
    def _detect_environment(self) -> Dict[str, bool]:
        """
        Detecta características del entorno de ejecución.
        
        "In the face of ambiguity, refuse the temptation to guess."
        Detecta explícitamente las capacidades disponibles.
        
        Returns:
            Diccionario con características del entorno detectadas
        """
        environment = {
            'has_rich_support': True,  # Asumimos soporte Rich por defecto
            'is_interactive': hasattr(__import__('sys'), 'ps1'),
            'has_color_support': os.getenv('TERM', '') != 'dumb',
            'is_jupyter': 'ipykernel' in globals(),
            'supports_unicode': True,
            'terminal_width': os.get_terminal_size().columns if hasattr(os, 'get_terminal_size') else 80
        }
        
        try:
            import rich
            environment['rich_version'] = rich.__version__
        except ImportError:
            environment['has_rich_support'] = False
            environment['rich_version'] = None
        
        return environment
    
    def get_environment_info(self) -> Dict[str, Any]:
        """
        Obtiene información completa del entorno detectado.
        
        Returns:
            Información detallada del entorno
        """
        return self._environment.copy()


class ApplicationFactory:
    """
    Meta-factory que coordina todas las factories del sistema.
    
    "Facade Pattern" - simplifica la creación de toda la aplicación
    proporcionando una interfaz unificada.
    """
    
    def __init__(self, config: SystemConfig, runtime_metrics: RuntimeMetrics):
        """
        Inicializa meta-factory principal.
        
        Args:
            config: Configuración del sistema
            runtime_metrics: Métricas de runtime
        """
        self._config = config
        self._runtime_metrics = runtime_metrics
        self._environment_factory = EnvironmentAwareFactory(config, runtime_metrics)
    
    def create_complete_application(self) -> Dict[str, Dict[str, Any]]:
        """
        Crea aplicación completa con todos los componentes.
        
        "Don't repeat yourself" - un solo punto para crear toda la aplicación.
        
        Returns:
            Diccionario anidado con todos los componentes organizados por categoría
        """
        display_factory = self._environment_factory.create_display_factory()
        metrics_factory = self._environment_factory.create_metrics_factory()
        export_factory = self._environment_factory.create_export_factory()
        
        return {
            'display': display_factory.create_components(),
            'metrics': metrics_factory.create_components(), 
            'export': export_factory.create_components(),
            'environment': self._environment_factory.get_environment_info()
        }
    
    def get_application_manifest(self) -> Dict[str, Any]:
        """
        Obtiene manifiesto completo de la aplicación.
        
        "Explicit is better than implicit" - documentación clara
        de todos los componentes disponibles.
        
        Returns:
            Manifiesto con información de todos los componentes
        """
        display_factory = self._environment_factory.create_display_factory()
        metrics_factory = self._environment_factory.create_metrics_factory()
        export_factory = self._environment_factory.create_export_factory()
        
        return {
            'display_components': display_factory.get_component_names(),
            'metrics_components': metrics_factory.get_component_names(),
            'export_components': export_factory.get_component_names(),
            'environment_info': self._environment_factory.get_environment_info(),
            'configuration': {
                'array_size': self._config.array_size,
                'max_workers': self._config.max_workers,
                'chunk_size': self._config.chunk_size
            }
        }