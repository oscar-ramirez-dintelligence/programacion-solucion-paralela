"""
Protocolos para sistema de métricas y monitoreo.

Define interfaces para recolección, análisis y reporting de métricas.
"Separation of Concerns" - métricas separadas de la lógica principal.
"""
from typing import Protocol, Dict, Any, List, Optional
from abc import abstractmethod
from datetime import datetime
import numpy as np

from src.protocols.parallel_protocol import ExecutionMetrics, WorkerProgress, ArrayOperationResult


class MetricsCollector(Protocol):
    """
    Protocolo para recolección de métricas.
    
    Abstrae la recolección de diferentes tipos de métricas de rendimiento.
    "Single Responsibility Principle" - se enfoca solo en recolectar métricas.
    """
    
    @abstractmethod
    def start_collection(self, operation_name: str) -> None:
        """
        Inicia recolección de métricas para una operación.
        
        Args:
            operation_name: Nombre de la operación a monitorear
        """
        pass
    
    @abstractmethod
    def record_worker_progress(self, worker_progress: WorkerProgress) -> None:
        """
        Registra progreso de un worker.
        
        Args:
            worker_progress: Estado del worker
        """
        pass
    
    @abstractmethod
    def record_operation_result(self, result: ArrayOperationResult) -> None:
        """
        Registra resultado de una operación.
        
        Args:
            result: Resultado de la operación
        """
        pass
    
    @abstractmethod
    def finish_collection(self) -> ExecutionMetrics:
        """
        Finaliza recolección y calcula métricas finales.
        
        Returns:
            Métricas completas de ejecución
        """
        pass
    
    @abstractmethod
    def get_current_metrics(self) -> Dict[str, Any]:
        """
        Obtiene métricas actuales sin finalizar la recolección.
        
        Returns:
            Diccionario con métricas actuales
        """
        pass


class PerformanceAnalyzer(Protocol):
    """
    Protocolo para análisis de rendimiento.
    
    Analiza métricas recolectadas y calcula indicadores de rendimiento.
    "Open/Closed Principle" - extensible para nuevos tipos de análisis.
    """
    
    @abstractmethod
    def calculate_speedup(
        self, 
        serial_time: float, 
        parallel_time: float
    ) -> float:
        """
        Calcula factor de aceleración (speedup).
        
        Args:
            serial_time: Tiempo de ejecución serial
            parallel_time: Tiempo de ejecución paralela
            
        Returns:
            Factor de speedup
        """
        pass
    
    @abstractmethod
    def calculate_efficiency(
        self, 
        speedup: float, 
        num_workers: int
    ) -> float:
        """
        Calcula eficiencia del paralelismo.
        
        Args:
            speedup: Factor de aceleración
            num_workers: Número de workers utilizados
            
        Returns:
            Eficiencia como porcentaje
        """
        pass
    
    @abstractmethod
    def analyze_load_balance(
        self, 
        workers: List[WorkerProgress]
    ) -> Dict[str, float]:
        """
        Analiza balance de carga entre workers.
        
        Args:
            workers: Lista de progreso de workers
            
        Returns:
            Métricas de balance de carga
        """
        pass
    
    @abstractmethod
    def calculate_amdahl_theoretical_speedup(
        self, 
        parallel_fraction: float, 
        num_workers: int
    ) -> float:
        """
        Calcula speedup teórico según Ley de Amdahl.
        
        Args:
            parallel_fraction: Fracción paralelizable del código
            num_workers: Número de workers
            
        Returns:
            Speedup teórico máximo
        """
        pass


class SystemMonitor(Protocol):
    """
    Protocolo para monitoreo del sistema.
    
    Monitorea recursos del sistema durante la ejecución.
    "Interface Segregation Principle" - interfaz específica para monitoreo.
    """
    
    @abstractmethod
    def start_monitoring(self) -> None:
        """Inicia monitoreo del sistema."""
        pass
    
    @abstractmethod
    def get_cpu_usage(self) -> float:
        """
        Obtiene uso actual de CPU.
        
        Returns:
            Porcentaje de uso de CPU
        """
        pass
    
    @abstractmethod
    def get_memory_usage(self) -> float:
        """
        Obtiene uso actual de memoria.
        
        Returns:
            Memoria usada en MB
        """
        pass
    
    @abstractmethod
    def get_process_count(self) -> int:
        """
        Obtiene número de procesos activos.
        
        Returns:
            Número de procesos
        """
        pass
    
    @abstractmethod
    def stop_monitoring(self) -> Dict[str, float]:
        """
        Detiene monitoreo y retorna métricas finales.
        
        Returns:
            Diccionario con métricas del sistema
        """
        pass


class MetricsValidator(Protocol):
    """
    Protocolo para validación de métricas.
    
    Valida coherencia y sanidad de las métricas recolectadas.
    "Explicit is better than implicit" - validación explícita de datos.
    """
    
    @abstractmethod
    def validate_execution_metrics(self, metrics: ExecutionMetrics) -> bool:
        """
        Valida coherencia de métricas de ejecución.
        
        Args:
            metrics: Métricas a validar
            
        Returns:
            True si las métricas son válidas
        """
        pass
    
    @abstractmethod
    def validate_speedup_bounds(
        self, 
        speedup: float, 
        num_workers: int
    ) -> bool:
        """
        Valida que el speedup esté dentro de límites teóricos.
        
        Args:
            speedup: Factor de aceleración
            num_workers: Número de workers
            
        Returns:
            True si el speedup es válido
        """
        pass
    
    @abstractmethod
    def get_validation_report(self) -> Dict[str, Any]:
        """
        Genera reporte de validación.
        
        Returns:
            Reporte detallado de validación
        """
        pass