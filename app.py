#!/usr/bin/env python3
"""
Punto de entrada alternativo para la aplicación.
Redirige a main.py para mantener compatibilidad.
"""

import os
import sys

# Agregar directorio actual al path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

# Importar y ejecutar main
from main import main

if __name__ == "__main__":
    main()