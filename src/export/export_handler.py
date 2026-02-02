"""
Handler coordinador para múltiples formatos de exportación.

Implementa patrón Facade para simplificar la exportación a múltiples formatos
y coordinar diferentes exportadores especializados.
"""
from pathlib import Path
from typing import Dict, Optional, List, Any
from datetime import datetime

from src.config import SystemConfig
from src.protocols.parallel_protocol import ExecutionMetrics
from src.export.json_exporter import JsonMetricsExporter
from src.export.csv_exporter import CsvMetricsExporter


class MultiFormatExportHandler:
    """
    Handler que coordina exportación a múltiples formatos.
    
    "Facade Pattern" - simplifica la interfaz de exportación ocultando
    la complejidad de múltiples exportadores especializados.
    """
    
    def __init__(
        self,
        json_exporter: JsonMetricsExporter,
        csv_exporter: CsvMetricsExporter,
        config: SystemConfig
    ):
        """
        Inicializa handler con exportadores especializados.
        
        Args:
            json_exporter: Exportador JSON
            csv_exporter: Exportador CSV
            config: Configuración del sistema
        """
        self._json_exporter = json_exporter
        self._csv_exporter = csv_exporter
        self._config = config
        
        # Formatos soportados según configuración
        self._enabled_formats = self._determine_enabled_formats()
    
    def export_execution_results(
        self,
        metrics: ExecutionMetrics,
        output_directory: Optional[Path] = None
    ) -> Dict[str, Path]:
        """
        Exporta resultados de ejecución a múltiples formatos.
        
        Args:
            metrics: Métricas a exportar
            output_directory: Directorio de salida opcional
            
        Returns:
            Diccionario con formato -> ruta de archivo generado
        """
        exported_files = {}
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Exportar a JSON si está habilitado
        if 'json' in self._enabled_formats:
            try:
                json_filename = f"execution_results_{timestamp}.json"
                json_path = self._json_exporter.export_execution_metrics(metrics, json_filename)
                exported_files['json'] = json_path
            except Exception as e:
                print(f"Error exportando JSON: {e}")
        
        # Exportar métricas resumidas a CSV
        if 'csv' in self._enabled_formats:
            try:
                csv_summary_filename = f"metrics_summary_{timestamp}.csv"
                csv_summary_path = self._csv_exporter.export_metrics_summary(metrics, csv_summary_filename)
                exported_files['csv_summary'] = csv_summary_path
                
                # Exportar detalles de workers a CSV
                workers_filename = f"workers_performance_{timestamp}.csv"
                workers_path = self._csv_exporter.export_workers_performance(
                    metrics.workers_performance, 
                    workers_filename
                )
                exported_files['csv_workers'] = workers_path
                
            except Exception as e:
                print(f"Error exportando CSV: {e}")
        
        return exported_files
    
    def export_comparison_report(
        self,
        serial_metrics: ExecutionMetrics,
        parallel_metrics: ExecutionMetrics,
        output_directory: Optional[Path] = None
    ) -> Dict[str, Path]:
        """
        Exporta reporte de comparación serial vs paralelo.
        
        Args:
            serial_metrics: Métricas de ejecución serial
            parallel_metrics: Métricas de ejecución paralela
            output_directory: Directorio de salida opcional
            
        Returns:
            Archivos generados por formato
        """
        exported_files = {}
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Exportar comparación completa a JSON
        if 'json' in self._enabled_formats:
            try:
                json_filename = f"comparison_report_{timestamp}.json"
                json_path = self._json_exporter.export_comparison_data(
                    serial_metrics, 
                    parallel_metrics, 
                    json_filename
                )
                exported_files['json_comparison'] = json_path
            except Exception as e:
                print(f"Error exportando comparación JSON: {e}")
        
        # Exportar comparación tabular a CSV
        if 'csv' in self._enabled_formats:
            try:
                csv_filename = f"comparison_analysis_{timestamp}.csv"
                csv_path = self._csv_exporter.export_comparison_analysis(
                    serial_metrics, 
                    parallel_metrics, 
                    csv_filename
                )
                exported_files['csv_comparison'] = csv_path
            except Exception as e:
                print(f"Error exportando comparación CSV: {e}")
        
        return exported_files
    
    def get_supported_formats(self) -> List[str]:
        """
        Obtiene formatos soportados por este handler.
        
        Returns:
            Lista de formatos soportados
        """
        return list(self._enabled_formats)
    
    def cleanup_old_exports(self, directory: Path, max_age_days: int = 7) -> int:
        """
        Limpia exportaciones antiguas.
        
        Args:
            directory: Directorio a limpiar
            max_age_days: Edad máxima en días
            
        Returns:
            Número de archivos eliminados
        """
        if not directory.exists():
            return 0
        
        from datetime import timedelta
        import time
        
        cutoff_time = time.time() - (max_age_days * 24 * 60 * 60)
        files_removed = 0
        
        # Buscar archivos de exportación (por patrón de nombre)
        export_patterns = [
            "execution_results_*.json",
            "metrics_summary_*.csv", 
            "workers_performance_*.csv",
            "comparison_report_*.json",
            "comparison_analysis_*.csv"
        ]
        
        for pattern in export_patterns:
            for file_path in directory.glob(pattern):
                try:
                    if file_path.stat().st_mtime < cutoff_time:
                        file_path.unlink()
                        files_removed += 1
                except OSError:
                    continue  # Archivo en uso o sin permisos
        
        return files_removed
    
    def create_export_manifest(self, exported_files: Dict[str, Path]) -> Path:
        """
        Crea manifiesto de archivos exportados.
        
        Args:
            exported_files: Archivos exportados
            
        Returns:
            Ruta del archivo de manifiesto
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        manifest_path = Path(self._config.output_directory) / f"export_manifest_{timestamp}.txt"
        
        try:
            with open(manifest_path, 'w', encoding='utf-8') as f:
                f.write("MANIFIESTO DE EXPORTACIÓN\n")
                f.write("=" * 50 + "\n")
                f.write(f"Generado: {datetime.now().isoformat()}\n")
                f.write(f"Configuración: Array de {self._config.array_size:,} elementos\n")
                f.write(f"Workers: {self._config.max_workers}\n\n")
                
                f.write("ARCHIVOS EXPORTADOS:\n")
                f.write("-" * 30 + "\n")
                
                for format_type, file_path in exported_files.items():
                    file_size = file_path.stat().st_size if file_path.exists() else 0
                    f.write(f"{format_type:20}: {file_path.name} ({file_size:,} bytes)\n")
                
                f.write("\nDESCRIPCIÓN DE ARCHIVOS:\n")
                f.write("-" * 30 + "\n")
                f.write("JSON files: Datos estructurados completos con análisis detallado\n")
                f.write("CSV files: Datos tabulares para análisis en Excel/R/Python\n")
                f.write("Workers CSV: Rendimiento individual de cada worker\n")
                f.write("Summary CSV: Métricas agregadas de rendimiento\n")
                f.write("Comparison: Análisis comparativo serial vs paralelo\n")
            
            return manifest_path
            
        except Exception as e:
            print(f"Error creando manifiesto: {e}")
            return Path()
    
    def validate_export_integrity(self, exported_files: Dict[str, Path]) -> Dict[str, bool]:
        """
        Valida integridad de archivos exportados.
        
        Args:
            exported_files: Archivos a validar
            
        Returns:
            Diccionario con resultado de validación por archivo
        """
        validation_results = {}
        
        for format_type, file_path in exported_files.items():
            try:
                # Verificar que el archivo existe y tiene contenido
                if not file_path.exists():
                    validation_results[format_type] = False
                    continue
                
                file_size = file_path.stat().st_size
                if file_size == 0:
                    validation_results[format_type] = False
                    continue
                
                # Validación específica por tipo de archivo
                if file_path.suffix == '.json':
                    validation_results[format_type] = self._validate_json_file(file_path)
                elif file_path.suffix == '.csv':
                    validation_results[format_type] = self._validate_csv_file(file_path)
                else:
                    validation_results[format_type] = True  # Formato desconocido, asumir válido
                    
            except Exception as e:
                validation_results[format_type] = False
        
        return validation_results
    
    def _determine_enabled_formats(self) -> List[str]:
        """
        Determina qué formatos están habilitados según configuración.
        
        Returns:
            Lista de formatos habilitados
        """
        export_format = self._config.export_format.lower()
        
        if export_format == 'json':
            return ['json']
        elif export_format == 'csv':
            return ['csv']
        elif export_format == 'both':
            return ['json', 'csv']
        else:
            # Default a ambos si configuración no es reconocida
            return ['json', 'csv']
    
    def _validate_json_file(self, file_path: Path) -> bool:
        """Valida que un archivo JSON sea válido."""
        try:
            import json
            with open(file_path, 'r', encoding='utf-8') as f:
                json.load(f)
            return True
        except (json.JSONDecodeError, OSError):
            return False
    
    def _validate_csv_file(self, file_path: Path) -> bool:
        """Valida que un archivo CSV sea válido."""
        try:
            import csv
            with open(file_path, 'r', encoding='utf-8') as f:
                reader = csv.reader(f)
                # Verificar que al menos tenga header
                next(reader)
            return True
        except (csv.Error, OSError, StopIteration):
            return False
    
    def get_export_statistics(self, exported_files: Dict[str, Path]) -> Dict[str, Any]:
        """
        Obtiene estadísticas de archivos exportados.
        
        Args:
            exported_files: Archivos exportados
            
        Returns:
            Estadísticas de exportación
        """
        stats = {
            'total_files': len(exported_files),
            'total_size_bytes': 0,
            'formats_used': list(set(path.suffix[1:] for path in exported_files.values())),
            'largest_file': None,
            'smallest_file': None,
            'files_by_format': {}
        }
        
        file_sizes = {}
        format_counts = {}
        
        for format_type, file_path in exported_files.items():
            if file_path.exists():
                size = file_path.stat().st_size
                file_sizes[format_type] = size
                stats['total_size_bytes'] += size
                
                # Contar por formato
                file_format = file_path.suffix[1:]
                format_counts[file_format] = format_counts.get(file_format, 0) + 1
        
        # Encontrar archivos más grande y más pequeño
        if file_sizes:
            largest = max(file_sizes.items(), key=lambda x: x[1])
            smallest = min(file_sizes.items(), key=lambda x: x[1])
            
            stats['largest_file'] = {'name': largest[0], 'size_bytes': largest[1]}
            stats['smallest_file'] = {'name': smallest[0], 'size_bytes': smallest[1]}
        
        stats['files_by_format'] = format_counts
        
        return stats