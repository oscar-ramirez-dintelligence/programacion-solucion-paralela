"""
Aplicación principal para suma paralela de arreglos.

Punto de entrada que coordina todos los componentes del sistema
siguiendo principios de Clean Architecture y el Zen de Python.
"""
import sys
import os
import asyncio
import structlog
from pathlib import Path

# Añadir el directorio src al path para imports
sys.path.insert(0, str(Path(__file__).parent))

from src.config import get_config, get_runtime_metrics
from src.dependencies import configure_container, get_execution_pipeline, validate_container_configuration
from src.execution.functional_pipeline import PipelineResult


def setup_logging() -> None:
    """
    Configura logging estructurado para la aplicación.
    
    "Logging is essential for debugging" - configuración robusta
    que ayuda tanto en desarrollo como en producción.
    """
    config = get_config()
    
    structlog.configure(
        processors=[
            structlog.stdlib.filter_by_level,
            structlog.stdlib.add_logger_name,
            structlog.stdlib.add_log_level,
            structlog.stdlib.PositionalArgumentsFormatter(),
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.StackInfoRenderer(),
            structlog.processors.format_exc_info,
            structlog.processors.UnicodeDecoder(),
            structlog.processors.JSONRenderer()
        ],
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        wrapper_class=structlog.stdlib.BoundLogger,
        cache_logger_on_first_use=True,
    )


def print_welcome_message() -> None:
    """
    Imprime mensaje de bienvenida con información del sistema.
    
    "First impressions matter" - mensaje claro que establece contexto
    educativo y técnico del programa.
    """
    config = get_config()
    runtime_metrics = get_runtime_metrics()
    
    print("=" * 80)
    print("🚀 SISTEMA DE SUMA PARALELA DE ARREGLOS")
    print("   Proyecto Académico - Programación Paralela")
    print("   Instituto Tecnológico y de Estudios Superiores de Monterrey")
    print("=" * 80)
    print()
    print("👨‍🎓 Estudiante: Oscar Alberto Ramirez Anaya")
    print("📝 Matrícula: A01795438")
    print("📚 Materia: Cómputo en la Nube")
    print("🎯 Tarea: Programación de una solución paralela")
    print()
    print("🔧 CONFIGURACIÓN TÉCNICA:")
    print(f"   • Tamaño de Arrays: {config.array_size:,} elementos")
    print(f"   • CPUs Disponibles: {runtime_metrics.cpu_count} cores")
    print(f"   • Workers Paralelos: {runtime_metrics.workers_used} workers")
    print(f"   • Utilización CPU: {(runtime_metrics.workers_used/runtime_metrics.cpu_count*100):.1f}%")
    print(f"   • Chunks por Worker: ~{config.chunk_size:,} elementos")
    print()
    print("🎭 PATRONES DE DISEÑO IMPLEMENTADOS:")
    print("   • Strategy Pattern para algoritmos paralelos")
    print("   • Abstract Factory para componentes cohesivos")  
    print("   • Dependency Injection para modularidad")
    print("   • Pipeline Pattern para flujo funcional")
    print("   • Observer Pattern para métricas")
    print()
    print("✨ CARACTERÍSTICAS:")
    print("   • Programación funcional pura")
    print("   • Visualización Rich con animaciones")
    print("   • Métricas de rendimiento detalladas") 
    print("   • Exportación JSON/CSV automática")
    print("   • Análisis de Ley de Amdahl")
    print("   • Verificación de correctitud automática")
    print("=" * 80)
    print()


def handle_application_error(error: Exception, logger: structlog.BoundLogger) -> None:
    """
    Maneja errores de aplicación de forma elegante.
    
    "Errors should never pass silently" - manejo explícito y logging
    estructurado para facilitar debugging.
    
    Args:
        error: Excepción ocurrida
        logger: Logger estructurado
    """
    logger.error(
        "application_error",
        error_type=type(error).__name__,
        error_message=str(error),
        exc_info=True
    )
    
    print("\n" + "=" * 80)
    print("❌ ERROR EN LA APLICACIÓN")
    print("=" * 80)
    print(f"Tipo: {type(error).__name__}")
    print(f"Mensaje: {str(error)}")
    print()
    print("🔍 INFORMACIÓN PARA DEBUGGING:")
    print("   • Revisa los logs estructurados para detalles técnicos")
    print("   • Verifica que todas las dependencias están instaladas")
    print("   • Confirma que el sistema tiene recursos suficientes")
    print()
    print("📧 Si el problema persiste, contacta al desarrollador:")
    print("   Email: A01795438@tec.mx")
    print("=" * 80)


def display_execution_summary(result: PipelineResult, logger: structlog.BoundLogger) -> None:
    """
    Muestra resumen final de la ejecución.
    
    "Summary provides closure" - resumen claro de resultados
    para propósitos académicos y de demostración.
    
    Args:
        result: Resultado del pipeline de ejecución
        logger: Logger estructurado
    """
    logger.info(
        "execution_summary",
        pipeline_duration=result.pipeline_duration,
        speedup_factor=result.execution_metrics.speedup_factor,
        efficiency_percent=result.execution_metrics.efficiency_percent,
        verification_passed=result.verification_passed
    )
    
    print("\n" + "=" * 80)
    print("🎯 RESUMEN DE EJECUCIÓN")
    print("=" * 80)
    print()
    print("📊 MÉTRICAS PRINCIPALES:")
    print(f"   • Tiempo Total Pipeline: {result.pipeline_duration:.3f} segundos")
    print(f"   • Tiempo Serial: {result.serial_result.execution_time:.3f} segundos")
    print(f"   • Tiempo Paralelo: {result.parallel_result.execution_time:.3f} segundos")
    print(f"   • Factor de Speedup: {result.execution_metrics.speedup_factor:.2f}x")
    print(f"   • Eficiencia: {result.execution_metrics.efficiency_percent:.1f}%")
    print(f"   • Workers Utilizados: {result.parallel_result.workers_used}")
    print()
    
    print("✅ VERIFICACIÓN DE CORRECTITUD:")
    verification_icon = "✅ PASÓ" if result.verification_passed else "❌ FALLÓ"
    print(f"   • Estado: {verification_icon}")
    print(f"   • Detalle: {result.verification_message}")
    print()
    
    print("🏆 ANÁLISIS DE RENDIMIENTO:")
    if result.execution_metrics.speedup_factor >= result.parallel_result.workers_used * 0.8:
        performance_rating = "EXCELENTE 🌟"
    elif result.execution_metrics.speedup_factor >= result.parallel_result.workers_used * 0.5:
        performance_rating = "BUENO ✅"
    else:
        performance_rating = "LIMITADO ⚠️"
    
    print(f"   • Clasificación: {performance_rating}")
    print(f"   • Memoria Pico: {result.execution_metrics.memory_peak_mb:.1f} MB")
    print(f"   • CPU Pico: {result.execution_metrics.cpu_peak_percent:.1f}%")
    print()
    
    print("📁 ARCHIVOS EXPORTADOS:")
    print("   • Los resultados se han exportado automáticamente")
    print("   • Formato JSON: Datos estructurados completos")
    print("   • Formato CSV: Datos tabulares para análisis")
    print("   • Ubicación: directorio 'outputs/'")
    print()
    
    print("🎓 PROPÓSITO ACADÉMICO CUMPLIDO:")
    print("   ✅ Demostración de paralelismo efectivo")
    print("   ✅ Comparación serial vs paralelo")
    print("   ✅ Métricas de rendimiento detalladas")
    print("   ✅ Visualización de workers en tiempo real")
    print("   ✅ Análisis teórico vs práctico")
    print("   ✅ Exportación de datos para reporte")
    print("=" * 80)


def main() -> int:
    """
    Función principal de la aplicación.
    
    "There should be one-- and preferably only one --obvious way to do it."
    Punto de entrada único que coordina toda la aplicación.
    
    Returns:
        Código de salida (0 = éxito, 1 = error)
    """
    # Configurar logging estructurado
    setup_logging()
    logger = structlog.get_logger(__name__)
    
    try:
        # Mostrar mensaje de bienvenida
        print_welcome_message()
        
        # Configurar container de dependencias
        logger.info("configuring_dependency_container")
        configure_container()
        
        # Validar configuración del container
        logger.info("validating_container_configuration")
        if not validate_container_configuration():
            raise RuntimeError("Configuración del container inválida")
        
        # Obtener pipeline de ejecución configurado
        logger.info("initializing_execution_pipeline")
        execution_pipeline = get_execution_pipeline()
        
        # Pausa antes de iniciar (para propósitos demostrativos)
        input("🎬 Presiona Enter para iniciar la demostración paralela...")
        print()
        
        # Ejecutar pipeline completo
        logger.info("starting_pipeline_execution")
        result = execution_pipeline.execute_complete_pipeline()
        
        # Mostrar resumen final
        display_execution_summary(result, logger)
        
        # Pausa final
        print("\n📸 ¡Perfecto para captura de pantalla! 📸")
        input("🏁 Presiona Enter para finalizar...")
        
        logger.info("application_completed_successfully")
        return 0
        
    except KeyboardInterrupt:
        logger.info("application_interrupted_by_user")
        print("\n\n⏹️  Aplicación interrumpida por el usuario.")
        print("   Gracias por usar el Sistema de Suma Paralela!")
        return 0
        
    except Exception as error:
        handle_application_error(error, logger)
        return 1
    
    finally:
        print("\n🎓 Proyecto Académico - ITESM 2026")
        print("   Desarrollado con 💻 y ☕ por Oscar Alberto Ramirez Anaya")


def run_interactive_mode() -> None:
    """
    Ejecuta la aplicación en modo interactivo.
    
    "User experience matters" - modo interactivo que guía al usuario
    a través de todas las características del sistema.
    """
    logger = structlog.get_logger(__name__)
    
    print("\n🎮 MODO INTERACTIVO ACTIVADO")
    print("   Exploración guiada de todas las características")
    print()
    
    try:
        while True:
            print("📋 OPCIONES DISPONIBLES:")
            print("   1. Ejecutar demostración completa")
            print("   2. Ver configuración del sistema")
            print("   3. Ejecutar solo suma serial")
            print("   4. Ejecutar solo suma paralela") 
            print("   5. Comparar diferentes estrategias")
            print("   6. Ver archivos exportados")
            print("   0. Salir")
            print()
            
            choice = input("🔢 Selecciona una opción (0-6): ").strip()
            
            if choice == "0":
                print("👋 ¡Hasta luego!")
                break
            elif choice == "1":
                main()
            elif choice == "2":
                _show_system_configuration()
            else:
                print("🚧 Opción en desarrollo - usa la demostración completa (opción 1)")
                print()
                
    except KeyboardInterrupt:
        print("\n\n👋 ¡Hasta luego!")


def _show_system_configuration() -> None:
    """Muestra configuración detallada del sistema."""
    config = get_config()
    runtime_metrics = get_runtime_metrics()
    
    print("\n🔧 CONFIGURACIÓN DETALLADA DEL SISTEMA")
    print("=" * 60)
    print(f"Array Size: {config.array_size:,}")
    print(f"Max Workers: {config.max_workers}")
    print(f"CPU Usage: {config.cpu_usage_percent:.1%}")
    print(f"Chunk Size: {config.chunk_size:,}")
    print(f"Animation Speed: {config.animation_speed}s")
    print(f"Export Format: {config.export_format}")
    print(f"Log Level: {config.log_level}")
    print()
    print(f"Runtime CPU Count: {runtime_metrics.cpu_count}")
    print(f"Runtime Workers: {runtime_metrics.workers_used}")
    print(f"Runtime Chunks: {runtime_metrics.chunks_count}")
    print("=" * 60)
    print()


if __name__ == "__main__":
    """
    Punto de entrada del programa.
    
    "Simple is better than complex" - entrada clara que puede manejar
    tanto modo normal como interactivo.
    """
    # Verificar si se solicita modo interactivo
    if len(sys.argv) > 1 and sys.argv[1] == "--interactive":
        run_interactive_mode()
    else:
        sys.exit(main())