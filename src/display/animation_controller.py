"""
Controlador de animaciones Rich para efectos visuales dinámicos.

Gestiona spinners, transiciones y animaciones durante el procesamiento paralelo.
"""
import time
import threading
from typing import List, Optional, Dict, Any
from rich.console import Console
from rich.spinner import Spinner
from rich.live import Live
from rich.layout import Layout
from rich.panel import Panel
from rich.text import Text
from rich.align import Align
from rich.columns import Columns
from contextlib import contextmanager

from src.config import SystemConfig, RuntimeMetrics
from src.protocols.parallel_protocol import WorkerProgress


class RichAnimationController:
    """
    Controlador de animaciones Rich para feedback visual dinámico.
    
    "Visual feedback enhances understanding" - las animaciones hacen
    visible el paralelismo en tiempo real.
    """
    
    def __init__(self, config: SystemConfig, runtime_metrics: RuntimeMetrics):
        """
        Inicializa controlador con configuración.
        
        Args:
            config: Configuración del sistema
            runtime_metrics: Métricas de runtime
        """
        self._config = config
        self._runtime_metrics = runtime_metrics
        self._console = Console()
        
        # Estado de animación
        self._live_display: Optional[Live] = None
        self._is_animating = False
        self._animation_thread: Optional[threading.Thread] = None
        
        # Estilos de spinner por worker
        self._spinner_styles = [
            "dots", "dots2", "dots3", "dots4", "dots5",
            "line", "line2", "pipe", "simpleDots", "simpleDotsScrolling",
            "star", "star2", "flip", "hamburger", "growVertical"
        ]
        
        # Colores para workers
        self._worker_colors = [
            "red", "green", "blue", "yellow", "magenta", 
            "cyan", "white", "bright_red", "bright_green", "bright_blue"
        ]
    
    def start_processing_animation(self) -> None:
        """
        Inicia animación de procesamiento principal.
        
        "Immediate feedback" - usuario sabe inmediatamente que algo está pasando.
        """
        if self._is_animating:
            return
        
        self._is_animating = True
        
        # Layout inicial con spinner principal
        layout = self._create_processing_layout()
        
        self._live_display = Live(
            layout, 
            console=self._console,
            refresh_per_second=10,  # 10 FPS para suavidad
            auto_refresh=True
        )
        self._live_display.start()
        
        # Mensaje inicial
        self._console.print("🚀 Iniciando procesamiento paralelo...", style="bold green")
    
    def update_progress_animation(self, workers: List[WorkerProgress]) -> None:
        """
        Actualiza animación con progreso de workers.
        
        "Real-time feedback" - progreso visible por worker con colores únicos.
        
        Args:
            workers: Estados actuales de workers
        """
        if not self._is_animating or self._live_display is None:
            return
        
        # Crear layout actualizado con progreso de workers
        updated_layout = self._create_workers_progress_layout(workers)
        self._live_display.update(updated_layout)
    
    def finish_animation(self, success: bool = True) -> None:
        """
        Finaliza animación con mensaje de estado.
        
        Args:
            success: Si la operación fue exitosa
        """
        if not self._is_animating:
            return
        
        self._is_animating = False
        
        if self._live_display:
            self._live_display.stop()
            self._live_display = None
        
        # Mensaje final con emoji apropiado
        if success:
            self._console.print("✅ Procesamiento paralelo completado exitosamente!", style="bold green")
        else:
            self._console.print("❌ Error en el procesamiento paralelo", style="bold red")
    
    def get_worker_color(self, worker_id: int) -> str:
        """
        Obtiene color único para un worker.
        
        Args:
            worker_id: ID del worker
            
        Returns:
            Código de color para Rich
        """
        return self._worker_colors[worker_id % len(self._worker_colors)]
    
    def _create_processing_layout(self) -> Layout:
        """
        Crea layout inicial para animación de procesamiento.
        
        Returns:
            Layout configurado para animación inicial
        """
        # Panel principal con información del sistema
        system_info = Panel(
            self._format_system_info(),
            title="🖥️ Configuración del Sistema",
            border_style="cyan"
        )
        
        # Panel con spinner principal
        spinner = Spinner("dots", text="Inicializando workers paralelos...")
        spinner_panel = Panel(
            Align.center(spinner),
            title="🔄 Estado del Procesamiento",
            border_style="green"
        )
        
        # Layout en columnas
        layout = Layout()
        layout.split_row(
            Layout(system_info, name="system"),
            Layout(spinner_panel, name="status")
        )
        
        return layout
    
    def _create_workers_progress_layout(self, workers: List[WorkerProgress]) -> Layout:
        """
        Crea layout con progreso detallado de workers.
        
        Args:
            workers: Estados de workers
            
        Returns:
            Layout actualizado con progreso de workers
        """
        if not workers:
            return self._create_processing_layout()
        
        # Panel de información del sistema
        system_info = Panel(
            self._format_system_info(),
            title="🖥️ Configuración del Sistema",
            border_style="cyan"
        )
        
        # Panel con progreso de workers
        workers_progress = self._create_workers_panel(workers)
        
        # Panel de estadísticas generales
        stats_panel = Panel(
            self._format_progress_stats(workers),
            title="📊 Estadísticas Generales",
            border_style="yellow"
        )
        
        # Layout principal
        layout = Layout()
        layout.split_row(
            Layout(system_info, name="system", ratio=1),
            Layout(workers_progress, name="workers", ratio=2),
            Layout(stats_panel, name="stats", ratio=1)
        )
        
        return layout
    
    def _create_workers_panel(self, workers: List[WorkerProgress]) -> Panel:
        """
        Crea panel con estado detallado de cada worker.
        
        Args:
            workers: Estados de workers
            
        Returns:
            Panel con información de workers
        """
        content_lines = []
        
        for worker in workers:
            color = self.get_worker_color(worker.worker_id)
            
            # Crear representación visual del worker
            if worker.is_completed:
                status_icon = "✅"
                spinner = ""
                status_color = "green"
            else:
                status_icon = "🔄"
                # Spinner específico para este worker
                spinner_style = self._spinner_styles[worker.worker_id % len(self._spinner_styles)]
                spinner = f" {Spinner(spinner_style).render(time.time())}"
                status_color = color
            
            # Barra de progreso visual
            progress_bar = self._create_simple_progress_bar(worker.progress_percent, color)
            
            # Línea de información del worker
            worker_line = Text()
            worker_line.append(f"Worker {worker.worker_id}: ", style=f"bold {color}")
            worker_line.append(status_icon)
            worker_line.append(f" [{worker.start_index:,}-{worker.end_index:,}] ")
            worker_line.append(progress_bar)
            worker_line.append(f" {worker.progress_percent:5.1f}%", style=status_color)
            
            if worker.processing_time:
                worker_line.append(f" ({worker.processing_time:.3f}s)", style="dim")
            
            content_lines.append(worker_line)
        
        # Unir todas las líneas
        content = Text("\n").join(content_lines)
        
        return Panel(
            content,
            title="👥 Estado de Workers",
            border_style="magenta"
        )
    
    def _create_simple_progress_bar(self, progress_percent: float, color: str) -> Text:
        """
        Crea barra de progreso simple para animación.
        
        Args:
            progress_percent: Porcentaje de progreso
            color: Color de la barra
            
        Returns:
            Texto formateado con barra de progreso
        """
        bar_length = 15
        filled_length = int(bar_length * progress_percent / 100)
        
        filled_char = "█"
        empty_char = "░"
        
        bar = filled_char * filled_length + empty_char * (bar_length - filled_length)
        return Text(bar, style=f"bold {color}")
    
    def _format_system_info(self) -> str:
        """
        Formatea información del sistema para display.
        
        Returns:
            Texto formateado con información del sistema
        """
        return f"""🔢 Array Size:    {self._config.array_size:,} elementos
👥 Workers:       {self._runtime_metrics.workers_used}
🖥️  CPU Cores:     {self._runtime_metrics.cpu_count}
📦 Chunk Size:    ~{self._config.chunk_size:,} elementos
⚡ Paralelismo:   {(self._runtime_metrics.workers_used / self._runtime_metrics.cpu_count * 100):.1f}% CPU"""
    
    def _format_progress_stats(self, workers: List[WorkerProgress]) -> str:
        """
        Formatea estadísticas generales de progreso.
        
        Args:
            workers: Estados de workers
            
        Returns:
            Texto formateado con estadísticas
        """
        if not workers:
            return "Inicializando..."
        
        completed = len([w for w in workers if w.is_completed])
        total_elements = sum(w.elements_processed for w in workers)
        total_target = sum(w.total_elements for w in workers)
        
        overall_progress = (total_elements / total_target * 100) if total_target > 0 else 0
        
        return f"""✅ Completados:   {completed}/{len(workers)} workers
📊 Progreso:      {overall_progress:.1f}%
🔢 Elementos:     {total_elements:,}/{total_target:,}
⏱️  Estado:        {'Finalizando' if completed == len(workers) else 'Procesando'}"""
    
    @contextmanager
    def animation_context(self):
        """
        Context manager para manejo automático de animaciones.
        
        "Context managers are beautiful" - inicio/fin automático de animaciones.
        """
        self.start_processing_animation()
        try:
            yield self
        except Exception as e:
            self.finish_animation(success=False)
            raise
        else:
            self.finish_animation(success=True)
    
    def show_transition_effect(self, message: str, color: str = "cyan") -> None:
        """
        Muestra efecto de transición entre fases.
        
        Args:
            message: Mensaje de transición
            color: Color del efecto
        """
        # Efecto de transición con caracteres especiales
        transition_text = Text()
        transition_text.append("◆" * 20, style=f"bold {color}")
        transition_text.append(f" {message} ", style=f"bold white")
        transition_text.append("◆" * 20, style=f"bold {color}")
        
        self._console.print()
        self._console.print(Align.center(transition_text))
        self._console.print()
        
        # Pausa breve para visibilidad
        time.sleep(0.5)
    
    def create_live_display(self, renderable) -> Live:
        """
        Crea display en vivo para contenido dinámico.
        
        Args:
            renderable: Objeto a renderizar
            
        Returns:
            Display en vivo configurado
        """
        return Live(
            renderable,
            console=self._console,
            refresh_per_second=self._config.animation_speed * 10,
            auto_refresh=True
        )
    
    def animate_completion(self, workers: List[WorkerProgress]) -> None:
        """
        Anima la finalización exitosa del procesamiento.
        
        Args:
            workers: Workers completados
        """
        # Efecto de celebración
        celebration_text = Text("🎉 ¡PROCESAMIENTO COMPLETADO! 🎉", style="bold green")
        
        # Mostrar estadísticas finales con animación
        final_panel = Panel(
            Align.center(celebration_text),
            title="🏆 Éxito",
            border_style="green"
        )
        
        self._console.print()
        self._console.print(final_panel)
        self._console.print()
        
        # Breve pausa para efecto visual
        time.sleep(1.0)


class WorkerAnimationTracker:
    """
    Tracker específico para animaciones de workers individuales.
    
    "Single Responsibility" - se enfoca únicamente en tracking de workers.
    """
    
    def __init__(self, animation_controller: RichAnimationController):
        """
        Inicializa tracker con controlador.
        
        Args:
            animation_controller: Controlador de animaciones
        """
        self._controller = animation_controller
        self._worker_states: Dict[int, WorkerProgress] = {}
        self._last_update = time.time()
    
    def update_worker(self, worker_progress: WorkerProgress) -> None:
        """
        Actualiza estado de un worker específico.
        
        Args:
            worker_progress: Nuevo estado del worker
        """
        self._worker_states[worker_progress.worker_id] = worker_progress
        
        # Actualizar animación si ha pasado suficiente tiempo
        current_time = time.time()
        if current_time - self._last_update >= 0.1:  # Máximo 10 FPS
            self._controller.update_progress_animation(list(self._worker_states.values()))
            self._last_update = current_time
    
    def get_current_states(self) -> List[WorkerProgress]:
        """
        Obtiene estados actuales de todos los workers.
        
        Returns:
            Lista con estados actuales
        """
        return list(self._worker_states.values())
    
    def clear_states(self) -> None:
        """Limpia todos los estados de workers."""
        self._worker_states.clear()