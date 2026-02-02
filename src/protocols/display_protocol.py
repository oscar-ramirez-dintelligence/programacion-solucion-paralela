"""
Protocolos para el sistema de visualización.

Define interfaces para el rendering y display usando Rich.
"Interface Segregation Principle" - interfaces específicas para cada responsabilidad.
"""
from typing import Protocol, List, Optional, Dict, Any
from abc import abstractmethod
from rich.console import Console
from rich.layout import Layout
from rich.live import Live

from src.protocols.parallel_protocol import WorkerProgress, ExecutionMetrics, ArrayOperationResult


class DisplayRenderer(Protocol):
    """
    Protocolo para renderizado de visualización.
    
    Define el contrato para diferentes tipos de renderizadores.
    "Dependency Inversion Principle" - el código de alto nivel no depende de detalles.
    """
    
    @abstractmethod
    def render_arrays(
        self, 
        array_a: List[int], 
        array_b: List[int], 
        result_array: Optional[List[int]] = None
    ) -> None:
        """
        Renderiza los arreglos en formato visual.
        
        Args:
            array_a: Primer arreglo
            array_b: Segundo arreglo
            result_array: Arreglo resultado (opcional)
        """
        pass
    
    @abstractmethod
    def render_worker_progress(self, workers: List[WorkerProgress]) -> None:
        """
        Renderiza el progreso de los workers en tiempo real.
        
        Args:
            workers: Lista de estados de workers
        """
        pass
    
    @abstractmethod
    def render_metrics(self, metrics: ExecutionMetrics) -> None:
        """
        Renderiza métricas de ejecución.
        
        Args:
            metrics: Métricas completas de ejecución
        """
        pass
    
    @abstractmethod
    def render_comparison(
        self, 
        serial_result: ArrayOperationResult,
        parallel_result: ArrayOperationResult
    ) -> None:
        """
        Renderiza comparación entre ejecución serial y paralela.
        
        Args:
            serial_result: Resultado de ejecución serial
            parallel_result: Resultado de ejecución paralela
        """
        pass


class LayoutManager(Protocol):
    """
    Protocolo para gestión de layouts de Rich.
    
    Maneja la disposición y organización visual de componentes.
    "Single Responsibility Principle" - se enfoca solo en el layout.
    """
    
    @abstractmethod
    def create_main_layout(self) -> Layout:
        """
        Crea el layout principal de la aplicación.
        
        Returns:
            Layout configurado para la aplicación
        """
        pass
    
    @abstractmethod
    def update_arrays_section(
        self, 
        layout: Layout, 
        array_a: List[int], 
        array_b: List[int],
        result: Optional[List[int]] = None
    ) -> None:
        """
        Actualiza la sección de arreglos en el layout.
        
        Args:
            layout: Layout a actualizar
            array_a: Primer arreglo
            array_b: Segundo arreglo
            result: Arreglo resultado
        """
        pass
    
    @abstractmethod
    def update_progress_section(
        self, 
        layout: Layout, 
        workers: List[WorkerProgress]
    ) -> None:
        """
        Actualiza la sección de progreso de workers.
        
        Args:
            layout: Layout a actualizar
            workers: Lista de estados de workers
        """
        pass


class AnimationController(Protocol):
    """
    Protocolo para control de animaciones.
    
    Maneja las animaciones y transiciones visuales.
    "Open/Closed Principle" - extensible para nuevos tipos de animaciones.
    """
    
    @abstractmethod
    def start_processing_animation(self) -> None:
        """Inicia animación de procesamiento."""
        pass
    
    @abstractmethod
    def update_progress_animation(self, workers: List[WorkerProgress]) -> None:
        """
        Actualiza animación de progreso.
        
        Args:
            workers: Estados actuales de workers
        """
        pass
    
    @abstractmethod
    def finish_animation(self, success: bool = True) -> None:
        """
        Finaliza animación.
        
        Args:
            success: Si la operación fue exitosa
        """
        pass
    
    @abstractmethod
    def get_worker_color(self, worker_id: int) -> str:
        """
        Obtiene color único para un worker.
        
        Args:
            worker_id: ID del worker
            
        Returns:
            Código de color para Rich
        """
        pass


class ConsoleManager(Protocol):
    """
    Protocolo para gestión de la consola.
    
    Abstrae las operaciones de consola para facilitar testing.
    "Testability" - interfaces permiten mock fácil en tests.
    """
    
    @abstractmethod
    def get_console(self) -> Console:
        """
        Obtiene instancia de consola configurada.
        
        Returns:
            Console de Rich configurada
        """
        pass
    
    @abstractmethod
    def create_live_display(self, renderable: Any) -> Live:
        """
        Crea display en vivo.
        
        Args:
            renderable: Objeto a renderizar
            
        Returns:
            Live display configurado
        """
        pass
    
    @abstractmethod
    def clear_screen(self) -> None:
        """Limpia la pantalla de la consola."""
        pass
    
    @abstractmethod
    def pause_for_input(self, message: str = "Presiona Enter para continuar...") -> None:
        """
        Pausa para input del usuario.
        
        Args:
            message: Mensaje a mostrar
        """
        pass