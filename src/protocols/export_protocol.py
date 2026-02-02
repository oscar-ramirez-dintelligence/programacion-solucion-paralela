"""
Protocolos para sistema de exportación.

Define interfaces para exportación de datos en diferentes formatos.
"Open/Closed Principle" - fácil extensión para nuevos formatos de exportación.
"""
from typing import Protocol, Dict, Any, Optional, List
from abc import abstractmethod
from pathlib import Path

from src.protocols.parallel_protocol import ExecutionMetrics
from src.protocols.metrics_protocol import PerformanceAnalyzer


class ExportFormatter(Protocol):
    """
    Protocolo para formateo de datos de exportación.
    
    Abstrae el formateo de datos para diferentes tipos de salida.
    "Single Responsibility Principle" - se enfoca solo en formateo.
    """
    
    @abstractmethod
    def format_metrics(self, metrics: ExecutionMetrics) -> Dict[str, Any]:
        """
        Formatea métricas para exportación.
        
        Args:
            metrics: Métricas de ejecución
            
        Returns:
            Datos formateados para exportación
        """
        pass
    
    @abstractmethod
    def format_comparison_data(
        self, 
        serial_metrics: ExecutionMetrics,
        parallel_metrics: ExecutionMetrics
    ) -> Dict[str, Any]:
        """
        Formatea datos de comparación serial vs paralelo.
        
        Args:
            serial_metrics: Métricas de ejecución serial
            parallel_metrics: Métricas de ejecución paralela
            
        Returns:
            Datos de comparación formateados
        """
        pass
    
    @abstractmethod
    def format_worker_details(
        self, 
        workers_data: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Formatea detalles de workers.
        
        Args:
            workers_data: Datos de workers
            
        Returns:
            Detalles formateados
        """
        pass


class FileExporter(Protocol):
    """
    Protocolo para exportación a archivos.
    
    Define contrato para diferentes tipos de exportadores de archivos.
    "Interface Segregation Principle" - interfaz específica para archivos.
    """
    
    @abstractmethod
    def export_to_file(
        self, 
        data: Dict[str, Any], 
        file_path: Path
    ) -> bool:
        """
        Exporta datos a archivo.
        
        Args:
            data: Datos a exportar
            file_path: Ruta del archivo destino
            
        Returns:
            True si la exportación fue exitosa
        """
        pass
    
    @abstractmethod
    def get_file_extension(self) -> str:
        """
        Obtiene extensión de archivo para este exportador.
        
        Returns:
            Extensión de archivo (ej: '.json', '.csv')
        """
        pass
    
    @abstractmethod
    def validate_data(self, data: Dict[str, Any]) -> bool:
        """
        Valida que los datos sean compatibles con este formato.
        
        Args:
            data: Datos a validar
            
        Returns:
            True si los datos son válidos
        """
        pass


class ExportHandler(Protocol):
    """
    Protocolo para manejo coordinado de exportaciones.
    
    Coordina múltiples exportadores y maneja la lógica de exportación.
    "Facade Pattern" - simplifica la interfaz de exportación.
    """
    
    @abstractmethod
    def export_execution_results(
        self, 
        metrics: ExecutionMetrics,
        output_directory: Optional[Path] = None
    ) -> Dict[str, Path]:
        """
        Exporta resultados de ejecución a múltiples formatos.
        
        Args:
            metrics: Métricas a exportar
            output_directory: Directorio de salida opcional
            
        Returns:
            Diccionario con formato -> ruta de archivo generado
        """
        pass
    
    @abstractmethod
    def export_comparison_report(
        self,
        serial_metrics: ExecutionMetrics, 
        parallel_metrics: ExecutionMetrics,
        output_directory: Optional[Path] = None
    ) -> Dict[str, Path]:
        """
        Exporta reporte de comparación.
        
        Args:
            serial_metrics: Métricas seriales
            parallel_metrics: Métricas paralelas
            output_directory: Directorio de salida
            
        Returns:
            Archivos generados por formato
        """
        pass
    
    @abstractmethod
    def get_supported_formats(self) -> List[str]:
        """
        Obtiene formatos soportados por este handler.
        
        Returns:
            Lista de formatos soportados
        """
        pass
    
    @abstractmethod
    def cleanup_old_exports(
        self, 
        directory: Path, 
        max_age_days: int = 7
    ) -> int:
        """
        Limpia exportaciones antiguas.
        
        Args:
            directory: Directorio a limpiar
            max_age_days: Edad máxima en días
            
        Returns:
            Número de archivos eliminados
        """
        pass


class ReportGenerator(Protocol):
    """
    Protocolo para generación de reportes.
    
    Genera reportes completos con análisis y visualizaciones.
    "Template Method Pattern" - estructura común, implementación específica.
    """
    
    @abstractmethod
    def generate_performance_report(
        self, 
        metrics: ExecutionMetrics
    ) -> Dict[str, Any]:
        """
        Genera reporte de rendimiento completo.
        
        Args:
            metrics: Métricas de ejecución
            
        Returns:
            Reporte estructurado
        """
        pass
    
    @abstractmethod
    def generate_comparison_analysis(
        self,
        serial_metrics: ExecutionMetrics,
        parallel_metrics: ExecutionMetrics
    ) -> Dict[str, Any]:
        """
        Genera análisis comparativo.
        
        Args:
            serial_metrics: Métricas seriales
            parallel_metrics: Métricas paralelas
            
        Returns:
            Análisis comparativo
        """
        pass
    
    @abstractmethod
    def generate_scalability_analysis(
        self, 
        multi_run_metrics: List[ExecutionMetrics]
    ) -> Dict[str, Any]:
        """
        Genera análisis de escalabilidad.
        
        Args:
            multi_run_metrics: Métricas de múltiples ejecuciones
            
        Returns:
            Análisis de escalabilidad
        """
        pass
    
    @abstractmethod
    def add_theoretical_comparison(
        self, 
        actual_metrics: ExecutionMetrics,
        theoretical_analyzer: PerformanceAnalyzer
    ) -> Dict[str, Any]:
        """
        Añade comparación con valores teóricos.
        
        Args:
            actual_metrics: Métricas reales
            theoretical_analyzer: Analizador teórico
            
        Returns:
            Comparación teórica vs real
        """
        pass