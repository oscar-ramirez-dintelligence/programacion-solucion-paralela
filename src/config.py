"""
Configuración global del sistema de suma paralela.

Este módulo implementa configuración inmutable siguiendo principios funcionales
y el Zen de Python: "There should be one-- and preferably only one --obvious way to do it."

Utiliza Pydantic para validación de tipos en runtime y configuración centralizada
que respeta el principio de responsabilidad única.
"""
import os
from typing import Final, Literal
from dataclasses import dataclass
from pydantic import BaseModel, Field, validator


class SystemConfig(BaseModel):
    """
    Configuración inmutable del sistema.
    
    Siguiendo el principio "Simple is better than complex", esta clase
    centraliza toda la configuración necesaria con valores por defecto sensatos.
    """
    
    # Configuración de paralelismo
    cpu_usage_percent: float = Field(
        default=0.7, 
        ge=0.1, 
        le=1.0,
        description="Porcentaje de CPUs a utilizar (70% por defecto)"
    )
    max_workers: int = Field(
        default_factory=lambda: max(1, int(os.cpu_count() * 0.7)),
        ge=1,
        description="Número máximo de workers paralelos"
    )
    
    # Configuración de arreglos
    array_size: int = Field(
        default=10_000,
        ge=100,
        le=1_000_000,
        description="Tamaño de los arreglos a procesar"
    )
    chunk_size: int = Field(
        default_factory=lambda: 10_000 // max(1, int(os.cpu_count() * 0.7)),
        ge=10,
        description="Tamaño de cada chunk para procesamiento paralelo"
    )
    
    # Configuración de visualización
    animation_speed: float = Field(
        default=0.1,
        ge=0.01,
        le=1.0,
        description="Velocidad de animaciones Rich (segundos entre frames)"
    )
    show_worker_details: bool = Field(
        default=True,
        description="Mostrar detalles de cada worker en tiempo real"
    )
    color_per_worker: bool = Field(
        default=True,
        description="Asignar color único por worker"
    )
    
    # Configuración de exportación
    export_format: Literal["json", "csv", "both"] = Field(
        default="both",
        description="Formato de exportación de métricas"
    )
    output_directory: str = Field(
        default="outputs",
        description="Directorio para archivos de salida"
    )
    
    # Configuración de logging
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = Field(
        default="INFO",
        description="Nivel de logging del sistema"
    )
    structured_logging: bool = Field(
        default=True,
        description="Usar logging estructurado con structlog"
    )

    @validator("chunk_size", always=True)
    def calculate_optimal_chunk_size(cls, v: int, values: dict) -> int:
        """
        Calcula el tamaño óptimo de chunk basado en array_size y max_workers.
        
        Principio: "Practicality beats purity" - optimización automática
        pero permitiendo override manual si es necesario.
        """
        if "array_size" in values and "max_workers" in values:
            optimal_size = max(10, values["array_size"] // values["max_workers"])
            return optimal_size
        return v

    class Config:
        """Configuración de Pydantic para immutabilidad."""
        frozen = True  # Inmutable después de la creación
        extra = "forbid"  # No permite campos adicionales


@dataclass(frozen=True)
class RuntimeMetrics:
    """
    Métricas de ejecución inmutables.
    
    Diseño funcional puro: sin estado mutable, solo datos.
    "Namespaces are one honking great idea -- let's do more of those!"
    """
    cpu_count: int
    workers_used: int
    array_size: int
    chunk_size: int
    chunks_count: int


class ConfigFactory:
    """
    Factory para crear configuraciones específicas.
    
    Implementa Abstract Factory pattern para diferentes entornos
    mientras mantiene simplicidad y explicitud.
    """
    
    @staticmethod
    def create_development_config() -> SystemConfig:
        """Configuración para desarrollo con arrays pequeños."""
        return SystemConfig(
            array_size=1_000,
            animation_speed=0.2,
            log_level="DEBUG"
        )
    
    @staticmethod
    def create_production_config() -> SystemConfig:
        """Configuración para producción con arrays grandes."""
        return SystemConfig(
            array_size=10_000,
            animation_speed=0.05,
            log_level="INFO",
            show_worker_details=False
        )
    
    @staticmethod
    def create_demo_config() -> SystemConfig:
        """Configuración para demostraciones académicas."""
        return SystemConfig(
            array_size=10_000,
            animation_speed=0.1,
            log_level="INFO",
            show_worker_details=True,
            color_per_worker=True
        )


# Configuración global inmutable para la aplicación
# "There should be one-- and preferably only one --obvious way to do it."
APP_CONFIG: Final[SystemConfig] = ConfigFactory.create_demo_config()

# Métricas de runtime calculadas al inicio
RUNTIME_METRICS: Final[RuntimeMetrics] = RuntimeMetrics(
    cpu_count=os.cpu_count() or 1,
    workers_used=APP_CONFIG.max_workers,
    array_size=APP_CONFIG.array_size,
    chunk_size=APP_CONFIG.chunk_size,
    chunks_count=(APP_CONFIG.array_size + APP_CONFIG.chunk_size - 1) // APP_CONFIG.chunk_size
)


def get_config() -> SystemConfig:
    """
    Getter funcional para la configuración global.
    
    Siguiendo dependency injection pattern: la configuración
    se inyecta donde se necesita, no se importa directamente.
    """
    return APP_CONFIG


def get_runtime_metrics() -> RuntimeMetrics:
    """
    Getter funcional para métricas de runtime.
    
    Datos inmutables calculados una sola vez al inicio del programa.
    "Simple is better than complex."
    """
    return RUNTIME_METRICS