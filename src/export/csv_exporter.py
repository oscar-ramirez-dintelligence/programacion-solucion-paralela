"""
Exportador de métricas en formato CSV.

Proporciona exportación tabular de métricas para análisis en Excel u otras herramientas.
"""
import csv
from pathlib import Path
from typing import Dict, Any, Optional, List
from datetime import datetime

from src.config import SystemConfig
from src.protocols.parallel_protocol import ExecutionMetrics, WorkerProgress


class CsvMetricsExporter:
    """
    Exportador de métricas en formato CSV.
    
    "Tabular data is accessible" - formato CSV permite análisis
    en Excel, R, Python pandas, etc.
    """
    
    def __init__(self, config: SystemConfig):
        """
        Inicializa exportador CSV.
        
        Args:
            config: Configuración del sistema
        """
        self._config = config
        self._output_dir = Path(config.output_directory)
        self._ensure_output_directory()
    
    def export_to_file(self, data: Dict[str, Any], file_path: Path) -> bool:
        """
        Exporta datos a archivo CSV.
        
        Args:
            data: Datos a exportar (debe tener estructura tabular)
            file_path: Ruta del archivo destino
            
        Returns:
            True si la exportación fue exitosa
        """
        try:
            # Crear directorio si no existe
            file_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Determinar tipo de datos y exportar apropiadamente
            if 'workers_data' in data:
                return self._export_workers_csv(data['workers_data'], file_path)
            elif 'metrics_summary' in data:
                return self._export_metrics_summary_csv(data['metrics_summary'], file_path)
            elif 'comparison_data' in data:
                return self._export_comparison_csv(data['comparison_data'], file_path)
            else:
                # Exportación genérica para estructura plana
                return self._export_generic_csv(data, file_path)
                
        except Exception as e:
            print(f"Error exportando a CSV: {e}")
            return False
    
    def get_file_extension(self) -> str:
        """Retorna extensión de archivo para CSV."""
        return '.csv'
    
    def validate_data(self, data: Dict[str, Any]) -> bool:
        """
        Valida que los datos sean adecuados para formato CSV.
        
        Args:
            data: Datos a validar
            
        Returns:
            True si los datos son válidos para CSV
        """
        # CSV requiere estructura tabular - verificar que tengamos datos estructurados
        required_structures = ['workers_data', 'metrics_summary', 'comparison_data']
        return any(key in data for key in required_structures) or self._is_flat_structure(data)
    
    def export_workers_performance(self, workers: List[WorkerProgress], filename: Optional[str] = None) -> Path:
        """
        Exporta rendimiento de workers a CSV.
        
        Args:
            workers: Lista de progreso de workers
            filename: Nombre de archivo opcional
            
        Returns:
            Ruta del archivo generado
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"workers_performance_{timestamp}.csv"
        
        file_path = self._output_dir / filename
        
        # Preparar datos tabulares de workers
        workers_data = []
        for worker in workers:
            workers_data.append({
                'worker_id': worker.worker_id,
                'start_index': worker.start_index,
                'end_index': worker.end_index,
                'elements_processed': worker.elements_processed,
                'total_elements': worker.total_elements,
                'progress_percent': worker.progress_percent,
                'is_completed': worker.is_completed,
                'processing_time': worker.processing_time if worker.processing_time else 0.0,
                'throughput': worker.elements_processed / worker.processing_time if worker.processing_time and worker.processing_time > 0 else 0.0,
                'chunk_size': worker.end_index - worker.start_index
            })
        
        self._write_csv_file(workers_data, file_path, self._get_workers_headers())
        return file_path
    
    def export_metrics_summary(self, metrics: ExecutionMetrics, filename: Optional[str] = None) -> Path:
        """
        Exporta resumen de métricas a CSV.
        
        Args:
            metrics: Métricas de ejecución
            filename: Nombre de archivo opcional
            
        Returns:
            Ruta del archivo generado
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"metrics_summary_{timestamp}.csv"
        
        file_path = self._output_dir / filename
        
        # Preparar resumen de métricas
        summary_data = [{
            'timestamp': metrics.timestamp.isoformat(),
            'array_size': self._config.array_size,
            'workers_used': len(metrics.workers_performance),
            'serial_time': metrics.serial_time,
            'parallel_time': metrics.parallel_time,
            'speedup_factor': metrics.speedup_factor,
            'efficiency_percent': metrics.efficiency_percent,
            'memory_peak_mb': metrics.memory_peak_mb,
            'cpu_peak_percent': metrics.cpu_peak_percent,
            'theoretical_speedup': self._calculate_theoretical_speedup(len(metrics.workers_performance)),
            'actual_vs_theoretical': metrics.speedup_factor / self._calculate_theoretical_speedup(len(metrics.workers_performance)),
            'parallel_overhead': (len(metrics.workers_performance) - metrics.speedup_factor) / len(metrics.workers_performance) * 100,
            'throughput_serial': self._config.array_size / metrics.serial_time,
            'throughput_parallel': self._config.array_size / metrics.parallel_time,
            'throughput_improvement': ((self._config.array_size / metrics.parallel_time) / (self._config.array_size / metrics.serial_time) - 1) * 100
        }]
        
        self._write_csv_file(summary_data, file_path, self._get_metrics_summary_headers())
        return file_path
    
    def export_comparison_analysis(
        self,
        serial_metrics: ExecutionMetrics,
        parallel_metrics: ExecutionMetrics,
        filename: Optional[str] = None
    ) -> Path:
        """
        Exporta análisis de comparación a CSV.
        
        Args:
            serial_metrics: Métricas seriales
            parallel_metrics: Métricas paralelas
            filename: Nombre de archivo opcional
            
        Returns:
            Ruta del archivo generado
        """
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"comparison_analysis_{timestamp}.csv"
        
        file_path = self._output_dir / filename
        
        # Preparar datos de comparación
        comparison_data = [
            {
                'execution_type': 'Serial',
                'execution_time': serial_metrics.serial_time,
                'workers_used': 1,
                'memory_usage': serial_metrics.memory_peak_mb,
                'cpu_usage': serial_metrics.cpu_peak_percent,
                'throughput': self._config.array_size / serial_metrics.serial_time,
                'efficiency': 100.0,
                'speedup': 1.0
            },
            {
                'execution_type': 'Parallel',
                'execution_time': parallel_metrics.parallel_time,
                'workers_used': len(parallel_metrics.workers_performance),
                'memory_usage': parallel_metrics.memory_peak_mb,
                'cpu_usage': parallel_metrics.cpu_peak_percent,
                'throughput': self._config.array_size / parallel_metrics.parallel_time,
                'efficiency': parallel_metrics.efficiency_percent,
                'speedup': parallel_metrics.speedup_factor
            }
        ]
        
        # Añadir fila de comparación/mejora
        comparison_data.append({
            'execution_type': 'Improvement',
            'execution_time': serial_metrics.serial_time - parallel_metrics.parallel_time,
            'workers_used': len(parallel_metrics.workers_performance) - 1,
            'memory_usage': parallel_metrics.memory_peak_mb - serial_metrics.memory_peak_mb,
            'cpu_usage': parallel_metrics.cpu_peak_percent - serial_metrics.cpu_peak_percent,
            'throughput': (self._config.array_size / parallel_metrics.parallel_time) - (self._config.array_size / serial_metrics.serial_time),
            'efficiency': parallel_metrics.efficiency_percent - 100.0,
            'speedup': parallel_metrics.speedup_factor - 1.0
        })
        
        self._write_csv_file(comparison_data, file_path, self._get_comparison_headers())
        return file_path
    
    def _write_csv_file(self, data: List[Dict[str, Any]], file_path: Path, headers: List[str]) -> None:
        """
        Escribe datos a archivo CSV.
        
        Args:
            data: Datos a escribir
            file_path: Ruta del archivo
            headers: Headers de las columnas
        """
        with open(file_path, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.DictWriter(csvfile, fieldnames=headers)
            writer.writeheader()
            writer.writerows(data)
    
    def _export_workers_csv(self, workers_data: List[Dict[str, Any]], file_path: Path) -> bool:
        """Exporta datos de workers específicamente."""
        headers = self._get_workers_headers()
        self._write_csv_file(workers_data, file_path, headers)
        return True
    
    def _export_metrics_summary_csv(self, metrics_data: Dict[str, Any], file_path: Path) -> bool:
        """Exporta resumen de métricas específicamente."""
        # Convertir dict a lista para CSV
        data_list = [metrics_data] if isinstance(metrics_data, dict) else [metrics_data]
        headers = list(data_list[0].keys()) if data_list else []
        self._write_csv_file(data_list, file_path, headers)
        return True
    
    def _export_comparison_csv(self, comparison_data: List[Dict[str, Any]], file_path: Path) -> bool:
        """Exporta datos de comparación específicamente."""
        headers = self._get_comparison_headers()
        self._write_csv_file(comparison_data, file_path, headers)
        return True
    
    def _export_generic_csv(self, data: Dict[str, Any], file_path: Path) -> bool:
        """Exporta estructura genérica como CSV."""
        # Convertir estructura plana a fila CSV
        data_list = [data]
        headers = list(data.keys())
        self._write_csv_file(data_list, file_path, headers)
        return True
    
    def _get_workers_headers(self) -> List[str]:
        """Headers para datos de workers."""
        return [
            'worker_id', 'start_index', 'end_index', 'elements_processed',
            'total_elements', 'progress_percent', 'is_completed',
            'processing_time', 'throughput', 'chunk_size'
        ]
    
    def _get_metrics_summary_headers(self) -> List[str]:
        """Headers para resumen de métricas."""
        return [
            'timestamp', 'array_size', 'workers_used', 'serial_time',
            'parallel_time', 'speedup_factor', 'efficiency_percent',
            'memory_peak_mb', 'cpu_peak_percent', 'theoretical_speedup',
            'actual_vs_theoretical', 'parallel_overhead', 'throughput_serial',
            'throughput_parallel', 'throughput_improvement'
        ]
    
    def _get_comparison_headers(self) -> List[str]:
        """Headers para datos de comparación."""
        return [
            'execution_type', 'execution_time', 'workers_used',
            'memory_usage', 'cpu_usage', 'throughput', 'efficiency', 'speedup'
        ]
    
    def _calculate_theoretical_speedup(self, workers_count: int, parallel_fraction: float = 0.95) -> float:
        """
        Calcula speedup teórico según Ley de Amdahl.
        
        Args:
            workers_count: Número de workers
            parallel_fraction: Fracción paralelizable
            
        Returns:
            Speedup teórico
        """
        return 1 / ((1 - parallel_fraction) + (parallel_fraction / workers_count))
    
    def _is_flat_structure(self, data: Dict[str, Any]) -> bool:
        """
        Verifica si la estructura de datos es plana (sin anidación compleja).
        
        Args:
            data: Datos a verificar
            
        Returns:
            True si la estructura es plana
        """
        for value in data.values():
            if isinstance(value, (dict, list)) and len(str(value)) > 100:
                return False
        return True
    
    def _ensure_output_directory(self) -> None:
        """Asegura que el directorio de salida exista."""
        self._output_dir.mkdir(parents=True, exist_ok=True)