"""
Factory para estrategias de paralelización.

Implementa Abstract Factory pattern para crear estrategias apropiadas
según configuración y condiciones del sistema.
"""
from typing import Dict, Type, Optional
from src.config import SystemConfig, RuntimeMetrics
from src.protocols.parallel_protocol import ParallelStrategy
from src.algorithms.parallel_strategies import (
    ProcessPoolStrategy,
    ThreadPoolStrategy, 
    SerialStrategy
)


class ParallelStrategyFactory:
    """
    Factory para crear estrategias de paralelización.
    
    Implementa Abstract Factory pattern siguiendo principios SOLID:
    - Single Responsibility: solo crea estrategias
    - Open/Closed: abierto para nuevas estrategias, cerrado para modificación
    - Dependency Inversion: depende de abstracciones, no de concreciones
    """
    
    def __init__(
        self, 
        process_strategy: ProcessPoolStrategy,
        thread_strategy: ThreadPoolStrategy,
        config: SystemConfig
    ):
        """
        Inicializa factory con estrategias inyectadas.
        
        "Explicit is better than implicit" - las dependencias se inyectan
        explícitamente en lugar de crearse internamente.
        
        Args:
            process_strategy: Estrategia de procesos configurada
            thread_strategy: Estrategia de threads configurada  
            config: Configuración del sistema
        """
        self._config = config
        self._strategies: Dict[str, ParallelStrategy] = {
            'process': process_strategy,
            'thread': thread_strategy,
            'serial': SerialStrategy(config, RuntimeMetrics(
                cpu_count=1, workers_used=1, array_size=config.array_size,
                chunk_size=config.array_size, chunks_count=1
            ))
        }
        
        # Estrategia por defecto basada en configuración
        self._default_strategy = self._determine_optimal_strategy()
    
    def create_strategy(self, strategy_type: Optional[str] = None) -> ParallelStrategy:
        """
        Crea estrategia específica o la óptima automáticamente.
        
        Args:
            strategy_type: Tipo específico ('process', 'thread', 'serial') 
                          o None para selección automática
                          
        Returns:
            Instancia de estrategia configurada
            
        Raises:
            ValueError: Si el tipo de estrategia no es válido
        """
        if strategy_type is None:
            strategy_type = self._default_strategy
        
        if strategy_type not in self._strategies:
            available = list(self._strategies.keys())
            raise ValueError(
                f"Tipo de estrategia '{strategy_type}' no válido. "
                f"Disponibles: {available}"
            )
        
        return self._strategies[strategy_type]
    
    def create_process_strategy(self) -> ParallelStrategy:
        """
        Crea estrategia de procesos específicamente.
        
        "Explicit is better than implicit" - método específico para claridad.
        """
        return self._strategies['process']
    
    def create_thread_strategy(self) -> ParallelStrategy:
        """Crea estrategia de threads específicamente."""
        return self._strategies['thread']
    
    def create_serial_strategy(self) -> ParallelStrategy:
        """Crea estrategia serial para baseline."""
        return self._strategies['serial']
    
    def get_available_strategies(self) -> Dict[str, str]:
        """
        Obtiene lista de estrategias disponibles con descripciones.
        
        Returns:
            Diccionario {nombre: descripción} de estrategias
        """
        descriptions = {
            'process': 'Paralelización con procesos (verdadero paralelismo)',
            'thread': 'Paralelización con threads (limitado por GIL)',
            'serial': 'Ejecución serial para comparación baseline'
        }
        
        return {
            name: descriptions.get(name, 'Sin descripción')
            for name in self._strategies.keys()
        }
    
    def get_recommended_strategy(self, array_size: int) -> str:
        """
        Recomienda estrategia óptima para tamaño de array específico.
        
        "Practicality beats purity" - recomendación basada en práctica,
        no en pureza teórica.
        
        Args:
            array_size: Tamaño del array a procesar
            
        Returns:
            Nombre de la estrategia recomendada
        """
        # Arrays muy pequeños: overhead de paralelización no vale la pena
        if array_size < 100:
            return 'serial'
        
        # Arrays pequeños: threads pueden ser suficientes
        elif array_size < 1000:
            return 'thread'
        
        # Arrays grandes: procesos para máximo rendimiento
        else:
            return 'process'
    
    def _determine_optimal_strategy(self) -> str:
        """
        Determina estrategia óptima basada en configuración del sistema.
        
        "In the face of ambiguity, refuse the temptation to guess."
        Usa heurísticas conservadoras basadas en evidencia empírica.
        """
        array_size = self._config.array_size
        workers_available = self._config.max_workers
        
        # Si solo hay un worker disponible, usar serial
        if workers_available <= 1:
            return 'serial'
        
        # Para arrays grandes con múltiples workers, usar procesos
        elif array_size >= 1000 and workers_available >= 2:
            return 'process'
        
        # Para casos intermedios, usar threads
        else:
            return 'thread'


class StrategySelector:
    """
    Selector inteligente de estrategias basado en condiciones dinámicas.
    
    "Complex is better than complicated" - lógica sofisticada 
    pero interfaz simple y clara.
    """
    
    def __init__(self, factory: ParallelStrategyFactory):
        """
        Inicializa selector con factory de estrategias.
        
        Args:
            factory: Factory configurado para crear estrategias
        """
        self._factory = factory
        self._performance_history: Dict[str, float] = {}
    
    def select_best_strategy(
        self, 
        array_size: int,
        cpu_intensive: bool = True,
        memory_constrained: bool = False
    ) -> ParallelStrategy:
        """
        Selecciona la mejor estrategia basada en condiciones actuales.
        
        Args:
            array_size: Tamaño del array a procesar
            cpu_intensive: Si la operación es CPU-intensiva
            memory_constrained: Si hay restricciones de memoria
            
        Returns:
            Estrategia óptima para las condiciones dadas
        """
        # Factores de decisión
        base_recommendation = self._factory.get_recommended_strategy(array_size)
        
        # Ajustes basados en condiciones
        if memory_constrained:
            # Procesos usan más memoria, preferir threads
            if base_recommendation == 'process':
                base_recommendation = 'thread'
        
        if not cpu_intensive:
            # Para operaciones I/O, threads pueden ser suficientes
            if base_recommendation == 'process' and array_size < 10000:
                base_recommendation = 'thread'
        
        # Considerar historial de rendimiento si existe
        if self._performance_history:
            best_performer = min(
                self._performance_history.items(),
                key=lambda x: x[1]
            )[0]
            
            # Si el mejor performer es significativamente mejor, usarlo
            current_perf = self._performance_history.get(base_recommendation, float('inf'))
            best_perf = self._performance_history[best_performer]
            
            if best_perf < current_perf * 0.8:  # 20% mejor
                base_recommendation = best_performer
        
        return self._factory.create_strategy(base_recommendation)
    
    def record_performance(self, strategy_name: str, execution_time: float) -> None:
        """
        Registra rendimiento de una estrategia para futuras decisiones.
        
        Args:
            strategy_name: Nombre de la estrategia utilizada
            execution_time: Tiempo de ejecución en segundos
        """
        # Usar promedio móvil para suavizar variaciones
        if strategy_name in self._performance_history:
            current_avg = self._performance_history[strategy_name]
            self._performance_history[strategy_name] = (current_avg + execution_time) / 2
        else:
            self._performance_history[strategy_name] = execution_time
    
    def get_performance_report(self) -> Dict[str, float]:
        """
        Obtiene reporte de rendimiento de todas las estrategias probadas.
        
        Returns:
            Diccionario con tiempos promedio por estrategia
        """
        return self._performance_history.copy()
    
    def reset_performance_history(self) -> None:
        """Limpia historial de rendimiento."""
        self._performance_history.clear()