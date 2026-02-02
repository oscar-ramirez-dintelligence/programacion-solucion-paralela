"""
Estrategias de paralelización usando Strategy Pattern.

Implementa diferentes algoritmos de paralelización intercambiables.
"Open/Closed Principle" - abierto para extensión (nuevas estrategias),
cerrado para modificación (código cliente no cambia).
"""
import time
import os
from typing import Optional, Callable, List, Tuple
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor, as_completed
from functools import partial
import numpy as np
import psutil

from src.config import SystemConfig, RuntimeMetrics
from src.protocols.parallel_protocol import (
    ParallelStrategy, 
    ArrayOperationResult, 
    WorkerProgress
)


def _sum_chunk(
    array_a: np.ndarray,
    array_b: np.ndarray, 
    start_idx: int,
    end_idx: int,
    worker_id: int,
    progress_callback: Optional[Callable] = None
) -> Tuple[int, int, np.ndarray, float]:
    """
    Función pura para sumar un chunk de arreglos.
    
    "Simple is better than complex" - función que hace una sola cosa bien.
    Es una función pura sin efectos secundarios.
    
    Args:
        array_a: Primer arreglo
        array_b: Segundo arreglo
        start_idx: Índice de inicio
        end_idx: Índice de fin
        worker_id: ID del worker
        progress_callback: Callback opcional para progreso
        
    Returns:
        Tupla (start_idx, end_idx, resultado, tiempo_procesamiento)
    """
    start_time = time.perf_counter()
    
    # Extraer chunks de los arreglos
    chunk_a = array_a[start_idx:end_idx]
    chunk_b = array_b[start_idx:end_idx]
    
    # Sumar elementos del chunk
    chunk_result = chunk_a + chunk_b
    
    # Reportar progreso si hay callback
    if progress_callback:
        progress = WorkerProgress(
            worker_id=worker_id,
            start_index=start_idx,
            end_index=end_idx,
            elements_processed=len(chunk_result),
            total_elements=end_idx - start_idx,
            progress_percent=100.0,
            is_completed=True,
            processing_time=time.perf_counter() - start_time
        )
        progress_callback(progress)
    
    processing_time = time.perf_counter() - start_time
    return start_idx, end_idx, chunk_result, processing_time


class ProcessPoolStrategy:
    """
    Estrategia de paralelización usando procesos.
    
    Utiliza ProcessPoolExecutor para verdadero paralelismo,
    evitando las limitaciones del GIL de Python.
    "Practicality beats purity" - sacrifica un poco de pureza funcional
    por rendimiento real en operaciones CPU-intensivas.
    """
    
    def __init__(self, config: SystemConfig, runtime_metrics: RuntimeMetrics):
        """
        Inicializa la estrategia con configuración inmutable.
        
        Args:
            config: Configuración del sistema
            runtime_metrics: Métricas de runtime
        """
        self._config = config
        self._metrics = runtime_metrics
        self._strategy_name = "ProcessPool"
    
    def execute_parallel_sum(
        self, 
        array_a: np.ndarray, 
        array_b: np.ndarray,
        progress_callback: Optional[Callable] = None
    ) -> ArrayOperationResult:
        """
        Ejecuta suma paralela usando pool de procesos.
        
        Divide el trabajo en chunks y los distribuye entre procesos.
        "Explicit is better than implicit" - manejo explícito del paralelismo.
        """
        start_time = time.perf_counter()
        process = psutil.Process()
        start_memory = process.memory_info().rss / 1024 / 1024  # MB
        
        # Crear chunks para distribución de trabajo
        chunks = self._create_chunks(len(array_a))
        result_array = np.zeros_like(array_a)
        
        # Función parcial con arreglos pre-configurados
        chunk_func = partial(
            _sum_chunk,
            array_a,
            array_b,
            progress_callback=progress_callback
        )
        
        # Ejecutar en paralelo usando procesos
        with ProcessPoolExecutor(max_workers=self._metrics.workers_used) as executor:
            # Crear tareas para cada chunk
            future_to_chunk = {
                executor.submit(
                    chunk_func, 
                    start_idx, 
                    end_idx, 
                    worker_id
                ): (worker_id, start_idx, end_idx)
                for worker_id, (start_idx, end_idx) in enumerate(chunks)
            }
            
            # Recopilar resultados conforme se completan
            for future in as_completed(future_to_chunk):
                try:
                    start_idx, end_idx, chunk_result, _ = future.result()
                    result_array[start_idx:end_idx] = chunk_result
                except Exception as exc:
                    worker_id, start_idx, end_idx = future_to_chunk[future]
                    print(f"Worker {worker_id} chunk [{start_idx}:{end_idx}] generó excepción: {exc}")
                    raise
        
        # Calcular métricas finales
        end_time = time.perf_counter()
        end_memory = process.memory_info().rss / 1024 / 1024
        cpu_usage = psutil.cpu_percent()
        
        return ArrayOperationResult(
            result_array=result_array,
            execution_time=end_time - start_time,
            workers_used=self._metrics.workers_used,
            chunks_processed=len(chunks),
            memory_usage_mb=end_memory - start_memory,
            cpu_usage_percent=cpu_usage,
            operation_type=self._strategy_name
        )
    
    def get_optimal_chunk_size(self, array_size: int) -> int:
        """
        Calcula tamaño óptimo de chunk para esta estrategia.
        
        Para procesos, chunks más grandes son mejores debido al overhead
        de serialización entre procesos.
        """
        min_chunk_size = 100  # Mínimo para justificar overhead de proceso
        optimal_size = max(min_chunk_size, array_size // self._metrics.workers_used)
        return optimal_size
    
    def get_strategy_name(self) -> str:
        """Retorna nombre de la estrategia."""
        return self._strategy_name
    
    def _create_chunks(self, array_size: int) -> List[Tuple[int, int]]:
        """
        Crea chunks balanceados para la distribución de trabajo.
        
        "Simple is better than complex" - algoritmo simple pero efectivo
        para división de trabajo equitativa.
        """
        chunk_size = self.get_optimal_chunk_size(array_size)
        chunks = []
        
        for i in range(0, array_size, chunk_size):
            end_idx = min(i + chunk_size, array_size)
            chunks.append((i, end_idx))
        
        return chunks


class ThreadPoolStrategy:
    """
    Estrategia de paralelización usando threads.
    
    Utiliza ThreadPoolExecutor. Aunque limitada por el GIL,
    puede ser útil para operaciones que involucran I/O o
    cuando se trabaja con librerías que liberan el GIL (como NumPy).
    """
    
    def __init__(self, config: SystemConfig, runtime_metrics: RuntimeMetrics):
        """
        Inicializa estrategia de threads.
        
        Args:
            config: Configuración del sistema
            runtime_metrics: Métricas de runtime
        """
        self._config = config
        self._metrics = runtime_metrics
        self._strategy_name = "ThreadPool"
    
    def execute_parallel_sum(
        self, 
        array_a: np.ndarray, 
        array_b: np.ndarray,
        progress_callback: Optional[Callable] = None
    ) -> ArrayOperationResult:
        """
        Ejecuta suma paralela usando pool de threads.
        
        Aunque limitado por GIL, NumPy puede liberar el GIL
        para operaciones vectorizadas.
        """
        start_time = time.perf_counter()
        process = psutil.Process()
        start_memory = process.memory_info().rss / 1024 / 1024
        
        chunks = self._create_chunks(len(array_a))
        result_array = np.zeros_like(array_a)
        
        chunk_func = partial(
            _sum_chunk,
            array_a,
            array_b,
            progress_callback=progress_callback
        )
        
        with ThreadPoolExecutor(max_workers=self._metrics.workers_used) as executor:
            future_to_chunk = {
                executor.submit(
                    chunk_func,
                    start_idx,
                    end_idx, 
                    worker_id
                ): (worker_id, start_idx, end_idx)
                for worker_id, (start_idx, end_idx) in enumerate(chunks)
            }
            
            for future in as_completed(future_to_chunk):
                try:
                    start_idx, end_idx, chunk_result, _ = future.result()
                    result_array[start_idx:end_idx] = chunk_result
                except Exception as exc:
                    worker_id, start_idx, end_idx = future_to_chunk[future]
                    print(f"Thread {worker_id} chunk [{start_idx}:{end_idx}] generó excepción: {exc}")
                    raise
        
        end_time = time.perf_counter()
        end_memory = process.memory_info().rss / 1024 / 1024
        cpu_usage = psutil.cpu_percent()
        
        return ArrayOperationResult(
            result_array=result_array,
            execution_time=end_time - start_time,
            workers_used=self._metrics.workers_used,
            chunks_processed=len(chunks),
            memory_usage_mb=end_memory - start_memory,
            cpu_usage_percent=cpu_usage,
            operation_type=self._strategy_name
        )
    
    def get_optimal_chunk_size(self, array_size: int) -> int:
        """
        Tamaño óptimo para threads.
        
        Threads tienen menos overhead que procesos,
        por lo que pueden manejar chunks más pequeños.
        """
        min_chunk_size = 50
        optimal_size = max(min_chunk_size, array_size // (self._metrics.workers_used * 2))
        return optimal_size
    
    def get_strategy_name(self) -> str:
        """Retorna nombre de la estrategia."""
        return self._strategy_name
    
    def _create_chunks(self, array_size: int) -> List[Tuple[int, int]]:
        """Crea chunks para threads."""
        chunk_size = self.get_optimal_chunk_size(array_size)
        chunks = []
        
        for i in range(0, array_size, chunk_size):
            end_idx = min(i + chunk_size, array_size)
            chunks.append((i, end_idx))
        
        return chunks


class SerialStrategy:
    """
    Estrategia serial (no paralela) para comparación.
    
    "Explicit is better than implicit" - implementa la misma interfaz
    para facilitar comparaciones directas de rendimiento.
    """
    
    def __init__(self, config: SystemConfig, runtime_metrics: RuntimeMetrics):
        """
        Inicializa estrategia serial.
        
        Args:
            config: Configuración del sistema 
            runtime_metrics: Métricas de runtime
        """
        self._config = config
        self._metrics = runtime_metrics
        self._strategy_name = "Serial"
    
    def execute_parallel_sum(
        self, 
        array_a: np.ndarray, 
        array_b: np.ndarray,
        progress_callback: Optional[Callable] = None
    ) -> ArrayOperationResult:
        """
        Ejecuta suma serial para establecer baseline.
        
        "Simple is better than complex" - la implementación más directa posible.
        """
        start_time = time.perf_counter()
        process = psutil.Process()
        start_memory = process.memory_info().rss / 1024 / 1024
        
        # Suma serial simple
        result_array = array_a + array_b
        
        # Simular reporte de progreso para consistency
        if progress_callback:
            progress = WorkerProgress(
                worker_id=0,
                start_index=0,
                end_index=len(array_a),
                elements_processed=len(array_a),
                total_elements=len(array_a),
                progress_percent=100.0,
                is_completed=True,
                processing_time=time.perf_counter() - start_time
            )
            progress_callback(progress)
        
        end_time = time.perf_counter()
        end_memory = process.memory_info().rss / 1024 / 1024
        cpu_usage = psutil.cpu_percent()
        
        return ArrayOperationResult(
            result_array=result_array,
            execution_time=end_time - start_time,
            workers_used=1,
            chunks_processed=1,
            memory_usage_mb=end_memory - start_memory,
            cpu_usage_percent=cpu_usage,
            operation_type=self._strategy_name
        )
    
    def get_optimal_chunk_size(self, array_size: int) -> int:
        """Para estrategia serial, el chunk es todo el arreglo."""
        return array_size
    
    def get_strategy_name(self) -> str:
        """Retorna nombre de la estrategia."""
        return self._strategy_name