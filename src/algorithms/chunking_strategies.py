"""
Estrategias de división en chunks (chunking strategies).

Implementa diferentes algoritmos para dividir arrays en chunks
para procesamiento paralelo usando Strategy Pattern.
"""
from typing import List, Tuple
import math
from src.protocols.parallel_protocol import ChunkingStrategy


class EqualChunkingStrategy:
    """
    Estrategia de división en chunks iguales.
    
    Divide el array en chunks de tamaño igual (o casi igual).
    "Simple is better than complex" - estrategia más directa y fácil de entender.
    """
    
    def create_chunks(self, array_size: int, num_workers: int) -> List[Tuple[int, int]]:
        """
        Crea chunks de tamaño igual para todos los workers.
        
        Args:
            array_size: Tamaño total del array
            num_workers: Número de workers disponibles
            
        Returns:
            Lista de tuplas (start_index, end_index) para cada chunk
        """
        chunk_size = math.ceil(array_size / num_workers)
        chunks = []
        
        for i in range(num_workers):
            start_idx = i * chunk_size
            end_idx = min(start_idx + chunk_size, array_size)
            
            # Solo agregar chunks válidos
            if start_idx < array_size:
                chunks.append((start_idx, end_idx))
        
        return chunks
    
    def get_load_balance_score(self, chunks: List[Tuple[int, int]]) -> float:
        """
        Calcula score de balance de carga para chunks iguales.
        
        Args:
            chunks: Lista de chunks a evaluar
            
        Returns:
            Score entre 0.0 y 1.0 (1.0 = perfectamente balanceado)
        """
        if not chunks:
            return 0.0
        
        # Calcular tamaños de cada chunk
        chunk_sizes = [end - start for start, end in chunks]
        
        # Calcular estadísticas
        min_size = min(chunk_sizes)
        max_size = max(chunk_sizes)
        
        # Score basado en la diferencia entre min y max
        if max_size == 0:
            return 1.0
        
        balance_score = min_size / max_size
        return balance_score


class AdaptiveChunkingStrategy:
    """
    Estrategia adaptativa que ajusta el tamaño de chunks
    basado en características del sistema.
    
    "Practicality beats purity" - optimiza para condiciones reales del sistema.
    """
    
    def __init__(self, min_chunk_size: int = 100, max_chunk_size: int = 10000):
        """
        Inicializa estrategia adaptativa.
        
        Args:
            min_chunk_size: Tamaño mínimo de chunk
            max_chunk_size: Tamaño máximo de chunk
        """
        self.min_chunk_size = min_chunk_size
        self.max_chunk_size = max_chunk_size
    
    def create_chunks(self, array_size: int, num_workers: int) -> List[Tuple[int, int]]:
        """
        Crea chunks adaptativos basados en tamaño óptimo.
        
        Considera los límites mínimo y máximo para evitar chunks ineficientes.
        """
        # Calcular tamaño base
        base_chunk_size = array_size // num_workers
        
        # Ajustar dentro de límites
        optimal_chunk_size = max(
            self.min_chunk_size,
            min(base_chunk_size, self.max_chunk_size)
        )
        
        chunks = []
        current_pos = 0
        
        while current_pos < array_size:
            end_pos = min(current_pos + optimal_chunk_size, array_size)
            chunks.append((current_pos, end_pos))
            current_pos = end_pos
        
        return chunks
    
    def get_load_balance_score(self, chunks: List[Tuple[int, int]]) -> float:
        """
        Score de balance para chunks adaptativos.
        
        Considera tanto el balance como la adherencia a límites óptimos.
        """
        if not chunks:
            return 0.0
        
        chunk_sizes = [end - start for start, end in chunks]
        
        # Factor de balance (igual que EqualChunkingStrategy)
        min_size = min(chunk_sizes)
        max_size = max(chunk_sizes)
        balance_factor = min_size / max_size if max_size > 0 else 1.0
        
        # Factor de eficiencia (chunks dentro de rango óptimo)
        efficient_chunks = sum(
            1 for size in chunk_sizes 
            if self.min_chunk_size <= size <= self.max_chunk_size
        )
        efficiency_factor = efficient_chunks / len(chunks)
        
        # Score combinado
        return (balance_factor + efficiency_factor) / 2


class DynamicChunkingStrategy:
    """
    Estrategia dinámica que puede ajustar chunks basado en
    rendimiento previo o características del workload.
    
    "Complex is better than complicated" - sofisticada pero no complicada.
    """
    
    def __init__(self):
        """Inicializa estrategia dinámica."""
        self.performance_history = []
        self.optimal_ratios = {}
    
    def create_chunks(self, array_size: int, num_workers: int) -> List[Tuple[int, int]]:
        """
        Crea chunks dinámicos basados en historial de rendimiento.
        
        Si no hay historial, usa estrategia conservadora.
        """
        if not self.performance_history:
            # Sin historial, usar distribución conservadora
            return self._create_conservative_chunks(array_size, num_workers)
        
        # Con historial, optimizar basado en datos previos
        return self._create_optimized_chunks(array_size, num_workers)
    
    def _create_conservative_chunks(
        self, 
        array_size: int, 
        num_workers: int
    ) -> List[Tuple[int, int]]:
        """
        Crea chunks conservadores para primera ejecución.
        
        "In the face of ambiguity, refuse the temptation to guess."
        Usa distribución simple y segura.
        """
        chunk_size = array_size // num_workers
        chunks = []
        
        for i in range(num_workers):
            start_idx = i * chunk_size
            if i == num_workers - 1:  # Último chunk toma el remainder
                end_idx = array_size
            else:
                end_idx = start_idx + chunk_size
            
            if start_idx < array_size:
                chunks.append((start_idx, end_idx))
        
        return chunks
    
    def _create_optimized_chunks(
        self, 
        array_size: int, 
        num_workers: int
    ) -> List[Tuple[int, int]]:
        """
        Crea chunks optimizados basado en historial.
        
        Utiliza datos de rendimiento previo para optimizar distribución.
        """
        # Por ahora, implementación similar a conservadora
        # En implementación completa, usaría machine learning
        # para optimizar basado en performance_history
        return self._create_conservative_chunks(array_size, num_workers)
    
    def record_performance(
        self, 
        chunks: List[Tuple[int, int]], 
        worker_times: List[float]
    ) -> None:
        """
        Registra rendimiento para futura optimización.
        
        Args:
            chunks: Chunks utilizados
            worker_times: Tiempos de cada worker
        """
        performance_data = {
            'chunks': chunks,
            'worker_times': worker_times,
            'total_time': sum(worker_times),
            'max_time': max(worker_times),
            'balance_score': self.get_load_balance_score(chunks)
        }
        self.performance_history.append(performance_data)
    
    def get_load_balance_score(self, chunks: List[Tuple[int, int]]) -> float:
        """
        Score de balance considerando historial de rendimiento.
        
        Combina balance teórico con datos empíricos si están disponibles.
        """
        if not chunks:
            return 0.0
        
        chunk_sizes = [end - start for start, end in chunks]
        min_size = min(chunk_sizes)
        max_size = max(chunk_sizes)
        
        theoretical_balance = min_size / max_size if max_size > 0 else 1.0
        
        # Si hay historial, ajustar con datos empíricos
        if self.performance_history:
            avg_balance = sum(
                perf['balance_score'] for perf in self.performance_history
            ) / len(self.performance_history)
            
            # Combinar teórico con empírico
            empirical_weight = 0.3
            final_score = (
                theoretical_balance * (1 - empirical_weight) +
                avg_balance * empirical_weight
            )
            return final_score
        
        return theoretical_balance


class ChunkingStrategyFactory:
    """
    Factory para crear estrategias de chunking.
    
    Implementa Abstract Factory pattern para estrategias de chunking.
    "There should be one-- and preferably only one --obvious way to do it."
    """
    
    @staticmethod
    def create_equal_chunking() -> ChunkingStrategy:
        """Crea estrategia de chunks iguales."""
        return EqualChunkingStrategy()
    
    @staticmethod
    def create_adaptive_chunking(
        min_chunk_size: int = 100, 
        max_chunk_size: int = 10000
    ) -> ChunkingStrategy:
        """Crea estrategia adaptativa con parámetros configurables."""
        return AdaptiveChunkingStrategy(min_chunk_size, max_chunk_size)
    
    @staticmethod
    def create_dynamic_chunking() -> ChunkingStrategy:
        """Crea estrategia dinámica con aprendizaje."""
        return DynamicChunkingStrategy()
    
    @staticmethod
    def create_optimal_for_size(array_size: int) -> ChunkingStrategy:
        """
        Crea estrategia óptima basada en tamaño de array.
        
        "Practicality beats purity" - selección automática de la mejor estrategia.
        
        Args:
            array_size: Tamaño del array a procesar
            
        Returns:
            Estrategia óptima para el tamaño dado
        """
        if array_size < 1000:
            # Arrays pequeños: estrategia simple
            return EqualChunkingStrategy()
        elif array_size < 100000:
            # Arrays medianos: estrategia adaptativa
            return AdaptiveChunkingStrategy()
        else:
            # Arrays grandes: estrategia dinámica
            return DynamicChunkingStrategy()