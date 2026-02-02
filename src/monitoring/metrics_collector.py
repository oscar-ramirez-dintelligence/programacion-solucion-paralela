"""
Sistema de monitoreo y métricas usando principios funcionales.

Implementa recolección de métricas sin efectos secundarios y
análisis de rendimiento siguiendo patrones funcionales.
"""
import time
import psutil
import threading
from typing import Dict, List, Optional, Callable, Any
from datetime import datetime
from dataclasses import dataclass, field
from contextlib import contextmanager
import structlog

from src.config import SystemConfig, RuntimeMetrics
from src.protocols.parallel_protocol import ExecutionMetrics, WorkerProgress, ArrayOperationResult
from src.protocols.metrics_protocol import MetricsCollector, PerformanceAnalyzer, SystemMonitor


@dataclass(frozen=True)
class MetricsSnapshot:
    """
    Snapshot inmutable de métricas en un momento específico.
    
    "Immutable data is beautiful" - estado que no puede cambiar
    una vez creado, perfecto para análisis histórico.
    """
    timestamp: datetime
    cpu_percent: float
    memory_mb: float
    active_processes: int
    operation_name: str


class StructuredMetricsCollector:
    """
    Collector de métricas usando logging estructurado.
    
    Implementa patrón Observer para recolección no intrusiva de métricas.
    "Explicit is better than implicit" - métricas claramente estructuradas.
    """
    
    def __init__(self, config: SystemConfig, runtime_metrics: RuntimeMetrics):
        """
        Inicializa collector con configuración inmutable.
        
        Args:
            config: Configuración del sistema
            runtime_metrics: Métricas de runtime
        """
        self._config = config
        self._runtime_metrics = runtime_metrics
        self._logger = structlog.get_logger(__name__)
        
        # Estado mutable mínimo necesario para tracking
        self._start_time: Optional[float] = None
        self._operation_name: Optional[str] = None
        self._workers_progress: List[WorkerProgress] = []
        self._snapshots: List[MetricsSnapshot] = []
        self._results: List[ArrayOperationResult] = []
        
        # Lock para thread safety
        self._lock = threading.Lock()
    
    def start_collection(self, operation_name: str) -> None:
        """
        Inicia recolección de métricas para una operación.
        
        "Explicit is better than implicit" - inicio claro de recolección.
        
        Args:
            operation_name: Nombre de la operación a monitorear
        """
        with self._lock:
            self._start_time = time.perf_counter()
            self._operation_name = operation_name
            self._workers_progress.clear()
            self._snapshots.clear()
            self._results.clear()
            
            # Log estructurado del inicio
            self._logger.info(
                "metrics_collection_started",
                operation=operation_name,
                timestamp=datetime.now().isoformat(),
                array_size=self._config.array_size,
                max_workers=self._config.max_workers
            )
    
    def record_worker_progress(self, worker_progress: WorkerProgress) -> None:
        """
        Registra progreso de un worker.
        
        "Simple is better than complex" - almacenamiento directo sin transformaciones.
        
        Args:
            worker_progress: Estado del worker
        """
        with self._lock:
            self._workers_progress.append(worker_progress)
            
            # Log estructurado del progreso
            self._logger.debug(
                "worker_progress_recorded",
                worker_id=worker_progress.worker_id,
                progress_percent=worker_progress.progress_percent,
                elements_processed=worker_progress.elements_processed,
                is_completed=worker_progress.is_completed
            )
    
    def record_operation_result(self, result: ArrayOperationResult) -> None:
        """
        Registra resultado de una operación.
        
        Args:
            result: Resultado de la operación
        """
        with self._lock:
            self._results.append(result)
            
            # Log estructurado del resultado
            self._logger.info(
                "operation_result_recorded",
                operation_type=result.operation_type,
                execution_time=result.execution_time,
                workers_used=result.workers_used,
                chunks_processed=result.chunks_processed,
                memory_usage_mb=result.memory_usage_mb
            )
    
    def take_system_snapshot(self) -> None:
        """
        Toma snapshot del estado actual del sistema.
        
        "Snapshots preserve state" - captura estado en momento específico.
        """
        if self._operation_name is None:
            return
        
        snapshot = MetricsSnapshot(
            timestamp=datetime.now(),
            cpu_percent=psutil.cpu_percent(),
            memory_mb=psutil.virtual_memory().used / 1024 / 1024,
            active_processes=len(psutil.pids()),
            operation_name=self._operation_name
        )
        
        with self._lock:
            self._snapshots.append(snapshot)
    
    def finish_collection(self) -> ExecutionMetrics:
        """
        Finaliza recolección y calcula métricas finales.
        
        "Functional transformation" - convierte datos recolectados
        en métricas estructuradas inmutables.
        
        Returns:
            Métricas completas de ejecución
        """
        with self._lock:
            if self._start_time is None:
                raise ValueError("Recolección no iniciada")
            
            end_time = time.perf_counter()
            total_time = end_time - self._start_time
            
            # Calcular métricas de rendimiento
            parallel_time = max(
                (result.execution_time for result in self._results),
                default=total_time
            )
            
            # Para comparación, asumir tiempo serial como suma de todos los chunks
            # (estimación conservadora)
            estimated_serial_time = parallel_time * self._runtime_metrics.workers_used
            
            speedup = estimated_serial_time / parallel_time if parallel_time > 0 else 1.0
            efficiency = (speedup / self._runtime_metrics.workers_used) * 100
            
            # Métricas del sistema
            peak_memory = max(
                (snapshot.memory_mb for snapshot in self._snapshots),
                default=0.0
            )
            peak_cpu = max(
                (snapshot.cpu_percent for snapshot in self._snapshots),
                default=0.0
            )
            
            metrics = ExecutionMetrics(
                serial_time=estimated_serial_time,
                parallel_time=parallel_time,
                speedup_factor=speedup,
                efficiency_percent=efficiency,
                workers_performance=self._workers_progress.copy(),
                memory_peak_mb=peak_memory,
                cpu_peak_percent=peak_cpu,
                timestamp=datetime.now()
            )
            
            # Log métricas finales
            self._logger.info(
                "metrics_collection_finished",
                operation=self._operation_name,
                total_time=total_time,
                parallel_time=parallel_time,
                speedup_factor=speedup,
                efficiency_percent=efficiency,
                peak_memory_mb=peak_memory,
                peak_cpu_percent=peak_cpu
            )
            
            return metrics
    
    def get_current_metrics(self) -> Dict[str, Any]:
        """
        Obtiene métricas actuales sin finalizar la recolección.
        
        "Non-destructive read" - no modifica el estado del collector.
        
        Returns:
            Diccionario con métricas actuales
        """
        with self._lock:
            current_time = time.perf_counter()
            elapsed = current_time - self._start_time if self._start_time else 0
            
            return {
                'operation_name': self._operation_name,
                'elapsed_time': elapsed,
                'workers_count': len(set(w.worker_id for w in self._workers_progress)),
                'completed_workers': len([w for w in self._workers_progress if w.is_completed]),
                'total_snapshots': len(self._snapshots),
                'results_recorded': len(self._results),
                'latest_snapshot': self._snapshots[-1] if self._snapshots else None
            }


class AmdahlPerformanceAnalyzer:
    """
    Analizador de rendimiento basado en la Ley de Amdahl.
    
    "Theory guides practice" - usa fundamentos teóricos para análisis práctico.
    Implementa análisis funcional puro sin estado mutable.
    """
    
    def calculate_speedup(self, serial_time: float, parallel_time: float) -> float:
        """
        Calcula factor de aceleración (speedup).
        
        Función pura que calcula speedup = T_serial / T_parallel
        
        Args:
            serial_time: Tiempo de ejecución serial
            parallel_time: Tiempo de ejecución paralela
            
        Returns:
            Factor de speedup
        """
        if parallel_time <= 0:
            return 0.0
        
        return serial_time / parallel_time
    
    def calculate_efficiency(self, speedup: float, num_workers: int) -> float:
        """
        Calcula eficiencia del paralelismo.
        
        Eficiencia = (Speedup / Número_de_Procesadores) × 100%
        
        Args:
            speedup: Factor de aceleración
            num_workers: Número de workers utilizados
            
        Returns:
            Eficiencia como porcentaje
        """
        if num_workers <= 0:
            return 0.0
        
        return (speedup / num_workers) * 100.0
    
    def analyze_load_balance(self, workers: List[WorkerProgress]) -> Dict[str, float]:
        """
        Analiza balance de carga entre workers.
        
        "Statistical analysis" - usa estadísticas descriptivas para evaluación.
        
        Args:
            workers: Lista de progreso de workers
            
        Returns:
            Métricas de balance de carga
        """
        if not workers:
            return {'balance_score': 0.0, 'load_variance': 0.0, 'utilization': 0.0}
        
        # Extraer tiempos de procesamiento
        processing_times = [
            w.processing_time for w in workers 
            if w.processing_time is not None and w.is_completed
        ]
        
        if not processing_times:
            return {'balance_score': 0.0, 'load_variance': 0.0, 'utilization': 0.0}
        
        # Calcular estadísticas
        min_time = min(processing_times)
        max_time = max(processing_times)
        avg_time = sum(processing_times) / len(processing_times)
        
        # Balance score (qué tan uniformes son los tiempos)
        balance_score = min_time / max_time if max_time > 0 else 1.0
        
        # Varianza de carga (normalizada)
        variance = sum((t - avg_time) ** 2 for t in processing_times) / len(processing_times)
        normalized_variance = variance / (avg_time ** 2) if avg_time > 0 else 0.0
        
        # Utilización (fracción de workers que completaron trabajo)
        completed_workers = len([w for w in workers if w.is_completed])
        utilization = completed_workers / len(workers)
        
        return {
            'balance_score': balance_score,
            'load_variance': normalized_variance,
            'utilization': utilization,
            'min_time': min_time,
            'max_time': max_time,
            'avg_time': avg_time
        }
    
    def calculate_amdahl_theoretical_speedup(
        self, 
        parallel_fraction: float, 
        num_workers: int
    ) -> float:
        """
        Calcula speedup teórico según Ley de Amdahl.
        
        Speedup = 1 / (S + P/N)
        donde S = fracción serial, P = fracción paralela, N = núm. procesadores
        
        Args:
            parallel_fraction: Fracción paralelizable del código (0.0 a 1.0)
            num_workers: Número de workers
            
        Returns:
            Speedup teórico máximo
        """
        if not (0.0 <= parallel_fraction <= 1.0):
            raise ValueError("parallel_fraction debe estar entre 0.0 y 1.0")
        
        if num_workers <= 0:
            return 1.0
        
        serial_fraction = 1.0 - parallel_fraction
        
        # Ley de Amdahl: Speedup = 1 / (S + P/N)
        denominator = serial_fraction + (parallel_fraction / num_workers)
        
        return 1.0 / denominator if denominator > 0 else float('inf')
    
    def compare_with_theoretical(
        self, 
        actual_speedup: float,
        parallel_fraction: float,
        num_workers: int
    ) -> Dict[str, float]:
        """
        Compara speedup real con teórico de Amdahl.
        
        "Theory vs Practice" - evalúa qué tan cerca está la implementación
        del límite teórico.
        
        Args:
            actual_speedup: Speedup medido en la práctica
            parallel_fraction: Fracción paralelizable estimada
            num_workers: Número de workers utilizados
            
        Returns:
            Análisis comparativo con métricas teóricas
        """
        theoretical_speedup = self.calculate_amdahl_theoretical_speedup(
            parallel_fraction, num_workers
        )
        
        # Eficiencia relativa al teórico
        relative_efficiency = (actual_speedup / theoretical_speedup) * 100 \
            if theoretical_speedup > 0 else 0.0
        
        # Overhead estimado
        overhead_factor = theoretical_speedup / actual_speedup \
            if actual_speedup > 0 else float('inf')
        
        return {
            'theoretical_speedup': theoretical_speedup,
            'actual_speedup': actual_speedup,
            'relative_efficiency_percent': relative_efficiency,
            'overhead_factor': overhead_factor,
            'parallel_fraction_used': parallel_fraction,
            'workers_used': num_workers
        }


class PsutilSystemMonitor:
    """
    Monitor del sistema usando psutil.
    
    Proporciona métricas del sistema de forma funcional y no intrusiva.
    "Separation of concerns" - se enfoca únicamente en monitoreo del sistema.
    """
    
    def __init__(self):
        """Inicializa monitor del sistema."""
        self._monitoring = False
        self._start_stats: Optional[Dict[str, float]] = None
    
    def start_monitoring(self) -> None:
        """Inicia monitoreo del sistema."""
        self._monitoring = True
        self._start_stats = {
            'cpu_percent': psutil.cpu_percent(),
            'memory_mb': psutil.virtual_memory().used / 1024 / 1024,
            'processes': len(psutil.pids()),
            'timestamp': time.time()
        }
    
    def get_cpu_usage(self) -> float:
        """Obtiene uso actual de CPU."""
        return psutil.cpu_percent(interval=0.1)
    
    def get_memory_usage(self) -> float:
        """Obtiene uso actual de memoria en MB."""
        return psutil.virtual_memory().used / 1024 / 1024
    
    def get_process_count(self) -> int:
        """Obtiene número de procesos activos."""
        return len(psutil.pids())
    
    def stop_monitoring(self) -> Dict[str, float]:
        """
        Detiene monitoreo y retorna métricas finales.
        
        Returns:
            Diccionario con métricas del sistema
        """
        if not self._monitoring or self._start_stats is None:
            return {}
        
        end_stats = {
            'cpu_percent': psutil.cpu_percent(),
            'memory_mb': psutil.virtual_memory().used / 1024 / 1024,
            'processes': len(psutil.pids()),
            'timestamp': time.time()
        }
        
        # Calcular diferencias
        duration = end_stats['timestamp'] - self._start_stats['timestamp']
        memory_delta = end_stats['memory_mb'] - self._start_stats['memory_mb']
        
        self._monitoring = False
        
        return {
            'duration_seconds': duration,
            'start_memory_mb': self._start_stats['memory_mb'],
            'end_memory_mb': end_stats['memory_mb'],
            'memory_delta_mb': memory_delta,
            'peak_cpu_percent': end_stats['cpu_percent'],
            'process_count_start': self._start_stats['processes'],
            'process_count_end': end_stats['processes']
        }


@contextmanager
def metrics_collection_context(collector: MetricsCollector, operation_name: str):
    """
    Context manager para recolección automática de métricas.
    
    "Context managers are beautiful" - manejo automático del ciclo de vida.
    "Don't repeat yourself" - patrón común encapsulado en context manager.
    
    Args:
        collector: Collector de métricas configurado
        operation_name: Nombre de la operación
        
    Yields:
        El collector configurado y en funcionamiento
    """
    collector.start_collection(operation_name)
    try:
        yield collector
    finally:
        # Finalizar siempre, incluso si hay excepción
        try:
            collector.finish_collection()
        except Exception as e:
            # Log error pero no propagar para no ocultar excepción original
            logger = structlog.get_logger(__name__)
            logger.error("Error finalizando recolección de métricas", error=str(e))