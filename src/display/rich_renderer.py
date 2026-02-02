"""
Renderizador Rich para visualización colorida e interactiva.

Implementa visualización completa con tablas, progress bars, animaciones
y colores únicos por worker usando Rich.
"""
import time
from typing import List, Optional, Dict, Any
from rich.console import Console
from rich.table import Table
from rich.progress import Progress, TaskID, BarColumn, TextColumn, TimeElapsedColumn
from rich.layout import Layout
from rich.panel import Panel
from rich.text import Text
from rich.align import Align
from rich.columns import Columns
from rich.rule import Rule
import numpy as np

from src.config import SystemConfig, RuntimeMetrics
from src.protocols.display_protocol import DisplayRenderer, LayoutManager, AnimationController
from src.protocols.parallel_protocol import WorkerProgress, ExecutionMetrics, ArrayOperationResult


class RichDisplayRenderer:
    """
    Renderizador principal usando Rich para visualización interactiva.
    
    "Beautiful is better than ugly" - interfaces visuales claras y atractivas
    que hacen el paralelismo visible y comprensible.
    """
    
    def __init__(self, config: SystemConfig, runtime_metrics: RuntimeMetrics):
        """
        Inicializa renderizador con configuración.
        
        Args:
            config: Configuración del sistema
            runtime_metrics: Métricas de runtime
        """
        self._config = config
        self._runtime_metrics = runtime_metrics
        self._console = Console()
        
        # Paleta de colores para workers
        self._worker_colors = [
            "red", "green", "blue", "yellow", "magenta", 
            "cyan", "white", "bright_red", "bright_green", "bright_blue",
            "bright_yellow", "bright_magenta", "bright_cyan"
        ]
        
        # Estado para tracking de progreso
        self._progress: Optional[Progress] = None
        self._worker_tasks: Dict[int, TaskID] = {}
    
    def render_arrays(
        self, 
        array_a: List[int], 
        array_b: List[int], 
        result_array: Optional[List[int]] = None
    ) -> None:
        """
        Renderiza arrays en formato visual tabular.
        
        Muestra los primeros y últimos elementos para arrays grandes.
        "Readability counts" - formato claro y legible.
        
        Args:
            array_a: Primer arreglo
            array_b: Segundo arreglo
            result_array: Arreglo resultado (opcional)
        """
        # Crear tabla para arrays
        table = Table(title="🔢 Arreglos de Datos", show_header=True, header_style="bold magenta")
        
        # Configurar columnas
        table.add_column("Índice", style="dim", width=8)
        table.add_column("Array A", style="bold blue", justify="center")
        table.add_column("Array B", style="bold green", justify="center")
        
        if result_array is not None:
            table.add_column("Resultado (A + B)", style="bold red", justify="center")
        
        # Mostrar primeros elementos
        display_count = min(10, len(array_a))
        
        for i in range(display_count):
            row_data = [str(i), str(array_a[i]), str(array_b[i])]
            if result_array is not None:
                row_data.append(str(result_array[i]))
            table.add_row(*row_data)
        
        # Si el array es grande, mostrar separador y últimos elementos
        if len(array_a) > display_count:
            table.add_row("...", "...", "...", "..." if result_array else None, style="dim")
            
            # Últimos elementos
            for i in range(max(0, len(array_a) - 5), len(array_a)):
                row_data = [str(i), str(array_a[i]), str(array_b[i])]
                if result_array is not None:
                    row_data.append(str(result_array[i]))
                table.add_row(*row_data)
        
        # Información adicional
        info_panel = Panel(
            f"📊 Tamaño total: {len(array_a):,} elementos\n"
            f"🎯 Workers configurados: {self._runtime_metrics.workers_used}\n"
            f"📦 Chunks por worker: ~{len(array_a) // self._runtime_metrics.workers_used:,} elementos",
            title="Información de Procesamiento",
            border_style="cyan"
        )
        
        self._console.print(table)
        self._console.print(info_panel)
    
    def render_worker_progress(self, workers: List[WorkerProgress]) -> None:
        """
        Renderiza progreso de workers en tiempo real con colores únicos.
        
        "Visual feedback is essential" - progreso visible para cada worker
        con identificación por colores.
        
        Args:
            workers: Lista de estados de workers
        """
        if not workers:
            return
        
        # Crear tabla de progreso de workers
        table = Table(title="🚀 Progreso de Workers Paralelos", show_header=True)
        table.add_column("Worker ID", style="bold", justify="center")
        table.add_column("Color", justify="center")
        table.add_column("Rango", style="cyan")
        table.add_column("Elementos", justify="center")
        table.add_column("Progreso", style="yellow", justify="center")
        table.add_column("Estado", justify="center")
        table.add_column("Tiempo", style="green", justify="center")
        
        for worker in workers:
            worker_color = self._get_worker_color(worker.worker_id)
            
            # Símbolo de color
            color_symbol = Text("●", style=f"bold {worker_color}")
            
            # Barra de progreso visual
            progress_bar = self._create_progress_bar(worker.progress_percent, worker_color)
            
            # Estado con emoji
            status = "✅ Completado" if worker.is_completed else "🔄 Procesando"
            status_style = "bold green" if worker.is_completed else "bold yellow"
            
            # Tiempo de procesamiento
            time_str = f"{worker.processing_time:.3f}s" if worker.processing_time else "N/A"
            
            table.add_row(
                f"Worker {worker.worker_id}",
                color_symbol,
                f"[{worker.start_index:,} - {worker.end_index:,}]",
                f"{worker.elements_processed:,}/{worker.total_elements:,}",
                progress_bar,
                Text(status, style=status_style),
                time_str
            )
        
        self._console.print(table)
    
    def render_metrics(self, metrics: ExecutionMetrics) -> None:
        """
        Renderiza métricas de ejecución en formato visual atractivo.
        
        Args:
            metrics: Métricas completas de ejecución
        """
        # Panel principal de métricas
        metrics_content = self._format_metrics_content(metrics)
        metrics_panel = Panel(
            metrics_content,
            title="📈 Métricas de Rendimiento",
            border_style="green",
            padding=(1, 2)
        )
        
        # Panel de análisis de workers
        workers_analysis = self._format_workers_analysis(metrics.workers_performance)
        workers_panel = Panel(
            workers_analysis,
            title="👥 Análisis de Workers",
            border_style="blue",
            padding=(1, 2)
        )
        
        # Renderizar en columnas
        columns = Columns([metrics_panel, workers_panel], equal=True)
        self._console.print(columns)
    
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
        # Calcular métricas comparativas
        speedup = serial_result.execution_time / parallel_result.execution_time
        efficiency = (speedup / parallel_result.workers_used) * 100
        
        # Tabla comparativa
        table = Table(title="⚡ Comparación: Serial vs Paralelo", show_header=True)
        table.add_column("Métrica", style="bold", justify="left")
        table.add_column("Serial", style="cyan", justify="center")
        table.add_column("Paralelo", style="magenta", justify="center")
        table.add_column("Mejora", style="green", justify="center")
        
        table.add_row(
            "Tiempo de Ejecución",
            f"{serial_result.execution_time:.3f}s",
            f"{parallel_result.execution_time:.3f}s",
            f"{speedup:.2f}x más rápido"
        )
        
        table.add_row(
            "Workers Utilizados",
            "1",
            str(parallel_result.workers_used),
            f"+{parallel_result.workers_used - 1} workers"
        )
        
        table.add_row(
            "Eficiencia",
            "100%",
            f"{efficiency:.1f}%",
            f"{efficiency - 100:+.1f}% vs ideal"
        )
        
        table.add_row(
            "Memoria Utilizada",
            f"{serial_result.memory_usage_mb:.1f} MB",
            f"{parallel_result.memory_usage_mb:.1f} MB",
            f"{parallel_result.memory_usage_mb - serial_result.memory_usage_mb:+.1f} MB"
        )
        
        self._console.print(table)
        
        # Panel de conclusiones
        conclusions = self._generate_conclusions(speedup, efficiency, parallel_result.workers_used)
        conclusions_panel = Panel(
            conclusions,
            title="🎯 Conclusiones del Análisis",
            border_style="yellow"
        )
        self._console.print(conclusions_panel)
    
    def _get_worker_color(self, worker_id: int) -> str:
        """Obtiene color único para un worker."""
        return self._worker_colors[worker_id % len(self._worker_colors)]
    
    def _create_progress_bar(self, progress_percent: float, color: str) -> Text:
        """
        Crea barra de progreso visual usando caracteres Unicode.
        
        Args:
            progress_percent: Porcentaje de progreso (0-100)
            color: Color para la barra
            
        Returns:
            Texto formateado con barra de progreso
        """
        bar_length = 20
        filled_length = int(bar_length * progress_percent / 100)
        
        # Caracteres para la barra
        filled_char = "█"
        empty_char = "░"
        
        bar = filled_char * filled_length + empty_char * (bar_length - filled_length)
        return Text(f"{bar} {progress_percent:6.1f}%", style=f"bold {color}")
    
    def _format_metrics_content(self, metrics: ExecutionMetrics) -> str:
        """
        Formatea contenido de métricas principales.
        
        Args:
            metrics: Métricas de ejecución
            
        Returns:
            Texto formateado para el panel de métricas
        """
        return f"""⏱️  Tiempo Serial:     {metrics.serial_time:.3f}s
⚡ Tiempo Paralelo:   {metrics.parallel_time:.3f}s
🚀 Factor Speedup:    {metrics.speedup_factor:.2f}x
📊 Eficiencia:        {metrics.efficiency_percent:.1f}%
🖥️  CPU Pico:          {metrics.cpu_peak_percent:.1f}%
💾 Memoria Pico:      {metrics.memory_peak_mb:.1f} MB
👥 Workers Activos:   {len(metrics.workers_performance)}
📅 Timestamp:         {metrics.timestamp.strftime('%H:%M:%S')}"""
    
    def _format_workers_analysis(self, workers: List[WorkerProgress]) -> str:
        """
        Formatea análisis de rendimiento de workers.
        
        Args:
            workers: Lista de progreso de workers
            
        Returns:
            Texto formateado con análisis de workers
        """
        if not workers:
            return "No hay datos de workers disponibles"
        
        completed_workers = [w for w in workers if w.is_completed and w.processing_time]
        
        if not completed_workers:
            return "Ningún worker completado aún"
        
        times = [w.processing_time for w in completed_workers]
        min_time = min(times)
        max_time = max(times)
        avg_time = sum(times) / len(times)
        
        # Balance de carga
        balance_score = min_time / max_time if max_time > 0 else 1.0
        
        return f"""⏱️  Tiempo Mínimo:     {min_time:.3f}s
⏱️  Tiempo Máximo:     {max_time:.3f}s
⏱️  Tiempo Promedio:   {avg_time:.3f}s
⚖️  Balance de Carga:  {balance_score:.2f} ({balance_score * 100:.1f}%)
✅ Workers Completados: {len(completed_workers)}/{len(workers)}
📈 Variación:         {((max_time - min_time) / avg_time * 100):.1f}%
🎯 Utilización:       {(len(completed_workers) / len(workers) * 100):.1f}%"""
    
    def _generate_conclusions(self, speedup: float, efficiency: float, workers_used: int) -> str:
        """
        Genera conclusiones automáticas del análisis.
        
        Args:
            speedup: Factor de aceleración
            efficiency: Eficiencia del paralelismo
            workers_used: Número de workers utilizados
            
        Returns:
            Texto con conclusiones del análisis
        """
        conclusions = []
        
        # Análisis de speedup
        if speedup >= workers_used * 0.8:
            conclusions.append("🔥 Excelente speedup - el paralelismo es muy efectivo")
        elif speedup >= workers_used * 0.5:
            conclusions.append("✅ Buen speedup - el paralelismo proporciona beneficios claros")
        else:
            conclusions.append("⚠️  Speedup limitado - posible overhead de paralelización")
        
        # Análisis de eficiencia
        if efficiency >= 80:
            conclusions.append("🎯 Alta eficiencia - uso óptimo de recursos")
        elif efficiency >= 50:
            conclusions.append("📊 Eficiencia moderada - hay margen para optimización")
        else:
            conclusions.append("🔧 Baja eficiencia - revisar distribución de carga")
        
        # Recomendaciones
        if speedup < workers_used * 0.3:
            conclusions.append("💡 Recomendación: considerar menos workers o arrays más grandes")
        elif efficiency > 90:
            conclusions.append("💡 Recomendación: este paralelismo es ideal para estos datos")
        
        return "\n".join(conclusions)
    
    def clear_screen(self) -> None:
        """Limpia la pantalla de la consola."""
        self._console.clear()
    
    def print_header(self, title: str) -> None:
        """
        Imprime encabezado principal con estilo.
        
        Args:
            title: Título a mostrar
        """
        rule = Rule(title, style="bold blue")
        self._console.print(rule)
    
    def print_section(self, title: str) -> None:
        """
        Imprime separador de sección.
        
        Args:
            title: Título de la sección
        """
        section_text = Text(f"\n{title}", style="bold yellow")
        self._console.print(section_text)
    
    def pause_for_input(self, message: str = "Presiona Enter para continuar...") -> None:
        """
        Pausa para input del usuario con mensaje personalizado.
        
        Args:
            message: Mensaje a mostrar
        """
        styled_message = Text(message, style="bold cyan")
        self._console.print(styled_message, end="")
        input()
    
    def show_summary(self, title: str, data: Dict[str, Any]) -> None:
        """
        Muestra resumen de datos en panel formateado.
        
        Args:
            title: Título del resumen
            data: Datos a mostrar
        """
        content_lines = []
        for key, value in data.items():
            content_lines.append(f"{key}: {value}")
        
        panel = Panel(
            "\n".join(content_lines),
            title=title,
            border_style="green"
        )
        self._console.print(panel)