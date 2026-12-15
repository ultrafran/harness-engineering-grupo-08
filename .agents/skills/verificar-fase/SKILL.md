---
name: verificar-fase
description: Revisar una fase MDA y verificar su implementación local con Compose sin publicar cambios.
---

Comparar el diff de la rama con su fase anterior y los criterios del spec. Comprobar que tests/test_mdaN.py prueba cada comportamiento y cada límite. Ejecutar los comandos de verificación de README.md con la base aislada mesa_test. Si un control falla u omite pruebas, explicar el hallazgo y mantener la tarea pendiente.

Para una rama MDA con casilla abierta, verificar el cierre con python .cursor/skills/cerrar-fase/verificar_cierre.py en un entorno local de pruebas configurado con PGDATABASE=mesa_test y credenciales de PostgreSQL de prueba. Conservar el resultado de CI y el visto bueno humano como pasos separados. No hacer push ni abrir PR sin autorización.
