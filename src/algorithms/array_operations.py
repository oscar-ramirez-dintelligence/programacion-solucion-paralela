"""
Operaciones funcionales para manejo de arreglos.

Implementa funciones puras para generación y manipulación de arreglos
siguiendo principios de programación funcional y el Zen de Python.
"""
import random
from typing import List, Tuple, Callable, TypeVar, Iterator, Optional
from functools import reduce, partial
from itertools import islice, chain
import numpy as np

# Type variables para funciones genéricas
T = TypeVar('T')
U = TypeVar('U')


def generate_random_array(size: int, min_value: int = 1, max_value: int = 100) -> np.ndarray:
    """
    Genera array de números enteros aleatorios.
    
    Función pura sin efectos secundarios.
    "Simple is better than complex" - generación directa y clara.
    
    Args:
        size: Tamaño del array
        min_value: Valor mínimo (inclusive)  
        max_value: Valor máximo (inclusive)
        
    Returns:
        Array NumPy con valores aleatorios
        
    Raises:
        ValueError: Si size <= 0 o min_value > max_value
    """
    if size <= 0:
        raise ValueError("El tamaño debe ser mayor a 0")
    if min_value > max_value:
        raise ValueError("min_value debe ser menor o igual a max_value")
    
    # Usar numpy para generación eficiente
    return np.random.randint(min_value, max_value + 1, size=size)


def generate_sequential_array(start: int, size: int, step: int = 1) -> np.ndarray:
    """
    Genera array secuencial con valores incrementales.
    
    "Explicit is better than implicit" - parámetros claros para la secuencia.
    
    Args:
        start: Valor inicial
        size: Cantidad de elementos
        step: Incremento entre elementos
        
    Returns:
        Array NumPy con secuencia aritmética
    """
    if size <= 0:
        raise ValueError("El tamaño debe ser mayor a 0")
    
    return np.arange(start, start + (size * step), step)


def generate_pattern_array(size: int, pattern: List[int]) -> np.ndarray:
    """
    Genera array repitiendo un patrón específico.
    
    "Beautiful is better than ugly" - patrones crean arrays visualmente claros.
    
    Args:
        size: Tamaño final del array
        pattern: Lista con el patrón a repetir
        
    Returns:
        Array con el patrón repetido hasta alcanzar el tamaño deseado
    """
    if size <= 0:
        raise ValueError("El tamaño debe ser mayor a 0")
    if not pattern:
        raise ValueError("El patrón no puede estar vacío")
    
    # Repetir patrón usando cycle de itertools
    from itertools import cycle, islice
    repeated_pattern = list(islice(cycle(pattern), size))
    return np.array(repeated_pattern)


def validate_arrays_compatibility(array_a: np.ndarray, array_b: np.ndarray) -> bool:
    """
    Valida que dos arrays sean compatibles para operaciones elemento a elemento.
    
    "Errors should never pass silently" - validación explícita de precondiciones.
    
    Args:
        array_a: Primer array
        array_b: Segundo array
        
    Returns:
        True si son compatibles, False en caso contrario
    """
    if array_a is None or array_b is None:
        return False
    
    if not isinstance(array_a, np.ndarray) or not isinstance(array_b, np.ndarray):
        return False
    
    return array_a.shape == array_b.shape


def safe_array_operation(
    array_a: np.ndarray,
    array_b: np.ndarray, 
    operation: Callable[[np.ndarray, np.ndarray], np.ndarray]
) -> Tuple[bool, Optional[np.ndarray], Optional[str]]:
    """
    Ejecuta operación entre arrays con manejo seguro de errores.
    
    Función de orden superior que encapsula validación y manejo de errores.
    "In the face of ambiguity, refuse the temptation to guess."
    
    Args:
        array_a: Primer array
        array_b: Segundo array
        operation: Función que opera sobre los arrays
        
    Returns:
        Tupla (éxito, resultado, mensaje_error)
    """
    try:
        # Validar compatibilidad
        if not validate_arrays_compatibility(array_a, array_b):
            return False, None, "Arrays incompatibles: formas diferentes"
        
        # Ejecutar operación
        result = operation(array_a, array_b)
        return True, result, None
        
    except Exception as e:
        return False, None, f"Error en operación: {str(e)}"


def sum_arrays(array_a: np.ndarray, array_b: np.ndarray) -> np.ndarray:
    """
    Suma dos arrays elemento a elemento.
    
    Función pura especializada para suma de arrays.
    "Simple is better than complex" - operación directa y clara.
    
    Args:
        array_a: Primer array
        array_b: Segundo array
        
    Returns:
        Array resultado de la suma
        
    Raises:
        ValueError: Si los arrays no son compatibles
    """
    success, result, error = safe_array_operation(array_a, array_b, lambda a, b: a + b)
    
    if not success:
        raise ValueError(error)
    
    return result


def subtract_arrays(array_a: np.ndarray, array_b: np.ndarray) -> np.ndarray:
    """Resta dos arrays elemento a elemento."""
    success, result, error = safe_array_operation(array_a, array_b, lambda a, b: a - b)
    
    if not success:
        raise ValueError(error)
    
    return result


def multiply_arrays(array_a: np.ndarray, array_b: np.ndarray) -> np.ndarray:
    """Multiplica dos arrays elemento a elemento."""
    success, result, error = safe_array_operation(array_a, array_b, lambda a, b: a * b)
    
    if not success:
        raise ValueError(error)
    
    return result


def create_sample_arrays(size: int = 10_000) -> Tuple[np.ndarray, np.ndarray]:
    """
    Crea par de arrays de muestra para demostración.
    
    "There should be one-- and preferably only one --obvious way to do it."
    Función especializada para crear datos de ejemplo consistentes.
    
    Args:
        size: Tamaño de los arrays a crear
        
    Returns:
        Tupla con (array_a, array_b) para demostración
    """
    # Array A: secuencial del 1 al size
    array_a = generate_sequential_array(1, size)
    
    # Array B: secuencial del 11 al (size + 10) 
    array_b = generate_sequential_array(11, size)
    
    return array_a, array_b


def chunk_array(array: np.ndarray, chunk_size: int) -> Iterator[np.ndarray]:
    """
    Divide array en chunks de tamaño especificado.
    
    Generador que produce chunks lazy, eficiente en memoria.
    "Flat is better than nested" - iterador simple y directo.
    
    Args:
        array: Array a dividir
        chunk_size: Tamaño de cada chunk
        
    Yields:
        Chunks del array original
    """
    if chunk_size <= 0:
        raise ValueError("chunk_size debe ser mayor a 0")
    
    for i in range(0, len(array), chunk_size):
        yield array[i:i + chunk_size]


def merge_chunks(chunks: List[np.ndarray]) -> np.ndarray:
    """
    Une lista de chunks en un solo array.
    
    "Simple is better than complex" - concatenación directa.
    
    Args:
        chunks: Lista de chunks a unir
        
    Returns:
        Array unificado
    """
    if not chunks:
        return np.array([])
    
    return np.concatenate(chunks)


def apply_to_chunks(
    array: np.ndarray,
    chunk_size: int,
    func: Callable[[np.ndarray], np.ndarray]
) -> np.ndarray:
    """
    Aplica función a cada chunk y une resultados.
    
    Función de orden superior para procesamiento por chunks.
    "Don't repeat yourself" - patrón común para operaciones por chunks.
    
    Args:
        array: Array a procesar
        chunk_size: Tamaño de cada chunk
        func: Función a aplicar a cada chunk
        
    Returns:
        Array con resultados unidos
    """
    processed_chunks = [func(chunk) for chunk in chunk_array(array, chunk_size)]
    return merge_chunks(processed_chunks)


def reduce_array(array: np.ndarray, func: Callable[[T, T], T], initial: Optional[T] = None) -> T:
    """
    Reduce array a un solo valor usando función especificada.
    
    "Beautiful is better than ugly" - wrapper funcional sobre reduce de Python.
    
    Args:
        array: Array a reducir
        func: Función de reducción (debe tomar 2 args, retornar 1)
        initial: Valor inicial opcional
        
    Returns:
        Valor resultado de la reducción
    """
    if len(array) == 0:
        if initial is not None:
            return initial
        raise ValueError("No se puede reducir array vacío sin valor inicial")
    
    if initial is not None:
        return reduce(func, array, initial)
    else:
        return reduce(func, array)


def map_array(array: np.ndarray, func: Callable[[T], U]) -> np.ndarray:
    """
    Mapea función sobre cada elemento del array.
    
    "Functional programming is beautiful" - map funcional sobre arrays.
    
    Args:
        array: Array a mapear
        func: Función a aplicar a cada elemento
        
    Returns:
        Nuevo array con función aplicada
    """
    return np.array([func(element) for element in array])


def filter_array(array: np.ndarray, predicate: Callable[[T], bool]) -> np.ndarray:
    """
    Filtra elementos del array según predicado.
    
    Args:
        array: Array a filtrar
        predicate: Función que retorna True/False para cada elemento
        
    Returns:
        Nuevo array con elementos filtrados
    """
    return array[np.array([predicate(element) for element in array])]


def compose_operations(*operations: Callable[[np.ndarray], np.ndarray]) -> Callable[[np.ndarray], np.ndarray]:
    """
    Compone múltiples operaciones en una sola función.
    
    "Functional composition is powerful" - combina operaciones elegantemente.
    
    Args:
        *operations: Funciones a componer (se aplican de derecha a izquierda)
        
    Returns:
        Función compuesta
    """
    def composed(array: np.ndarray) -> np.ndarray:
        return reduce(lambda acc, func: func(acc), reversed(operations), array)
    
    return composed


# Funciones especializadas para la demostración académica

def create_demo_arrays_with_description() -> Tuple[np.ndarray, np.ndarray, str]:
    """
    Crea arrays de demostración con descripción educativa.
    
    "Readability counts" - función especializada para contexto académico.
    
    Returns:
        Tupla (array_a, array_b, descripción)
    """
    array_a, array_b = create_sample_arrays(10_000)
    
    description = f"""
    Arrays de Demostración Académica:
    
    Array A: Secuencia del 1 al 10,000
    Array B: Secuencia del 11 al 10,010
    
    Operación: A + B
    Resultado esperado: Secuencia del 12 al 20,010
    
    Esta configuración permite verificar fácilmente la correctitud
    del algoritmo paralelo comparando con el resultado conocido.
    """
    
    return array_a, array_b, description.strip()


def verify_parallel_result(
    serial_result: np.ndarray,
    parallel_result: np.ndarray,
    tolerance: float = 1e-10
) -> Tuple[bool, str]:
    """
    Verifica que el resultado paralelo sea idéntico al serial.
    
    "Testing is crucial" - validación automática de correctitud.
    
    Args:
        serial_result: Resultado de ejecución serial
        parallel_result: Resultado de ejecución paralela
        tolerance: Tolerancia para comparación de flotantes
        
    Returns:
        Tupla (es_correcto, mensaje_detallado)
    """
    if not validate_arrays_compatibility(serial_result, parallel_result):
        return False, "Arrays tienen formas incompatibles"
    
    # Comparación con tolerancia para flotantes
    if np.allclose(serial_result, parallel_result, atol=tolerance):
        return True, "Resultados paralelo y serial son idénticos"
    else:
        max_diff = np.max(np.abs(serial_result - parallel_result))
        return False, f"Diferencia máxima encontrada: {max_diff}"