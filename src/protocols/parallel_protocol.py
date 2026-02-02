"""
Protocolos (interfaces) para el sistema de suma paralela.

Define contratos claros usando typing.Protocol siguiendo principios SOLID.
"Readability counts" - interfaces explícitas mejoran la comprensión del código.

Los protocolos implementan Interface Segregation Principle:
cada protocolo tiene una responsabilidad específica y bien definida.
"""
from abc import abstractmethod
from typing import Protocol, List, Tuple, Dict, Any, Optional
import numpy as np
from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class WorkerProgress:
    """
    Estado inmutable del progreso de un worker.
    
    "Simple is better than complex" - estructura de datos simple
    que encapsula toda la información necesaria de un worker.
    """
    worker_id: int
    start_index: int
    end_index: int
    elements_processed: int
    total_elements: int
    progress_percent: float
    is_completed: bool
    processing_time: Optional[float] = None


@dataclass(frozen=True)
class ArrayOperationResult:
    """
    Resultado inmutable de una operación de arreglos.
    
    Encapsula tanto el resultado como metadatos de la operación.
    Siguiendo "Explicit is better than implicit".
    """
    result_array: np.ndarray
    execution_time: float
    workers_used: int
    chunks_processed: int
    memory_usage_mb: float
    cpu_usage_percent: float
    operation_type: str


@dataclass(frozen=True)
class ExecutionMetrics:
    """
    Métricas completas de ejecución inmutables.
    
    Centraliza todas las métricas de rendimiento en una estructura coherente.
    "Namespaces are one honking great idea -- let's do more of those!"
    """
    serial_time: float
    parallel_time: float
    speedup_factor: float
    efficiency_percent: float
    workers_performance: List[WorkerProgress]
    memory_peak_mb: float
    cpu_peak_percent: float
    timestamp: datetime


class ParallelStrategy(Protocol):
    """
    Protocolo para estrategias de paralelización.
    
    Implementa Strategy Pattern permitiendo intercambiar algoritmos
    de paralelización sin modificar el código cliente.
    "Open/Closed Principle" - abierto para extensión, cerrado para modificación.
    """
    
    @abstractmethod
    def execute_parallel_sum(
        self, 
        array_a: np.ndarray, 
        array_b: np.ndarray,
        progress_callback: Optional[callable] = None
    ) -> ArrayOperationResult:
        """
        Ejecuta suma paralela de dos arreglos.
        
        Args:
            array_a: Primer arreglo a sumar
            array_b: Segundo arreglo a sumar  
            progress_callback: Función opcional para reportar progreso
            
        Returns:
            Resultado de la operación con métricas incluidas
        """
        pass
    
    @abstractmethod
    def get_optimal_chunk_size(self, array_size: int) -> int:
        """
        Calcula el tamaño óptimo de chunk para el array dado.
        
        Args:
            array_size: Tamaño del arreglo a procesar
            
        Returns:
            Tamaño óptimo de chunk para esta estrategia
        """
        pass
    
    @abstractmethod
    def get_strategy_name(self) -> str:
        """
        Retorna el nombre de la estrategia.
        
        Returns:
            Nombre identificador de la estrategia
        """
        pass


class ChunkingStrategy(Protocol):
    """
    Protocolo para estrategias de división en chunks.
    
    Permite diferentes algoritmos de división de trabajo.
    "Single Responsibility Principle" - se enfoca únicamente en la división.
    """
    
    @abstractmethod
    def create_chunks(
        self, 
        array_size: int, 
        num_workers: int
    ) -> List[Tuple[int, int]]:
        """
        Crea chunks balanceados para los workers.
        
        Args:
            array_size: Tamaño total del arreglo
            num_workers: Número de workers disponibles
            
        Returns:
            Lista de tuplas (start_index, end_index) para cada chunk
        """
        pass
    
    @abstractmethod
    def get_load_balance_score(self, chunks: List[Tuple[int, int]]) -> float:
        """
        Calcula score de balance de carga para los chunks.
        
        Args:
            chunks: Lista de chunks a evaluar
            
        Returns:
            Score entre 0.0 y 1.0 (1.0 = perfectamente balanceado)
        """
        pass