"""
Pipeline funcional de ejecución para suma paralela de arreglos.

Coordina todos los componentes siguiendo principios funcionales y
el patrón de Pipeline Pattern para flujo de datos claro y mantenible.
"""
import time
from typing import Tuple, Optional, Callable, Dict, Any, List
from functools import partial, reduce, wraps
from dataclasses import dataclass
import numpy as np
import structlog

from src.config import SystemConfig, RuntimeMetrics
from src.algorithms.array_operations import (
    create_demo_arrays_with_description,
    sum_arrays,
    verify_parallel_result
)
from src.algorithms.parallel_strategies import SerialStrategy
from src.patterns.strategy import ParallelStrategyFactory, StrategySelector
from src.factories.component_factory import ApplicationFactory
from src.protocols.parallel_protocol import ArrayOperationResult, ExecutionMetrics, WorkerProgress
from src.display.animation_controller import WorkerAnimationTracker


@dataclass(frozen=True)
class PipelineResult:
    """
    Resultado inmutable del pipeline de ejecución.
    
    "Immutable data structures are beautiful" - encapsula todos los resultados
    de forma que no puedan ser modificados accidentalmente.
    """
    serial_result: ArrayOperationResult
    parallel_result: ArrayOperationResult
    execution_metrics: ExecutionMetrics
    verification_passed: bool
    verification_message: str
    pipeline_duration: float


class FunctionalExecutionPipeline:
    """
    Pipeline de ejecución funcional para suma paralela.
    
    Implementa el patrón Pipeline para crear un flujo de datos limpio y mantenible.
    "Composition over inheritance" - combina componentes en lugar de heredar.
    """
    
    def __init__(
        self,
        strategy_factory: ParallelStrategyFactory,
        display_factory: ApplicationFactory,
        metrics_collector,
        export_handler,
        config: SystemConfig,
        runtime_metrics: RuntimeMetrics
    ):
        """
        Inicializa pipeline con dependencias inyectadas.
        
        "Dependency Injection is clean" - todas las dependencias vienen del exterior,
        facilitando testing y modularidad.
        
        Args:
            strategy_factory: Factory para estrategias de paralelización
            display_factory: Factory para componentes de visualización
            metrics_collector: Collector de métricas
            export_handler: Handler de exportación
            config: Configuración del sistema
            runtime_metrics: Métricas de runtime
        """
        self._config = config
        self._runtime_metrics = runtime_metrics
        self._strategy_factory = strategy_factory
        self._metrics_collector = metrics_collector
        self._export_handler = export_handler
        self._logger = structlog.get_logger(__name__)
        
        # Crear componentes de display
        app_components = display_factory.create_components()
        self._display_renderer = app_components['display']['renderer']
        self._animation_controller = app_components['display']['animation_controller']
        
        # Selector inteligente de estrategias
        self._strategy_selector = StrategySelector(strategy_factory)
        
        # Tracker de animaciones
        self._animation_tracker = WorkerAnimationTracker(self._animation_controller)
    
    def execute_complete_pipeline(self) -> PipelineResult:
        """
        Ejecuta el pipeline completo de suma paralela.
        
        "Functional composition" - cada paso es una función pura que se compone
        con las demás para crear el flujo completo.
        
        Returns:
            Resultado completo del pipeline
        """
        pipeline_start = time.perf_counter()
        
        self._logger.info("pipeline_execution_started", 
                         array_size=self._config.array_size,
                         workers=self._runtime_metrics.workers_used)
        
        # Pipeline funcional usando composición
        result = self._compose_pipeline_steps()(None)
        
        pipeline_duration = time.perf_counter() - pipeline_start
        
        self._logger.info("pipeline_execution_completed",
                         duration=pipeline_duration,
                         speedup=result['execution_metrics'].speedup_factor if result.get('execution_metrics') else 0.0,
                         efficiency=result['execution_metrics'].efficiency_percent if result.get('execution_metrics') else 0.0)
        
        return PipelineResult(
            serial_result=result['serial_result'],
            parallel_result=result['parallel_result'], 
            execution_metrics=result['execution_metrics'],
            verification_passed=result['verification_passed'],
            verification_message=result['verification_message'],
            pipeline_duration=pipeline_duration
        )
    
    def _compose_pipeline_steps(self) -> Callable:
        """
        Compone todos los pasos del pipeline en una función única.
        
        "Functional composition is elegant" - cada paso se compone con el siguiente
        creando un flujo de datos claro y predecible.
        
        Returns:
            Función compuesta que ejecuta todo el pipeline
        """
        steps = [
            self._step_initialize_display,
            self._step_generate_arrays,
            self._step_show_initial_arrays,
            self._step_execute_serial_baseline,
            self._step_execute_parallel_processing,
            self._step_collect_final_metrics,
            self._step_verify_results,
            self._step_display_results,
            self._step_export_results
        ]
        
        # Componer funciones usando reduce
        return reduce(lambda f, g: lambda x: g(f(x)), steps, lambda x: {})
    
    def _step_initialize_display(self, context: Dict) -> Dict:
        """
        Paso 1: Inicializar display y mostrar información del sistema.
        
        Args:
            context: Contexto del pipeline
            
        Returns:
            Contexto actualizado
        """
        self._display_renderer.clear_screen()
        self._display_renderer.print_header("🚀 SISTEMA DE SUMA PARALELA DE ARREGLOS")
        
        # Mostrar configuración del sistema
        system_info = {
            "Tamaño de Arreglos": f"{self._config.array_size:,} elementos",
            "Workers Configurados": f"{self._runtime_metrics.workers_used} workers",
            "CPUs Disponibles": f"{self._runtime_metrics.cpu_count} cores",
            "Utilización de CPU": f"{(self._runtime_metrics.workers_used/self._runtime_metrics.cpu_count*100):.1f}%",
            "Tamaño de Chunk": f"~{self._config.chunk_size:,} elementos por worker"
        }
        
        self._display_renderer.show_summary("🖥️ Configuración del Sistema", system_info)
        
        context['display_initialized'] = True
        return context
    
    def _step_generate_arrays(self, context: Dict) -> Dict:
        """
        Paso 2: Generar arreglos de datos para la demostración.
        
        Args:
            context: Contexto del pipeline
            
        Returns:
            Contexto con arreglos generados
        """
        self._display_renderer.print_section("📊 Generación de Datos")
        
        # Generar arreglos con descripción educativa
        array_a, array_b, description = create_demo_arrays_with_description()
        
        # Mostrar descripción de los datos
        self._display_renderer.show_summary("📋 Descripción de Datos", {"Configuración": description})
        
        context.update({
            'array_a': array_a,
            'array_b': array_b,
            'data_description': description
        })
        
        return context
    
    def _step_show_initial_arrays(self, context: Dict) -> Dict:
        """
        Paso 3: Mostrar arreglos iniciales en formato visual.
        
        Args:
            context: Contexto del pipeline
            
        Returns:
            Contexto actualizado
        """
        self._display_renderer.print_section("🔢 Arreglos de Entrada")
        
        # Convertir a listas para visualización (primeros y últimos elementos)
        array_a_list = context['array_a'].tolist()
        array_b_list = context['array_b'].tolist()
        
        self._display_renderer.render_arrays(array_a_list, array_b_list)
        self._display_renderer.pause_for_input("\nPresiona Enter para ejecutar suma serial...")
        
        context['arrays_displayed'] = True
        return context
    
    def _step_execute_serial_baseline(self, context: Dict) -> Dict:
        """
        Paso 4: Ejecutar suma serial para establecer baseline.
        
        Args:
            context: Contexto del pipeline
            
        Returns:
            Contexto con resultado serial
        """
        self._display_renderer.print_section("⚡ Ejecución Serial (Baseline)")
        
        # Crear estrategia serial
        serial_strategy = self._strategy_factory.create_strategy("serial")
        
        # Ejecutar suma serial con medición de tiempo
        self._metrics_collector.start_collection("serial_execution")
        
        start_time = time.perf_counter()
        serial_result = serial_strategy.execute_parallel_sum(
            context['array_a'], 
            context['array_b']
        )
        end_time = time.perf_counter()
        
        # Mostrar resultado serial
        serial_info = {
            "Tiempo de Ejecución": f"{serial_result.execution_time:.4f} segundos",
            "Elementos Procesados": f"{len(context['array_a']):,}",
            "Throughput": f"{len(context['array_a'])/serial_result.execution_time:,.0f} elementos/segundo",
            "Workers Utilizados": "1 (serial)"
        }
        
        self._display_renderer.show_summary("📈 Resultado Serial", serial_info)
        self._display_renderer.pause_for_input("\nPresiona Enter para ejecutar suma paralela...")
        
        context['serial_result'] = serial_result
        return context
    
    def _step_execute_parallel_processing(self, context: Dict) -> Dict:
        """
        Paso 5: Ejecutar procesamiento paralelo con visualización en tiempo real.
        
        Args:
            context: Contexto del pipeline
            
        Returns:
            Contexto con resultado paralelo
        """
        self._display_renderer.print_section("🚀 Ejecución Paralela")
        
        # Seleccionar mejor estrategia para este tamaño de array
        parallel_strategy = self._strategy_selector.select_best_strategy(
            array_size=len(context['array_a']),
            cpu_intensive=True,
            memory_constrained=False
        )
        
        # Callback para progreso de workers con animación  
        # Nota: ProcessPool no puede serializar callbacks locales, usar None para ProcessPool
        strategy_type = type(parallel_strategy).__name__
        progress_callback = None if "Process" in strategy_type else (
            lambda worker_progress: self._animation_tracker.update_worker(worker_progress)
        )
        
        # Iniciar animación
        with self._animation_controller.animation_context():
            # Ejecutar suma paralela
            parallel_result = parallel_strategy.execute_parallel_sum(
                context['array_a'],
                context['array_b'], 
                progress_callback=progress_callback
            )
        
        # Animar finalización
        self._animation_controller.animate_completion(
            self._animation_tracker.get_current_states()
        )
        
        # Mostrar resultado paralelo
        parallel_info = {
            "Tiempo de Ejecución": f"{parallel_result.execution_time:.4f} segundos",
            "Workers Utilizados": f"{parallel_result.workers_used}",
            "Chunks Procesados": f"{parallel_result.chunks_processed}",
            "Throughput": f"{len(context['array_a'])/parallel_result.execution_time:,.0f} elementos/segundo",
            "Uso de Memoria": f"{parallel_result.memory_usage_mb:.1f} MB",
            "Estrategia": parallel_result.operation_type
        }
        
        self._display_renderer.show_summary("📈 Resultado Paralelo", parallel_info)
        
        # Registrar rendimiento para futuras decisiones
        self._strategy_selector.record_performance(
            parallel_result.operation_type,
            parallel_result.execution_time
        )
        
        context['parallel_result'] = parallel_result
        context['parallel_strategy'] = parallel_strategy
        return context
    
    def _step_collect_final_metrics(self, context: Dict) -> Dict:
        """
        Paso 6: Recopilar y calcular métricas finales.
        
        Args:
            context: Contexto del pipeline
            
        Returns:
            Contexto con métricas finales
        """
        # Finalizar recolección de métricas
        execution_metrics = self._metrics_collector.finish_collection()
        
        # Actualizar métricas con datos reales
        serial_time = context['serial_result'].execution_time
        parallel_time = context['parallel_result'].execution_time
        
        # Crear métricas actualizadas con datos precisos
        from src.protocols.parallel_protocol import ExecutionMetrics
        from datetime import datetime
        
        final_metrics = ExecutionMetrics(
            serial_time=serial_time,
            parallel_time=parallel_time,
            speedup_factor=serial_time / parallel_time,
            efficiency_percent=(serial_time / parallel_time) / self._runtime_metrics.workers_used * 100,
            workers_performance=self._animation_tracker.get_current_states(),
            memory_peak_mb=context['parallel_result'].memory_usage_mb,
            cpu_peak_percent=context['parallel_result'].cpu_usage_percent,
            timestamp=datetime.now()
        )
        
        context['execution_metrics'] = final_metrics
        return context
    
    def _step_verify_results(self, context: Dict) -> Dict:
        """
        Paso 7: Verificar correctitud de resultados paralelos vs seriales.
        
        Args:
            context: Contexto del pipeline
            
        Returns:
            Contexto con verificación
        """
        # Verificar que ambos resultados sean idénticos
        verification_passed, verification_message = verify_parallel_result(
            context['serial_result'].result_array,
            context['parallel_result'].result_array
        )
        
        context.update({
            'verification_passed': verification_passed,
            'verification_message': verification_message
        })
        
        return context
    
    def _step_display_results(self, context: Dict) -> Dict:
        """
        Paso 8: Mostrar resultados finales y comparación.
        
        Args:
            context: Contexto del pipeline
            
        Returns:
            Contexto actualizado
        """
        self._display_renderer.print_section("📊 Resultados y Análisis")
        
        # Mostrar verificación
        verification_style = "✅ CORRECTO" if context['verification_passed'] else "❌ ERROR"
        verification_info = {
            "Verificación": verification_style,
            "Detalle": context['verification_message']
        }
        self._display_renderer.show_summary("🔍 Verificación de Correctitud", verification_info)
        
        # Mostrar comparación serial vs paralelo
        self._display_renderer.render_comparison(
            context['serial_result'],
            context['parallel_result']
        )
        
        # Mostrar métricas detalladas
        self._display_renderer.render_metrics(context['execution_metrics'])
        
        # Mostrar arreglos finales (muestra)
        result_array = context['parallel_result'].result_array.tolist()
        array_a_list = context['array_a'].tolist()
        array_b_list = context['array_b'].tolist()
        
        self._display_renderer.print_section("🎯 Resultado Final")
        self._display_renderer.render_arrays(array_a_list, array_b_list, result_array)
        
        context['results_displayed'] = True
        return context
    
    def _step_export_results(self, context: Dict) -> Dict:
        """
        Paso 9: Exportar resultados a archivos para análisis posterior.
        
        Args:
            context: Contexto del pipeline
            
        Returns:
            Contexto con información de exportación
        """
        self._display_renderer.print_section("💾 Exportación de Resultados")
        
        try:
            # Exportar métricas completas
            exported_files = self._export_handler.export_execution_results(
                context['execution_metrics']
            )
            
            # Exportar comparación detallada
            comparison_files = self._export_handler.export_comparison_report(
                context['execution_metrics'],  # Serial metrics simulated
                context['execution_metrics']   # Parallel metrics actual
            )
            
            # Combinar archivos exportados
            all_exported_files = {**exported_files, **comparison_files}
            
            # Mostrar información de archivos exportados
            export_info = {}
            for format_type, file_path in all_exported_files.items():
                export_info[f"Archivo {format_type.upper()}"] = str(file_path)
            
            self._display_renderer.show_summary("📁 Archivos Exportados", export_info)
            
            context.update({
                'exported_files': all_exported_files,
                'export_successful': True
            })
            
        except Exception as e:
            self._logger.error("export_failed", error=str(e))
            self._display_renderer.show_summary("❌ Error en Exportación", {"Error": str(e)})
            context.update({
                'exported_files': {},
                'export_successful': False
            })
        
        return context
    
    def create_progress_callback(self) -> Callable[[WorkerProgress], None]:
        """
        Crea callback funcional para progreso de workers.
        
        "Higher-order functions are powerful" - retorna función configurada
        con el contexto necesario.
        
        Returns:
            Función callback configurada
        """
        def progress_callback(worker_progress: WorkerProgress) -> None:
            """Callback que actualiza visualización de progreso."""
            self._animation_tracker.update_worker(worker_progress)
            
            # Log structured para debugging
            self._logger.debug(
                "worker_progress_update",
                worker_id=worker_progress.worker_id,
                progress=worker_progress.progress_percent,
                completed=worker_progress.is_completed
            )
        
        return progress_callback
    
    def get_performance_summary(self) -> Dict[str, Any]:
        """
        Obtiene resumen de rendimiento del selector de estrategias.
        
        Returns:
            Diccionario con resumen de rendimiento
        """
        return {
            'strategy_performance': self._strategy_selector.get_performance_report(),
            'runtime_config': {
                'array_size': self._config.array_size,
                'workers_used': self._runtime_metrics.workers_used,
                'cpu_count': self._runtime_metrics.cpu_count,
                'chunk_size': self._config.chunk_size
            }
        }