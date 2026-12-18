# Checklist de harness seguro

Prueba de concepto · Verificación local del 18/12/2026. Los controles de Cursor requieren que el cliente cargue sus hooks. En Codex se usan instrucciones y skills de proyecto. Las pruebas de scripts por separado no acreditan su activación en el editor.

Los roles son propuestas de asignación. El grupo debe confirmar una persona por control y comprobarlo en el entorno de destino.

| Control | Cómo lo resolvemos | Dónde está y qué se verificó | Capa y rol propuesto |
|---|---|---| --- |
| Contexto del agente | Excluir secretos y limitar la lectura de datos de la cursada. | [.cursorignore](../.cursorignore), [contexto](../.cursor/hooks/contexto.py) y [hook propio](../.cursor/hooks/privacidad.py). Pruebas de rechazo de VTT, EML, correos y transcripciones en Markdown, y de permiso para specs. | Regla y hook · Mantenimiento del harness |
| Secretos | Variables de entorno, exclusión de archivos y análisis de la historia de HEAD. | [.gitignore](../.gitignore), [.dockerignore](../.dockerignore) y [Gitleaks en CI](../.github/workflows/gates.yml). El escaneo local con 8.30.1 no informó secretos. Los valores de Compose son para la demo local. | Gate · Responsable de CI |
| Datos y redacción | Datos sintéticos. Logging limitado al identificador. Al cerrar se anulan nombre y contacto. Los campos libres no se depuran automáticamente. | [R13](../tests/test_mda1.py) y [R1 de cierre](../tests/test_mda3.py). | Regla y tests · Desarrollo y QA |
| Aislamiento | La API se publica solo en localhost. Base de pruebas efímera separada y proceso de aplicación sin root. | [Compose](../compose.yaml), [Dockerfile](../Dockerfile) y [control de la base de prueba](../tests/conftest.py). | Configuración · Infraestructura del grupo |
| Permisos | El workflow solicita lectura. El hook de comandos rechaza operaciones riesgosas. La prohibición de publicar en Codex es una instrucción. | [Comandos](../.cursor/hooks/comandos.py) y [AGENTS.md](../AGENTS.md). Pendiente validar restricciones del editor y del fork. No se configuró acceso externo por MCP. | Instrucción y hook · Administrador del fork |
| Revisión humana | Otra persona debe verificar decisiones, diff, pruebas y resultados antes del merge. | [Guía de revisión](../.cursor/agents/revisor.md). Pendientes aprobación, protección de rama y merge. | Persona · Revisor distinto del autor |
| Hooks y CI | Verificar spec previo, comandos, contexto y privacidad. Los cuatro trabajos cubren trazabilidad, eval, secretos y pruebas con lint. | [Registro](../.cursor/hooks.json), [pruebas](../.cursor/hooks/tests/test_hooks.py) y [workflow](../.github/workflows/gates.yml). Falta la ejecución en GitHub. | Hook y gate · Responsable de CI |
| Calidad del agente | Umbral 70, criterios identificados, forma EARS y secciones. El control de pytest exige una prueba ejecutada por criterio. | [Rúbrica](../evals/eval_spec.py) y [trazabilidad por historia](../gates/trazabilidad.py). 32 criterios con ejecución y siete specs por encima del umbral. | Gate y persona · QA y revisor |

## Límites y próximos pasos

La política de privacidad actúa sobre el evento beforeReadFile de Cursor y rutas reconocidas. No inspecciona contenido ni garantiza bloqueo desde otras herramientas. Validar en el editor con archivos ficticios. La API está destinada a un sandbox sin autenticación.

El alcance del análisis de secretos es la historia de la rama experimental. Las verificaciones de esta muestra son locales. La revisión, la protección de ramas y los resultados de CI de la entrega grupal requieren evidencia separada.
