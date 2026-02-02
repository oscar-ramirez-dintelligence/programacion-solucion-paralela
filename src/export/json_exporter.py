"""
Exportadores de métricas en formato JSON.

Implementa exportación estructurada de métricas y resultados usando JSON
siguiendo principios funcionales y patrones de diseño limpios.
"""
import json
import os
from pathlib import Path
from typing import Dict, Any, Optional, List
from datetime import datetime
from dataclasses import asdict
import numpy as np

from src.config import SystemConfig
from src.protocols.parallel_protocol import ExecutionMetrics, WorkerProgress, ArrayOperationResult


class JsonMetricsExporter:
    """
    Exportador de métricas en formato JSON.
    
    "Simple is better than complex" - exportación directa a JSON
    con serialización automática de estructuras complejas.
    """
    
    def __init__(self, config: SystemConfig):
        """
        Inicializa exportador con configuración.
        
        Args:
            config: Configuración del sistema
        """
        self._config = config
        self._output_dir = Path(config.output_directory)
        self._ensure_output_directory()
    
    def export_to_file(self, data: Dict[str, Any], file_path: Path) -> bool:
        """
        Exporta datos a archivo JSON.
        
        Args:
            data: Datos a exportar
            file_path: Ruta del archivo destino
            
        Returns:
            True si la exportación fue exitosa
        """
        try:
            # Preparar datos para serialización JSON
            serializable_data = self._prepare_for_json_serialization(data)
            
            # Crear directorio si no existe
            file_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Escribir archivo JSON con formato bonito
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(serializable_data, f, indent=2, ensure_ascii=False)
            
            return True
            
        except Exception as e:
            print(f"Error exportando a JSON: {e}")
            return False
    
    def get_file_extension(self) -> str:
        """Retorna extensión de archivo para JSON."""
        return '.json'
    
    def validate_data(self, data: Dict[str, Any]) -> bool:
        """
        Valida que los datos sean serializables a JSON.
        
        Args:
            data: Datos a validar
            
        Returns:
            True si los datos son válidos
        """
        try:
            # Intentar serialización de prueba
            json.dumps(self._prepare_for_json_serialization(data))
            return True
        except (TypeError, ValueError):
            return False
    
    def export_execution_metrics(self, metrics: ExecutionMetrics, filename: Optional[str] = None) -> Path:
        """
        Exporta métricas de ejecución a archivo JSON.
        
        Args:
            metrics: Métricas a exportar
            filename: Nombre de archivo opcional
            
        Returns:
            Ruta del archivo generado
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"execution_metrics_{timestamp}.json"
        
        file_path = self._output_dir / filename
        
        # Convertir métricas a diccionario serializable
        metrics_data = {
            "execution_metadata": {
                "timestamp": metrics.timestamp.isoformat(),
                "export_time": datetime.now().isoformat(),
                "configuration": {
                    "array_size": self._config.array_size,
                    "max_workers": self._config.max_workers,
                    "chunk_size": self._config.chunk_size
                }
            },
            "performance_metrics": {
                "serial_time": metrics.serial_time,
                "parallel_time": metrics.parallel_time,
                "speedup_factor": metrics.speedup_factor,
                "efficiency_percent": metrics.efficiency_percent
            },
            "system_metrics": {
                "memory_peak_mb": metrics.memory_peak_mb,
                "cpu_peak_percent": metrics.cpu_peak_percent
            },
            "workers_performance": [
                self._serialize_worker_progress(worker)
                for worker in metrics.workers_performance
            ],
            "analysis": {
                "theoretical_speedup": self._calculate_theoretical_metrics(metrics),
                "performance_classification": self._classify_performance(metrics)
            }
        }
        
        self.export_to_file(metrics_data, file_path)
        return file_path
    
    def export_comparison_data(
        self,
        serial_metrics: ExecutionMetrics,
        parallel_metrics: ExecutionMetrics,
        filename: Optional[str] = None
    ) -> Path:
        """
        Exporta datos de comparación entre ejecuciones.
        
        Args:
            serial_metrics: Métricas de ejecución serial
            parallel_metrics: Métricas de ejecución paralela
            filename: Nombre de archivo opcional
            
        Returns:
            Ruta del archivo generado
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"comparison_analysis_{timestamp}.json"
        
        file_path = self._output_dir / filename
        
        comparison_data = {
            "comparison_metadata": {
                "analysis_time": datetime.now().isoformat(),
                "configuration": {
                    "array_size": self._config.array_size,
                    "workers_used": len(parallel_metrics.workers_performance)
                }
            },
            "serial_execution": {
                "time": serial_metrics.serial_time,
                "throughput": self._config.array_size / serial_metrics.serial_time,
                "memory_usage": serial_metrics.memory_peak_mb
            },
            "parallel_execution": {
                "time": parallel_metrics.parallel_time,
                "throughput": self._config.array_size / parallel_metrics.parallel_time,
                "memory_usage": parallel_metrics.memory_peak_mb,
                "workers_count": len(parallel_metrics.workers_performance)
            },
            "performance_comparison": {
                "speedup_factor": parallel_metrics.speedup_factor,
                "efficiency_percent": parallel_metrics.efficiency_percent,
                "throughput_improvement": (
                    (self._config.array_size / parallel_metrics.parallel_time) /
                    (self._config.array_size / serial_metrics.serial_time) - 1
                ) * 100,
                "memory_overhead": parallel_metrics.memory_peak_mb - serial_metrics.memory_peak_mb
            },
            "detailed_analysis": {
                "load_balance_analysis": self._analyze_load_balance(parallel_metrics.workers_performance),
                "scalability_metrics": self._calculate_scalability_metrics(parallel_metrics),
                "recommendations": self._generate_recommendations(parallel_metrics)
            }
        }
        
        self.export_to_file(comparison_data, file_path)
        return file_path
    
    def _prepare_for_json_serialization(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Prepara datos para serialización JSON convirtiendo tipos no serializables.
        
        Args:
            data: Datos originales
            
        Returns:
            Datos preparados para JSON
        """
        def convert_value(value):
            """Convierte valores individuales a tipos serializables."""
            if isinstance(value, np.ndarray):
                return value.tolist()
            elif isinstance(value, np.integer):
                return int(value)
            elif isinstance(value, np.floating):
                return float(value)
            elif isinstance(value, datetime):
                return value.isoformat()
            elif isinstance(value, Path):
                return str(value)
            elif hasattr(value, '__dict__'):
                # Para dataclasses y objetos con __dict__
                return {k: convert_value(v) for k, v in asdict(value).items() if hasattr(value, '__dataclass_fields__')} if hasattr(value, '__dataclass_fields__') else {k: convert_value(v) for k, v in value.__dict__.items()}
            elif isinstance(value, dict):
                return {k: convert_value(v) for k, v in value.items()}
            elif isinstance(value, (list, tuple)):
                return [convert_value(item) for item in value]
            else:
                return value
        
        return convert_value(data)
    
    def _serialize_worker_progress(self, worker: WorkerProgress) -> Dict[str, Any]:
        """
        Serializa progreso de worker para JSON.
        
        Args:
            worker: Progreso del worker
            
        Returns:
            Diccionario serializable
        """
        return {
            "worker_id": worker.worker_id,
            "range": {
                "start_index": worker.start_index,
                "end_index": worker.end_index
            },
            "elements": {
                "processed": worker.elements_processed,
                "total": worker.total_elements
            },
            "progress": {
                "percent": worker.progress_percent,
                "completed": worker.is_completed
            },
            "performance": {
                "processing_time": worker.processing_time,
                "throughput": worker.elements_processed / worker.processing_time if worker.processing_time else None
            }
        }
    
    def _calculate_theoretical_metrics(self, metrics: ExecutionMetrics) -> Dict[str, float]:
        """
        Calcula métricas teóricas según Ley de Amdahl.
        
        Args:
            metrics: Métricas de ejecución
            
        Returns:
            Métricas teóricas calculadas
        """
        workers_count = len(metrics.workers_performance)
        
        # Asumir 95% paralelizable para operaciones de suma
        parallel_fraction = 0.95
        
        # Speedup teórico según Amdahl
        theoretical_speedup = 1 / ((1 - parallel_fraction) + (parallel_fraction / workers_count))
        
        # Eficiencia teórica
        theoretical_efficiency = (theoretical_speedup / workers_count) * 100
        
        return {
            "theoretical_speedup": theoretical_speedup,
            "theoretical_efficiency": theoretical_efficiency,
            "parallel_fraction_assumed": parallel_fraction,
            "actual_vs_theoretical_ratio": metrics.speedup_factor / theoretical_speedup
        }
    
    def _classify_performance(self, metrics: ExecutionMetrics) -> Dict[str, Any]:
        """
        Clasifica el rendimiento en categorías.
        
        Args:
            metrics: Métricas de ejecución
            
        Returns:
            Clasificación de rendimiento
        """
        speedup = metrics.speedup_factor
        efficiency = metrics.efficiency_percent
        workers_count = len(metrics.workers_performance)
        
        # Clasificación de speedup
        if speedup >= workers_count * 0.8:
            speedup_class = "Excelente"
        elif speedup >= workers_count * 0.5:
            speedup_class = "Bueno"
        elif speedup >= workers_count * 0.3:
            speedup_class = "Moderado"
        else:
            speedup_class = "Limitado"
        
        # Clasificación de eficiencia
        if efficiency >= 80:
            efficiency_class = "Alta"
        elif efficiency >= 50:
            efficiency_class = "Moderada"
        else:
            efficiency_class = "Baja"
        
        return {
            "speedup_classification": speedup_class,
            "efficiency_classification": efficiency_class,
            "overall_rating": self._calculate_overall_rating(speedup_class, efficiency_class),
            "performance_score": min(100, (speedup / workers_count) * 100)
        }
    
    def _calculate_overall_rating(self, speedup_class: str, efficiency_class: str) -> str:
        """Calcula rating general basado en clasificaciones individuales."""
        ratings = {
            ("Excelente", "Alta"): "Óptimo",
            ("Excelente", "Moderada"): "Muy Bueno",
            ("Bueno", "Alta"): "Muy Bueno",
            ("Bueno", "Moderada"): "Bueno",
            ("Moderado", "Alta"): "Bueno",
            ("Moderado", "Moderada"): "Aceptable",
        }
        
        return ratings.get((speedup_class, efficiency_class), "Necesita Optimización")
    
    def _analyze_load_balance(self, workers: List[WorkerProgress]) -> Dict[str, float]:
        """
        Analiza balance de carga entre workers.
        
        Args:
            workers: Lista de workers
            
        Returns:
            Análisis de balance de carga
        """
        if not workers:
            return {"balance_score": 0.0}
        
        completed_workers = [w for w in workers if w.is_completed and w.processing_time]
        
        if not completed_workers:
            return {"balance_score": 0.0}
        
        times = [w.processing_time for w in completed_workers]
        min_time = min(times)
        max_time = max(times)
        avg_time = sum(times) / len(times)
        
        # Score de balance (0-1, donde 1 es perfecto)
        balance_score = min_time / max_time if max_time > 0 else 1.0
        
        # Coeficiente de variación
        variance = sum((t - avg_time) ** 2 for t in times) / len(times)
        std_dev = variance ** 0.5
        coefficient_of_variation = std_dev / avg_time if avg_time > 0 else 0.0
        
        return {
            "balance_score": balance_score,
            "coefficient_of_variation": coefficient_of_variation,
            "min_time": min_time,
            "max_time": max_time,
            "avg_time": avg_time,
            "time_spread_percent": ((max_time - min_time) / avg_time * 100) if avg_time > 0 else 0.0
        }
    
    def _calculate_scalability_metrics(self, metrics: ExecutionMetrics) -> Dict[str, float]:
        """
        Calcula métricas de escalabilidad.
        
        Args:
            metrics: Métricas de ejecución
            
        Returns:
            Métricas de escalabilidad
        """
        workers_count = len(metrics.workers_performance)
        
        return {
            "scalability_factor": metrics.speedup_factor / workers_count,
            "parallel_efficiency": metrics.efficiency_percent / 100,
            "serial_fraction_estimated": (1 - (1 / metrics.speedup_factor)) * (workers_count / (workers_count - 1)) if workers_count > 1 else 0.0,
            "overhead_factor": (workers_count - metrics.speedup_factor) / workers_count
        }
    
    def _generate_recommendations(self, metrics: ExecutionMetrics) -> List[str]:
        """
        Genera recomendaciones basadas en métricas.
        
        Args:
            metrics: Métricas de ejecución
            
        Returns:
            Lista de recomendaciones
        """
        recommendations = []
        
        speedup = metrics.speedup_factor
        efficiency = metrics.efficiency_percent
        workers_count = len(metrics.workers_performance)
        
        # Recomendaciones basadas en eficiencia
        if efficiency < 50:
            recommendations.append("Considerar reducir el número de workers para mejorar eficiencia")
        elif efficiency > 90:
            recommendations.append("Excelente eficiencia - configuración óptima")
        
        # Recomendaciones basadas en speedup
        if speedup < workers_count * 0.3:
            recommendations.append("El overhead de paralelización es alto - considerar arrays más grandes")
        elif speedup >= workers_count * 0.8:
            recommendations.append("Speedup excelente - paralelización muy efectiva")
        
        # Recomendaciones basadas en balance de carga
        load_balance = self._analyze_load_balance(metrics.workers_performance)
        if load_balance.get("balance_score", 1.0) < 0.8:
            recommendations.append("Balance de carga subóptimo - revisar distribución de chunks")
        
        if not recommendations:
            recommendations.append("Rendimiento balanceado - sin recomendaciones específicas")
        
        return recommendations
    
    def _ensure_output_directory(self) -> None:
        """Asegura que el directorio de salida exista."""
        self._output_dir.mkdir(parents=True, exist_ok=True)