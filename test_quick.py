#!/usr/bin/env python3
"""
Test script rápido para probar la aplicación sin interacción manual.
"""

import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.dependencies import configure_container, get_execution_pipeline
from src.config import get_config


def main():
    """Ejecuta un test rápido de la aplicación."""
    try:
        print("🧪 Ejecutando test rápido de la aplicación...")
        
        # Configurar container
        configure_container()
        
        # Obtener pipeline configurado
        execution_pipeline = get_execution_pipeline()
        
        print("✅ Container y pipeline configurados correctamente")
        print("🏁 Test básico completado exitosamente!")
        
        return True
        
    except Exception as e:
        print(f"❌ Error en test: {e}")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)