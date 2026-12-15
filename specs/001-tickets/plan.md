# Plan de MDA-1 · Crear y consultar tickets

Implementar POST /tickets, GET /tickets/{id} y GET /tickets con FastAPI y psycopg. Usar UUID público y secuencia interna para orden estable. Inicializar las tablas al arrancar en una base nueva. Mantener los datos al recrear el contenedor de API. Una lista en memoria perdería información al reiniciar. La suite usa otra base aislada de la demo.

## Verificación

Ejecutar tests/test_mda1.py contra PostgreSQL y después la suite completa. Ver [criterios](spec.md) y [tareas](tasks.md).
