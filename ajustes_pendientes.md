# Proyecto: Todo Derecho Vecino — MVP de estancia
# Última actualización: 6 de diciembre de 2026 — consolidación de cinco condiciones prioritarias de cierre de Semana 10
# Mantenedor: Agente de IA (bajo validación del usuario)


## 0. Propósito y reglas de uso de este archivo

Este archivo es la **memoria a largo plazo** del proyecto. Todo aquello que
deba recordarse entre sesiones debe quedar registrado aquí:

- Pendientes técnicos, bugs y bloqueos.
- Decisiones que no deben revertirse.
- Ideas o mejoras que quedan fuera del MVP actual.
- Datos que faltaron y que se consultaron al usuario (con la respuesta).
- Observaciones de operación (costos, credenciales, artefactos).

### Reglas
1. **Registrar inmediatamente:** en cuanto surja un pendiente, una decisión
   o un dato faltante, se documenta aquí antes de continuar.
2. **No borrar pendientes cerrados:** se mueven a la sección de historial
   con fecha de cierre y evidencia.
3. **Cada pendiente tiene ID, origen, prioridad, semana objetivo y estado.**
4. **Si un pendiente bloquea la semana en curso, se marca como BLOQUEANTE.**
5. **El agente debe consultar este archivo al inicio de cada sesión.**

---

## 1. Pendientes BLOQUEANTES para la Semana 8 (frontend)

| ID | Descripción | Origen | Estado | Notas |
|---|---|---|---|---|
| B8-01 | Verificar que `scripts/probar_retriever.py` exista en el árbol de trabajo real del repo. | Bitácora 18-oct | ⬜ Abierto — trasladado a S9 | Confirmar junto con los scripts de evaluación antes de ejecutarlos o versionarlos. |
| B8-02 | Confirmar estado operativo de AWS: ¿DEV está apagado o encendido? Verificar con `./terraform/dev-status.sh`. | Bitácora S7 y control de costos | ⬜ Abierto — trasladado a S9 | No se infiere el estado de DEV a partir del despliegue del frontend. Verificar antes de pruebas o apagado. |
| B8-03 | Confirmar que el endpoint `POST https://1zhgtujka8.execute-api.us-east-1.amazonaws.com/consulta` responde correctamente desde el frontend público. | Bitácora S7–S8 | ✅ Cerrado — 9-nov-2026 | El usuario confirmó una respuesta correcta desde CloudFront, similar a la prueba local. |
| B8-04 | Definir estructura del frontend. | Arquitectura MVP + alcance S8 | ✅ Cerrado — 9-nov-2026 | Se implementó frontend estático con HTML/CSS/JavaScript, sin framework. |
| B8-05 | Definir y verificar la presentación de citas `[F1]`–`[F5]` con respuestas JSON reales. | Alcance S8 | 🟡 Parcial — revisar en S9 | El frontend ya recibe y presenta respuesta y fuentes; falta revisar casos variados y la interpretación jurídica de cada estado. |
| B8-06 | Confirmar cómo se presenta al usuario final el indicador `pendiente_revision: true` de cada fuente. | Bitácora S5, S7 | ⬜ Pendiente de verificación en S9 | No asumir que el indicador se muestra correctamente sin revisar el frontend y una respuesta JSON real. |
| B8-07 | Decidir si se agrega autenticación o se mantiene la API abierta durante el MVP. | Bitácora S7 + acuerdo del usuario 10-nov-2026 | ✅ Decidido — autenticación programada para S10 | No se implementará como parte de S9. Incorporar autenticación de la API en Semana 10; hasta entonces, la API abierta sigue siendo una limitación del MVP y no es apta para producción. |

---

## 2. Pendientes técnicos para Semanas 8–10

### 2.1 Semana 8 (frontend)

| ID | Descripción | Estado | Notas |
|---|---|---|---|
| S8-01 | Construir interfaz de chat responsiva. | ✅ Completado — 9-nov-2026 | Frontend estático HTML/CSS/JS publicado en CloudFront. |
| S8-02 | Conectar frontend al endpoint `/consulta`. | ✅ Completado — 9-nov-2026 | Prueba pública desde CloudFront confirmada por el usuario. |
| S8-03 | Renderizar respuesta + citas `[F1]`–`[F5]`. | ✅ Completado técnicamente — 9-nov-2026 | La UI presenta respuesta y fuentes; revisión de escenarios y estados jurídicos pasa a S9. |
| S8-04 | Manejar errores HTTP (400, 404, 5xx) en la UI. | 🟡 Verificación pendiente | Confirmar con pruebas específicas durante E2E de S9. |
| S8-05 | Añadir indicador de carga mientras se espera respuesta. | 🟡 Verificación pendiente | Confirmar mediante inspección del frontend y prueba de latencia en S9. |
| S8-06 | Documentar el despliegue del frontend en `Instructivo_operacion.md`. | ✅ Completado — 9-nov-2026 | Nueva sección 26: S3, CloudFront, CORS, verificación y distinción BASE/DEV. |
| S8-07 | Revisar la interpretación y presentación de respuestas de la API con distintos JSON reales, sin modificar inicialmente el contrato del backend. | ⬜ Trasladado a S9 | Revisar evidencia suficiente, citas pendientes, evidencia insuficiente y error técnico. No cambiar backend/corpus ni marcas de revisión sin autorización. |

#### Criterios pendientes para presentación jurídica de respuestas (S8-07)

**Secuencia acordada:** terminar primero el flujo técnico del frontend con el contrato actual de la API. No modificar el backend ni su estructura de respuesta durante esta etapa, salvo que las pruebas técnicas demuestren una incompatibilidad concreta. Una vez conectado el flujo, revisar respuestas JSON reales y ajustar la interpretación visual.

La interfaz deberá distinguir, sin confundirlos, estos escenarios:

1. **Respuesta con evidencia:** presentar la respuesta y sus referencias recuperadas.
2. **Referencias pendientes de revisión:** conservar y hacer visible `pendiente_revision`; advertir que una cita recuperada no equivale a una disposición jurídicamente validada.
3. **Evidencia insuficiente:** comunicar claramente que el sistema no cuenta con fundamentos suficientes y evitar presentar una conclusión como confirmada.
4. **Error técnico:** diferenciar errores HTTP o de conexión de una respuesta válida del agente, e indicar que se puede reintentar.

**Criterios de calidad jurídica que deben reflejarse en la UI:**
- Distinguir recuperación de fragmentos, fundamentación de la respuesta y validación jurídica de vigencia y aplicabilidad.
- No presentar la vigencia normativa como confirmada si no ha sido verificada.
- Permitir consultar el fragmento y los datos de cada cita sin saturar la respuesta principal.
- Mantener visible que el sistema ofrece orientación y no un dictamen ni una resolución oficial.

**Antecedente que motiva el pendiente:** en las pruebas previas del backend se obtuvo una respuesta HTTP 200 con cinco citas, pero todas tenían `pendiente_revision=true`; además, no se recuperaron los instrumentos urbanos necesarios para resolver una consulta de compatibilidad de giro. Por tanto, la existencia de citas no debe interpretarse automáticamente como evidencia suficiente.

**Alcance:** es un ajuste de presentación e interpretación del frontend posterior a completar la conexión técnica. No autoriza por sí mismo cambios al contrato de la API, al backend, al corpus ni a las marcas de revisión.

---

### 2.2 Semana 9 (integración, pruebas, hardening)

| ID | Descripción | Estado | Notas |
|---|---|---|---|
| S9-01 | Pruebas E2E del flujo completo (usuario → frontend → API → Lambda → Aurora → Bedrock → respuesta). | 🟡 Parcial — 24-nov-2026 | Se probó una consulta puntual de compatibilidad por API (HTTP 200, una invocación real autorizada de Bedrock) y una consulta general de Tabla 22 desde CloudFront. No cubre aún evidencia insuficiente, errores técnicos ni una batería E2E amplia; las 119 pruebas reportadas son offline/unitarias con mocks. Ver Bitacora.md, Semana 9. |
| S9-02 | Revisión de permisos IAM de mínimo privilegio (Lambda, Terraform, usuario admin). | 🟡 Revisión esencial realizada; hardening pendiente — 24-nov-2026 | Lambda: trust limitado a Lambda y permisos de aplicación acotados a Bedrock y al secreto Aurora; el ARN configurado coincide con el autorizado. Terraform: permisos VPC/CloudFront con Resource `*` y capacidad de modificar su propia política/confianza. `Administrator-V3` hereda `AdministratorAccess` del grupo `Admin-V3`. No se modificó IAM. Definir y autorizar una alternativa de despliegue con mínimo privilegio antes de retirar o cambiar permisos. Ver Bitacora.md, Semana 9. |
| S9-03 | Activar y verificar logs operativos básicos en CloudWatch para Lambda/API Gateway. | 🟡 Parcial — logs de Lambda comprobados, 24-nov-2026 | Se verificó `/aws/lambda/todo-derecho-vecino-api`, retención de 14 días, eventos recientes y REPORT con duración/memoria. No se inspeccionó por separado un grupo de API Gateway ni se determinó todavía todo el contenido de consultas registrado por el código. No equivale a un historial de conversaciones ni a un dataset de evaluación. |
| S9-04 | Verificar la configuración de throttling de API Gateway y adoptar 5 req/s con burst 10 como parámetro inicial para las pruebas del MVP. | 🟡 Acordado; falta verificar configuración real | El valor 5/10 se acepta para esta etapa de pruebas. No se considera un dimensionamiento definitivo de producción: después del MVP se observarán rechazos 429, volumen, latencia y errores mediante CloudWatch y se ajustará con pruebas de carga y uso real. |
| S9-05 | Mantener documentada la ausencia de autenticación durante las pruebas de S9 y preparar el trabajo de autenticación para S10. | ✅ Decisión confirmada — 10-nov-2026 y revisión S9 | La autenticación no se adelanta a S9; queda programada como pendiente S10. La API abierta sigue siendo una limitación del MVP y no es apta para producción. Ver S10-08. |
| S9-06 | Documentar hallazgos de pruebas en `Bitacora.md` y `Reporte_Semanal_09.md`. | 🟡 Parcial — 24-nov-2026 | Se incorporó el registro de Semana 9 en `Bitacora.md` y se actualizó este archivo. El reporte semanal independiente aún no se ha creado en el repositorio. |
| S9-07 | Determinar y documentar qué datos de cada consulta quedan registrados actualmente en CloudWatch/Lambda/API Gateway; verificarlo en código y logs reales, sin asumir que existe un historial consultable de preguntas. | ⬜ Pendiente | Distinguir logs operativos de un dataset de evaluación. No afirmar que las consultas se almacenan para medir calidad hasta comprobarlo. |
| S9-08 | Definir un conjunto fijo y versionado de consultas de evaluación, separado de las consultas espontáneas de usuarios. | ⬜ Pendiente | Incluir preguntas representativas de los cinco instrumentos y casos de evidencia insuficiente; conservar pregunta, respuesta esperada, fuentes/disposiciones relevantes y criterio de corrección. |
| S9-09 | Medir calidad del recuperador sobre el conjunto fijo con `Precision@k` y `Recall@k` (y, si los datos esperados permiten ordenar relevancia, `MRR` o `nDCG@k`). | ⬜ Pendiente | Fijar k y la unidad evaluada (fragmento, disposición o documento) antes de correr la evaluación. El `Precision@5 = 0.40` de una pregunta sigue siendo solo un dato preliminar, no una línea base global. |
| S9-10 | Evaluar manualmente la calidad de respuestas generadas y sus citas con una rúbrica reproducible. | ⬜ Pendiente | Puntuar por separado: fidelidad a las fuentes recuperadas, exactitud/localización de citas, cobertura de aspectos solicitados, reconocimiento de evidencia insuficiente y ausencia de afirmaciones no sustentadas. Revisión humana; no confundir con métricas del retriever. |
| S9-11 | Definir una política mínima de telemetría y privacidad antes de registrar consultas reales para análisis. | ⬜ Pendiente | Determinar campos, retención, acceso y anonimización; evitar registrar datos personales o contenido sensible innecesario. No crear una tabla nueva ni persistir preguntas completas sin validar necesidad, consentimiento/aviso y diseño. |
| S9-12 | Verificar en CloudWatch los logs operativos de una consulta exitosa y de una fallida, y documentar qué puede observarse sobre throttling y errores. | 🟡 Parcial — 24-nov-2026 | Se observaron eventos REPORT recientes de Lambda con duración y memoria, pero no se correlacionó una invocación exitosa y otra fallida por request ID ni se verificaron eventos 429/4xx/5xx. La verificación básica de CloudWatch queda documentada en Semana 9; esta comprobación específica permanece abierta. |
| S9-15 | Diagnosticar las respuestas HTTP 500 observadas desde el frontend público y confirmar su causa en CloudWatch antes de cualquier corrección adicional. | ⬜ Pendiente — incidencia observada 23-nov-2026 | En la misma sesión, dos consultas generales sobre usos de suelo en Hipódromo devolvieron `Internal Server Error`; una consulta posterior sobre restricciones a establecimientos mercantiles sí generó respuesta. La causa de los dos fallos no está identificada. Revisar logs y excepciones de esas invocaciones, correlacionar request IDs cuando estén disponibles y distinguir fallos de API/Lambda, conexión a Aurora, Bedrock y tiempos de espera. No atribuirlos a la Tabla 22 sin evidencia; no cambiar código ni infraestructura antes del diagnóstico. |
| S9-16 | Verificar y actualizar el endpoint de API Gateway en `AGENTS.md` y la documentación operativa; comprobar que CloudFront utiliza la API vigente y puede enviar los parámetros de Tabla 22. | 🟡 Parcial — revisión de compatibilidad realizada; captura de parámetros puntuales pendiente — 25-nov-2026 | **Revisión de GitHub, commit `e822fe72d949e15f73fd61b81989ae09c27e5cf5`:** `config.js` conserva el endpoint vigente `https://z4wmsm1i81.execute-api.us-east-1.amazonaws.com/consulta`. En `script.js`, `renderApiResponse` procesa `answer`, `citations`, `limitations` y `status`, por lo que no se observó incompatibilidad evidente con la respuesta actual de Lambda. La petición sigue enviando únicamente `{question}`. Esto es compatible con consultas generales, pero no permite completar desde la interfaz una consulta puntual de Tabla 22, que requiere `activity` y `zonification`; Lambda responde `missing_structured_parameters` cuando faltan. **Conclusión de la revisión:** no se identifica un defecto de integración en el envío general ni en la lectura de la respuesta; sí existe una funcionalidad pendiente en la interfaz. Diseñar e implementar la captura explícita de actividad y zonificación y probarla. No se modificó `script.js`, Lambda ni la infraestructura durante esta revisión. Antes de nuevas pruebas o despliegues, verificar endpoint y ruta `POST /consulta` mediante AWS CLI. |
| S9-13 | Integrar en el esquema inicial de Aurora la tabla y los objetos necesarios para alojar la Tabla 22 (`land_use_compatibility`), de modo que `scripts/init_db.sh` cree también esa estructura desde una base vacía. | ⬜ Pendiente — bloquea la consolidación del esquema de Tabla 22 | Incorporar el DDL idempotente en `sql/001_initial_schema.sql` (o en una migración invocada por `init_db.sh`), incluidos tipos, restricciones compatibles con los cinco estados literales (`permitido`, `permitido (*)`, `permitido (**)`, `por validar`, `prohibido`), índices y campos de procedencia/revisión que requiera el cargador. Alinear el cargador para que no dependa de crear por su cuenta una tabla ausente del esquema inicial. Probar la inicialización desde una base vacía y la carga posterior; no alterar datos ni aplicar cambios en Aurora sin autorización. |
| S9-14 | Conectar la consulta estructurada de `land_use_compatibility` (Tabla 22 PPCU Hipódromo) al flujo público de Lambda y a la generación de respuestas. | ✅ Completado en el flujo híbrido — 24-nov-2026 | El commit `1a138f7de8cee5a4cd83b2a06eac6205e0e13feb` contiene la implementación híbrida desplegada en Lambda. Se probó una consulta puntual por API con `activity` y `zonification` explícitos y una consulta general de Tabla 22 desde CloudFront. La captura de parámetros en la interfaz sigue pendiente en S9-16. No equivale a validar todas las celdas ni su vigencia jurídica. |

#### Consideraciones para medir calidad en Semana 9

La prueba satisfactoria desde CloudFront del 9 de noviembre de 2026 acredita que el flujo público funciona técnicamente en el caso probado. **No acredita por sí sola la calidad global del RAG ni constituye una medición de score.** Las consultas hechas manualmente desde el navegador tampoco deben considerarse automáticamente un conjunto de evaluación.

Separar tres niveles de medición:

1. **Operación E2E:** registrar resultado HTTP, errores por etapa y latencia total (y, si está disponible, latencia de recuperación y generación). Reportar número de pruebas, éxitos/fallos y tasa de error. Esto mide disponibilidad y comportamiento técnico, no corrección jurídica.
2. **Recuperación:** ejecutar un conjunto fijo de preguntas con fragmentos/disposiciones relevantes etiquetados previamente. Calcular `Precision@k` y `Recall@k`; usar `MRR` o `nDCG@k` solo si se definió una escala de relevancia y el orden esperado. Reportar resultados por pregunta y agregados, además de fallos por instrumento. No mezclar la búsqueda semántica con la consulta estructurada de Tabla 22 en una sola métrica.
3. **Generación y citas:** aplicar una rúbrica de revisión humana a respuestas completas. Evaluar por separado fidelidad al contexto recuperado, correspondencia de cada cita con la fuente, cobertura, manejo de incertidumbre/evidencia insuficiente y afirmaciones no sustentadas. La vigencia y aplicabilidad normativa requieren revisión jurídica independiente.

**Estado de almacenamiento de consultas:** todavía no está verificado si el código de Lambda registra el texto de las preguntas, los resultados recuperados o las respuestas, ni si API Gateway conserva datos suficientes para reconstruir una consulta. CloudWatch Logs se contempla en S9-03 como registro básico de operación; eso no equivale a una base histórica etiquetada ni a un mecanismo de scoring. En S9-07 se inspeccionarán el código y los logs existentes antes de decidir si hace falta instrumentación adicional.

**Regla para datos reales:** no usar consultas espontáneas de usuarios como benchmark sin etiquetarlas y revisar su representatividad. Si se decide conservarlas, minimizar datos, evitar información personal/sensible, definir acceso y retención y documentar el aviso correspondiente. No almacenar el contenido completo de consultas por defecto ni crear tablas nuevas sin decisión y autorización.

**Resultado esperado de S9:** un informe que separe métricas operativas, métricas del retriever y evaluación humana de respuestas; indique tamaño y composición del conjunto, criterios, k, resultados por caso, limitaciones y pendientes jurídicos. El conjunto inicial se limitará al corpus MVP de cinco instrumentos, pero su diseño deberá ser extensible para incorporar posteriormente el corpus legal completo (más de 20 instrumentos), sin cambiar la definición de evaluación en cada ampliación. Mantener `needs_review = true` / `pendiente_revision = true`.

### 2.3 Semana 10 (cierre y entrega)

| ID | Descripción | Estado | Notas |
|---|---|---|---|
| S10-01 | Corregir hallazgos de S9. | ⬜ Pendiente | — |
| S10-02 | Documentar arquitectura final (diagrama + descripción). | ⬜ Pendiente | Puede basarse en la imagen de arquitectura. |
| S10-03 | Preparar demo funcional. | ⬜ Pendiente | — |
| S10-04 | Verificar que los 10 reportes semanales estén en Drive. | ⬜ Pendiente | Link: https://drive.google.com/drive/folders/1-f1tkBKLP7c8aZo-IU9_Zb3ME4CEIB9K |
| S10-05 | Verificar consistencia entre `Bitacora.md`, `Instructivo_operacion.md` y `ajustes_pendientes.md`. | ⬜ Pendiente | — |
| S10-06 | Confirmar que `terraform/base` y `terraform/dev` reconstruyen el sistema desde cero. | ⬜ Pendiente | — |
| S10-07 | Apagar DEV y conservar artefactos (embeddings JSONL, chunks, SQL). | ⬜ Pendiente | — |
| S10-08 | Implementar autenticación para la API y documentar su configuración y operación. | ⬜ Pendiente — acordado 10-nov-2026 | La API sin autenticación se tolera únicamente como limitación temporal del MVP de pruebas. Definir el mecanismo, autorización, gestión de credenciales/tokens y pruebas antes de considerar el sistema apto para usuarios externos o producción. |
| S10-09 | Incorporar un modo de consulta de logs desde el frontend, protegido por autenticación y autorización. | ⬜ Pendiente — solicitado 24-nov-2026 | Permitir que usuarios autorizados consulten los logs operativos de CloudWatch desde una sección o modo restringido de la interfaz. La consulta debe pasar por un backend/API con permisos IAM de mínimo privilegio; nunca exponer credenciales AWS ni acceso directo a CloudWatch desde el navegador. Definir roles, alcance de consulta, filtros, auditoría de accesos, protección de datos y límites de retención. No asumir que los logs contienen el texto completo de preguntas/respuestas; mantener separados logs operativos y telemetría de conversaciones. |
| S10-10 | Mejorar la visualización de resultados de Tabla 22 y de las respuestas extensas: legibilidad de matrices, separación de estados y condiciones, visibilidad de advertencias y citas, y presentación progresiva para evitar cortes. | Observación de pruebas de Semana 9, 24-nov-2026 | ⬜ Pendiente — mejora de interfaz para Semana 10 | No bloquea la integración híbrida probada. Definir propuesta visual antes de modificar frontend; conservar los estados literales y las advertencias jurídicas. |

### Estado de Semana 10 — actualización al 6 de diciembre de 2026

La secuencia de cierre acordada se organiza en cuatro fases: (1) control del estado actual y evidencias de Semana 9; (2) aceptación de artefactos jurídicos; (3) cierre técnico, autenticación y pruebas autorizadas; (4) entrega documental, control de versiones y apagado de DEV con autorización.

| ID | Estado vigente | Nota de control |
|---|---|---|
| S10-01 | ⬜ Pendiente de verificación | La auditoría documental M1 avanzó, pero no equivale al cierre de todos los hallazgos de S9. |
| S10-02 | ⬜ Pendiente | Falta documentar y aprobar la arquitectura final. |
| S10-03 | ⬜ Pendiente | Falta preparar y probar la demostración funcional. |
| S10-04 | ⬜ Pendiente | Falta verificar la presencia de los diez reportes en Drive. |
| S10-05 | 🟡 Parcial | Se actualizaron Bitacora.md y ajustes_pendientes.md en GitHub; falta alinear la copia local y comprobar la consistencia con Instructivo_operacion.md y AGENTS.md. |
| S10-06 | ⬜ Pendiente — requiere autorización | La prueba de reconstrucción desde cero no se ha ejecutado en esta actualización. |
| S10-07 | ⬜ Pendiente — requiere autorización | No apagar DEV ni destruir recursos sin comprobar respaldos y recibir autorización expresa. |
| S10-08 | ⬜ Pendiente | Autenticación de API sigue siendo un compromiso de Semana 10; no se ha implementado aquí. |
| S10-09 | ⬜ Pendiente | No implementar acceso a logs desde frontend sin diseño de roles, autorización, IAM y privacidad. |
| S10-10 | ⬜ Pendiente | Mejora de presentación de matrices y respuestas extensas aún requiere propuesta y validación. |

La sincronización documental no implica que los demás entregables de Semana 10 estén completados. Se conserva la ejecución paso a paso y la autorización previa para cambios técnicos u operativos.

### Condiciones complementarias de cierre — cinco asuntos prioritarios (6-dic-2026)

Estos puntos complementan S10-01 a S10-10 y la ruta modular de la Bitácora. No sustituyen los pendientes existentes ni cambian sus estados históricos. La ejecución inicial será de solo lectura y local.

| ID | Verificación / condición de cierre | Evidencia requerida | Estado |
|---|---|---|---|
| S10-11 | Definir y reproducir criterios formales de aceptación de M1 para los cinco instrumentos. | Matriz por instrumento con PDF/versión/hash/páginas, archivos derivados, identificadores, comandos, salidas, discrepancias y resolución o bloqueo. Separar cotejo documental, pruebas técnicas y revisión jurídica. | ⬜ Pendiente |
| S10-12 | Verificar integridad y asignación de chunks de LEM 5.4, LDU 5.1 y LCC 2.9, incluyendo transitorios, encabezados, artículos BIS/TER, artículos cortos, preámbulos y metadatos. | Matriz por ley y artículo/transitorio con página fuente, chunk esperado/actual, ID, cita, resultado y evidencia. Distinguir correcciones J-28 de observaciones no resueltas. No incorporar reformas posteriores ni reabrir J-26. | ⬜ Pendiente |
| S10-13 | Conciliar los conteos 62/64 asociados al Cuadro 17 del PDDU Cuauhtémoc y precisar la unidad real de extracción. | 🟡 Parcial — cotejo humano 10 (7-dic-2026): el JSON agrupa ocho tablas de páginas 98–107, ligadas a acciones estratégicas y con columnas Programa, Subprograma, Ubicación y Plazos de Ejecución. Falta separar las tablas, determinar filas por columna y rehacer el conteo con unidades homogéneas; no se declara conciliado 62/64. |
| S10-14 | Determinar la representación literal y el significado de «condicionados» en el Cuadro 15 del PDDU. | 🟡 Parcial — cotejo humano 11 (7-dic-2026): el usuario aclaró el contenido y alcance descriptivo de las notas 1 y 2, aplicables a determinadas colonias y no de carácter general. Falta revisión jurídica de su efecto normativo y validar su representación en la recuperación. |
| S10-15 | Verificar, antes de cualquier carga, el estado real de Aurora y la reversibilidad de la operación por `document_id`. | Diagnóstico de esquema/datos actuales, comparación con artefactos locales, revisión estática del cargador/rollback, respaldo, alcance transaccional y plan de recuperación. La consulta real a Aurora requiere autorización específica; no cargar ni modificar datos. | ⬜ Pendiente — requiere autorización para consulta de solo lectura |

#### Distribución del trabajo: Copilot y revisión humana

**Verificaciones iniciales que Copilot puede realizar en local, sin modificar archivos:**
- Inventariar PDF, textos revisados, JSON, chunks, scripts y pruebas; registrar tamaños y SHA-256.
- Validar JSON, esquemas existentes, IDs únicos, referencias y metadatos.
- Contar registros y enumerar los elementos que componen cada conteo; no comparar cifras sin aclarar la unidad.
- Buscar artículos, encabezados, transitorios y términos en PDF extraído, reviewed y chunks; generar tablas de correspondencia.
- Detectar chunks vacíos, duplicados, artículos asignados a encabezados incorrectos y referencias a páginas/IDs inexistentes.
- Inspeccionar estáticamente el cargador, SQL y mecanismos de rollback, sin ejecutarlos contra servicios.
- Ejecutar únicamente pruebas locales no destructivas ya existentes y reportar comando, salida y limitaciones.

**Cotejos que deben realizarse directamente por una persona:**
1. PDDU, Cuadro 17: inspeccionar visualmente las páginas fuente y contar cada banda, continuación y celda fusionada para resolver 62/64. Copilot debe entregar previamente una hoja de cotejo con páginas y candidatos.
2. PDDU, Cuadro 15: localizar visualmente «condicionados» en encabezados, celdas y notas. Una persona debe confirmar qué dice la fuente; la conclusión sobre su significado y efecto requiere revisión jurídica.
3. PPCU, matriz de intervención/catalogación, p. 119: la resolución de la imagen ya está registrada como insuficiente. Solo una inspección humana del original legible puede decidir si los valores se distinguen; no completar por inferencia.
4. En las tres leyes, revisar visualmente cualquier discrepancia de OCR o estructura que pueda cambiar encabezados, signos, tablas, transitorios o límites de disposición.
5. La aceptación jurídica de vigencia, interpretación, aplicabilidad y suficiencia de citas para los cinco instrumentos es una decisión humana especializada; las pruebas automatizadas no la sustituyen.

**Reglas de ejecución y seguridad:**
- La primera intervención de Copilot será exclusivamente de inspección local, de solo lectura. Debe revisar rama, estado y cambios locales antes de comenzar; no limpiar, restaurar, sobrescribir ni incluir archivos ajenos.
- No editar PDF, reviewed, JSON, procesador, chunks ni configuraciones. No regenerar artefactos ni embeddings.
- No invocar Bedrock, abrir túneles, consultar Aurora, cargar/modificar datos, ejecutar Terraform, desplegar ni modificar IAM/API/frontend.
- No cambiar `needs_review`, `estado_revision` ni estados literales.
- No incorporar reformas posteriores al corpus; J-26 continúa postergado.
- Si falta una fuente, un archivo o evidencia, detener ese punto y reportar el bloqueo. No inferir ni rellenar.
- Cada resultado debe clasificarse como Comprobado, Parcial, Pendiente, Bloqueado o No aplica, con ruta/ID/página, método, comando, salida y evidencia.
- El informe de Copilot no cierra M1 ni autoriza M2, una carga o un despliegue. La aceptación corresponde al usuario y la validación jurídica a revisión humana especializada.

La secuencia detallada, la asignación de estos cinco asuntos a los módulos y los gates de avance se documentan en la nueva entrada de 6-dic-2026 de `Bitacora.md`.

---


## Actualización de control — 1 de diciembre de 2026

Esta actualización incorpora la revisión del archivo `Cambios en leyes.ods` y los avances documentados después del registro inicial de Semana 10. Se conserva la distinción entre extracción revisada, pruebas técnicas y validación jurídica.

### Ajustes de extracción y versionado para Semana 10

| Instrumento / artefacto | Hallazgo y acción precisa | Estado |
|---|---|---|
| Ley de Establecimientos Mercantiles CDMX | El archivo revisado y chunks corresponden a 5.4, mientras que el PDF 5.7 reporta reforma al 21-ago-2026. Cotejar 5.7 con fuente oficial y actualizar fuente/versionado, texto y chunks; revisar diferencias identificadas en el ODS, en particular art. 2 fr. V (párrafo sobre causa de sanción en sellos), art. 10 fr. VIII y VIII ter (animales de compañía/distintivo), fr. XVI (cambiadores) y los demás cambios listados en el comparativo. No copiar ciegamente el comparativo sin cotejo fuente. |
| Ley de Establecimientos Mercantiles, chunks | Revisar `chunk_id=1f3c7123aebb`: separar los Transitorios Primero–Décimo Primero de los “Transitorios del Decreto”; cada transitorio de decreto debe quedar en chunk independiente, delimitado por las líneas divisorias del PDF. Verificar también art. 4 fr. XIII bis: existencia, identificador correcto y efecto jurídico de la controversia constitucional 252/2023; requiere fuente SCJN y revisión jurídica, no se cierra con la mera referencia. |
| Ley de Desarrollo Urbano del DF | La versión de trabajo 5.1 es anterior; el ODS señala 5.2 con reforma 22-jul-2026. Verificar PDF oficial y actualizar versión. Corregir extracción de encabezados de arts. 18, 60 y 90 (texto OCR “Artículo 1 8.”, “6 0.” y “9 0.”), revisar chunks `d74b1b280a0e`, `7f1faf1d2444` y `cb2bfbaa50ce`; incorporar y cotejar los transitorios ausentes del texto y chunks. |
| Ley de Cultura Cívica CDMX | La versión 2.9 no incorpora la reforma señalada del 21-ago-2026; cotejar y actualizar a 3.1 desde fuente oficial. Revisar art. 29 (encabezado), art. 31 (multa tipo C: 21–50 UMA según el ODS) y art. 32 (tabla de clasificación relacionada con fracciones del art. 29), así como transitorios y procedencia. Mantener la tabla como estructura diferenciada, no como texto lineal. |
| PDDU Cuauhtémoc | Cuadro 15: 118 actividades y 826 celdas reportadas; verificar JSON, campos, valores y nota_celda, y que CB sea admitido por esquema/DB. La extracción de 6,213 tokens se reportó cotejada contra páginas fuente sin discrepancias; conservar evidencia y distinguirla de validación jurídica. Cuadro 16 fila 3 cotejada en el ODS; página 106 pertenece a tabla y requiere procesamiento estructurado. Corregir la referencia equivocada a “Cuadro 17-B”: el PDF no contiene ese cuadro; identificar la tabla real por título, página y filas antes de crear/validar JSON. |
| PPCU Hipódromo | Tabla 20 ocupa páginas 60–61: definir campos y criterios de validación JSON (reglas completas, referencias y notas), no una instrucción genérica. Tabla 22: el ODS reporta actividades y estados revisados, 357 celdas; mantener J-25 abierto por el significado de `permitido (*)` en registro 29 y su nota. Regenerar `PPCU_Hipodromo_reviewed_chunks.json` desde el procesador productivo después de validar fuente/estructura; no regenerar embeddings ni cargar Aurora en M1. |
| JSON revisados en el ODS | Aplicar controles de JSON válido, esquema actual, IDs únicos/no vacíos, referencia a página/artículo/tabla, valores sin truncar/desplazar y `needs_review` coherente solo a los JSON concretos señalados. Registrar archivo, objeto/ID, fuente y resultado; no usar una lista genérica como sustituto del cotejo. |

### Estado actualizado de asuntos resueltos o parciales

- **J-22 — cerrado técnicamente:** la recuperación híbrida de Tabla 22 está integrada al flujo público de Lambda y generación de respuestas, con pruebas puntuales registradas en Semana 9. La captura de actividad y zonificación en frontend, la validación integral de celdas y la revisión jurídica no quedan cerradas por este cambio.
- **J-19 — parcial:** Cuadro 15 del PDDU tiene JSON estructurado reportado (118 actividades, 826 celdas) y revisión humana de extracción; el inventario total de cuadros y su validación técnica continúan pendientes.
- **Tabla 22 PPCU — revisión de contenido reportada, no cierre jurídico:** actividades y estados se reportaron revisados; J-25 sigue abierto por `permitido (*)` y la nota asociada.
- **Cuadro 17-B — referencia corregida:** no existe como cuadro en el PDF según la revisión del ODS. No debe mantenerse como entidad a validar; las filas/continuaciones deben identificarse por la tabla real y su ubicación.
- No se cierran los pendientes de versión de leyes hasta cotejar los PDF oficiales, sus metadatos y los derivados. Tampoco se consideran resueltos por esta actualización los pendientes de autenticación, logs, E2E, seguridad, evaluación, apagado de DEV ni revisión jurídica.


## 3. Pendientes de calidad jurídica y de datos

| ID | Descripción | Origen | Prioridad | Semana objetivo | Estado |
|---|---|---|---|---|---|
| J-01 | Completar las URLs reales de la Gaceta Oficial en `documentos_config.json` (20 documentos con `"fuente": "PENDIENTE: URL..."`). Buscar en `data.consejeria.cdmx.gob.mx`. | Bitácora fase 1 | Media | Post-MVP o S9 | ⬜ Abierto |
| J-02 | Limpiar manualmente bloques de índice duplicados en PPCU Hipódromo (numeración 1.1 a 8.4 repetida en 3 pasadas). | Bitácora fase 1 | Media | Post-MVP | ⬜ Abierto |
| J-03 | Verificar que la corrección del título de PDDU-Cuauhtémoc quede aplicada en el procesador y en todos los artefactos derivados. El JSON de `mvp-estancia` ya identifica el documento como “Programa Delegacional de Desarrollo Urbano de Cuauhtémoc”; la copia de `main` conserva el título incorrecto de Hipódromo. | Bitácora S3 + comparación de ramas 11-nov-2026 | Alta | S9 | 🟡 Parcial — corregido en JSON de `mvp-estancia`; falta verificar el procesador y la regeneración |
| J-04 | Confirmar que las versiones de dos documentos son correctas: Ley Orgánica de Alcaldías (v6.1 config vs v6.4 archivo) y Reglamento LEM (v2 config vs v1 archivo). | Bitácora fase 1 | Media | Post-MVP | ⬜ Abierto |
| J-05 | Validar `autoridad_ner.py` (spaCy + `es_core_news_sm`) en entorno local; confirmar que `sujetos_obligados` se llena correctamente. | Bitácora fase 1 | Media | Post-MVP | ⬜ Abierto |
| J-06 | Afinar heurística de `tipo_disposicion`: casi el 100% de fragmentos quedan `needs_review: true`. | Bitácora fase 1 | Baja | Post-MVP | ⬜ Abierto |
| J-07 | Auditar la extracción y los chunks de PPCU Hipódromo y PDDU Cuauhtémoc contra los PDF originales, comenzando por índice, jerarquía, continuidad, tablas/cuadros, páginas y procedencia. No regenerar embeddings antes de aprobar la corrección de fuentes y JSON. | Bitácora fase 1 + auditoría estática 11-nov-2026 | Bloqueante para regenerar corpus | S9 | ⬜ Abierto — auditoría inicial de JSON completada; falta cotejo visual con PDF |
| J-08 | Validar manualmente citas y vigencia jurídica de los fragmentos recuperados antes de tratarlos como fundamentos confirmados. | Bitácora S4, S5, S6, S7 | Alta | Post-MVP | ⬜ Abierto |
| J-09 | Completar evaluación semántica formal del retriever con conjunto fijo de preguntas, fragmentos esperados y criterio explícito de corrección. El Precision@5 = 40% actual es preliminar y de una sola pregunta. | Bitácora S5 | Alta | S9 si hay tiempo; si no, post-MVP | ⬜ Abierto |
| J-10 | Inventariar y clasificar todas las tablas/cuadros de los dos programas urbanos. En PPCU, la extracción textual identifica las Tablas 1–22 y 24 (no aparece Tabla 23); además de la Tabla 22, quedan 22 rótulos numerados por cotejar e integrar según su función. En PDDU, la extracción identifica Cuadros 1–17; priorizar Cuadro 15 (usos del suelo) y Cuadro 16 (normas sobre vialidad), sin omitir el inventario de los demás. Actualmente solo Tabla 22 PPCU está estructurada en `land_use_compatibility`. | Bitácora S3, S5 + inventario preliminar de extracción 11-nov-2026 | Alta | S9 | ⬜ Abierto — inventario preliminar; pendiente cotejo visual y clasificación |
| J-11 | No inferir permisos, prohibiciones ni condiciones en `land_use_compatibility`. Conservar estados literales (`permitido`, `prohibido`, `por validar`) y procedencia (archivo, páginas). | Bitácora S5 | Regla permanente | — | ✅ Activa |
| J-12 | Conservar `needs_review = true` y `pendiente_revision: true` en los 1,235 chunks y 1,369 embeddings. No filtrar automáticamente. | Bitácora S4, S5 | Regla permanente | — | ✅ Activa |
| J-13 | Revisar precisión de metadatos documentales: los programas urbanos usan secciones decimales (4.3.1) que no equivalen a artículos jurídicos tradicionales. No etiquetar automáticamente como artículo. | Bitácora S5, nota de arquitectura | Media | Post-MVP | ⬜ Abierto |
| J-14 | Revisar si la arquitectura actual de tablas es la más adecuada (múltiples tablas en PPCU y PDU Cuauhtémoc). No rediseñar ahora; solo evaluar después del MVP. | Bitácora S5, nota de arquitectura | Baja | Post-MVP | ⬜ Abierto |
| J-15 | Validar los documentos fuente y su procedencia antes de corregir derivados. Usar como referencia de trabajo la rama `mvp-estancia`; registrar SHA, versión, páginas y correspondencia entre PDF, texto extraído, texto revisado y JSON. Los PDF y archivos `*_extracted.txt` tienen el mismo contenido/identificadores en `main` y `mvp-estancia`, pero los JSON difieren entre ramas. | Auditoría GitHub 11-nov-2026 | Alta | S9 | ⬜ Abierto — archivos identificados; falta cotejo visual de PDF |
| J-16 | Corregir el JSON de chunks del PPCU Hipódromo desde el documento fuente. El archivo de `mvp-estancia` contiene 52 registros: 49 tienen menos de 120 caracteres (principalmente encabezados sin desarrollo); dos concentran 118,611 y 231,134 caracteres. El índice del original contiene apartados ausentes del JSON, entre ellos 1.8 Usos del Suelo, 1.14 Vivienda, 1.22.1, 1.22.2, 3.4.1, 3.6, 3.10 y 4.2. El registro `29.90` parece provenir de un porcentaje de la Tabla 19, no de una sección. | PPCU PDF/extracción y `PPCU_Hipodromo_reviewed_chunks.json`, auditoría 11-nov-2026 | Bloqueante para embeddings PPCU | S9 | ⬜ Abierto |
| J-17 | Auditar visual y jurídicamente la Tabla 22 PPCU antes de modificar `land_use_compatibility`. El JSON tiene 51 actividades y 357 celdas: 31 permitido, 128 prohibido y 198 por validar; 30 actividades tienen al menos una celda por validar y 28 tienen las siete zonificaciones por validar. Los 51 registros mantienen `needs_review=true`. Verificar correspondencia de columnas, símbolos, notas y páginas 80–81 del PDF; no inferir ni completar estados. | `PPCU_Hipodromo_tabla_22.json` en `mvp-estancia` + extracción, auditoría 11-nov-2026 | Bloqueante para afirmar compatibilidad | S9 | ⬜ Abierto — conteo JSON confirmado; falta cotejo visual y jurídico |
| J-18 | Inventario PPCU: 33 elementos; 21 cotejados, 10 parciales y 2 pendientes en el corte previo. Cotejos humanos 1–9 (7-dic-2026): tablas 08 y 09 e instrumentación de físico-natural, equipamiento, vialidad/transporte e infraestructura verificadas; sitios patrimoniales conserva una diferencia de representación sin corrección decidida. El usuario reporta que el JSON actual de Acciones Prioritarias contiene 56 páginas y está en el entorno local, pero ese artefacto no se ha inspeccionado ni confirmado en GitHub. La matriz de intervención/catalogación p.119 sigue sin poder leerse y se pospone a después de las 10 semanas. | 🟡 Parcial — cotejos 1–8 documentados; artefacto local y matriz pendientes |
| J-19 | PDDU: Cuadro 15 con 118 actividades/826 celdas y revisión geométrica puntual 84/84. Cotejos humanos 11–12 (7-dic-2026): notas 1 y 2 descritas como condicionantes limitadas a determinadas colonias; el cuadro de inmuebles con uso autorizado corresponde a pp. 89–93 y debe conservar completa la leyenda del Art. 26 LDUDF asociada a cada inmueble/dirección. Cotejo 10 identifica que el JSON llamado cuadro_17 agrupa ocho tablas asociadas a acciones estratégicas y requiere revisar su modelo y filas por columna. | 🟡 Parcial — revisión descriptiva incorporada; estructura del Cuadro 17 e interpretación jurídica pendientes |
| J-20 | Corregir la extracción/chunking del PDDU Cuauhtémoc. El índice original incluye 1.2.3–1.2.11, 1.3 Pronóstico, 1.4, 1.5, 4.1–4.5 y 6.1–6.2.7, ausentes del JSON actual. El JSON contiene solo 13 registros; tres superan 8,000 caracteres y el máximo alcanza 594,660. La etiqueta `1.43` no aparece como apartado en el índice: coincide con el valor estadístico `-1.43` de la página 19 y parece un falso encabezado. La sección 1.3 sí existe en el original. | PDDU PDF/extracción y `PDDU-CUAUHTÉMOC_reviewed_chunks.json`, auditoría 11-nov-2026 | Bloqueante para embeddings PDDU | S9 | ⬜ Abierto |
| J-21 | Rediseñar la segmentación de programas urbanos para respetar su jerarquía documental y unidades de sentido: título, capítulo, apartado, sección, disposición, tabla/cuadro, fila, nota y zonificación. Separar el registro fuente de la unidad vectorial; cualquier división por longitud debe conservar contexto y no cortar relaciones entre encabezados, reglas, condiciones o celdas. | Hallazgos de `legal_document_processor.py` y `generar_embeddings.py` + auditoría 11-nov-2026 | Alta | S9 | ⬜ Abierto |
| J-23 | Verificar cobertura y diversidad del retriever sobre los cinco instrumentos. La búsqueda vectorial es global, pero limita candidatos antes del reranking y no garantiza cuota ni cobertura por documento. Crear pruebas por fuente y consultas que requieran una o varias fuentes; distinguir búsqueda global de cobertura demostrada. | Auditoría estática de `retriever.py` y pruebas 11-nov-2026 | Alta | S9 | ⬜ Abierto |
| J-24 | Mantener separadas las métricas de recuperación semántica, consulta estructurada de tablas y generación de respuestas. Definir preguntas esperadas, fuentes/disposiciones correctas y revisión jurídica humana; incluir regresión para tablas y continuidad de secciones. | Protocolo de evaluación S5 + auditoría 11-nov-2026 | Alta | S9 | ⬜ Abierto |
| J-25 | Revisar el valor literal `permitido (*)` detectado en el registro 29 de `PPCU_Hipodromo_tabla_22.json`, cotejándolo con la tabla y la nota correspondiente del PDF fuente. Determinar qué representa el asterisco y adaptar, si procede, el esquema/validador de `scripts/load_land_use_compatibility.py` para admitirlo sin borrar ni reinterpretar información normativa. No convertirlo automáticamente en `permitido` ni cargar la tabla hasta resolverlo y validar el criterio. | Error de validación del cargador, 16-nov-2026: registro 29, zonificación H, estado no admitido `permitido (*)` | Alta — bloquea carga de Tabla 22 | S9 | ⬜ Abierto |

### Estado actualizado de auditoría M1 y asuntos J — 6 de diciembre de 2026

La tabla siguiente registra el estado vigente a esta fecha y prevalece sobre estados anteriores que describían la auditoría como pendiente antes del cotejo visual. Se conserva el historial de las entradas previas.

| ID | Descripción / resultado actualizado | Estado vigente |
|---|---|---|
| J-07 / J-15 | Auditoría de fuentes de los cinco instrumentos cotejada contra los PDF incorporados; quedan elementos parciales y bloqueos explícitos en PPCU. No equivale a validar vigencia jurídica. | 🟡 Parcial — M1 no cerrado |
| J-16 | Se revisaron las omisiones y fusiones de extracción PPCU y se corrigieron los artefactos identificados. La aceptación global de M1 sigue pendiente por otros elementos. | 🟡 Parcial — resultado técnico documentado |
| J-17 / J-27 | Revisión de Tabla 22 PPCU. La revisión de J-27 se reporta resuelta; conservar el registro histórico y las marcas de revisión que correspondan. No inferir estados ni afirmar validación jurídica integral. | ✅ J-27 resuelto; J-17 actualizado por la evidencia posterior |
| J-18 | Inventario PPCU: 33 elementos; 21 cotejados, 10 parciales y 2 pendientes. Tabla 23 no aparece en el PDF tras el barrido completo. La matriz de intervención/catalogación de p.119 sigue bloqueada por resolución insuficiente. | 🟡 Parcial |
| J-19 | PDDU: Cuadro 15 con 118 actividades/826 celdas y revisión geométrica puntual 84/84; Cuadro 16 revisado 5/5; Cuadro 17-B no existe como cuadro independiente. | 🟡 Parcial — inventario y aceptación global pendientes |
| J-20 / J-21 | No se declara cerrada la segmentación completa del PDDU ni el rediseño global de unidades normativas por los resultados de M1 aquí registrados. | ⬜ Pendiente de validación específica |
| J-25 | El estado literal permitido (*) requiere conservar su procedencia y la resolución específica que corresponda; no cambiarlo por inferencia. | ⬜ Mantener abierto salvo evidencia específica de cierre |
| J-26 | Actualización normativa posterior a los PDF incorporados al corpus. | ⏸️ Postergado por decisión del usuario; no actualizar versiones en esta etapa |
| J-27 | Revisión de Tabla 22 PPCU y corrección manual de la fila omitida en el artefacto de referencia. | ✅ Resuelto — conservar la fuente y el registro de revisión |
| J-28 | Corrección de legal_document_processor.py: fechas de portada, encabezados OCR, dígitos partidos, transitorios independientes y preámbulos de fracciones. Regenerados localmente los derivados LEM (343 chunks), LDU (418) y LCC (489). | ✅ Corregido y documentado — 1-dic-2026 |
| J-29 | Tabla 09 PPCU, Educación, pp.36–37: diseñar enriquecimiento semántico para valores vacíos de Establecimiento, manteniendo el campo fuente vacío y separando tipo inferido, fundamento y revisión humana. | ⬜ Pendiente de diseño; no modificar JSON hasta validar |
| J-30 | Instrumentación de imagen urbana y espacio público, p.113: conservar literalmente «Baquetas» y proponer «Banquetas» solo en un campo de normalización separado. | ⬜ Pendiente de diseño; no modificar JSON hasta validar |
| J-31 | Reestructurar la representación de `PDDU-CUAUHTÉMOC_cuadro_17.json`: el archivo agrupa ocho tablas asociadas a acciones estratégicas en páginas 98–107, además del Cuadro 17 de cuatro filas de la p.97. Separar cada tabla por acción estratégica y conservar las columnas Programa, Subprograma, Ubicación y Plazos de Ejecución; contar filas por columna y no por bandas de texto. Mantener la lista de acciones de p.105 como elemento separado. No modificar el JSON hasta presentar propuesta y recibir autorización. | Cotejo humano 10, 7-dic-2026 | Alta — afecta estructura y recuperación tabular del PDDU | M1–M5, después de los gates correspondientes | ⬜ Abierto |
| J-32 | Diseñar recuperación estructurada para la tabla del artículo 32 de la Ley de Cultura Cívica 2.9 (PDF pp. 20–21). El texto lineal conserva las filas, pero no permite garantizar consulta fiable de relaciones fila/columna. Definir extracción/representación estructurada, procedencia y pruebas de consulta; no depender solo de similitud semántica. No modificar retriever, esquema Aurora ni crear tablas nuevas sin propuesta y autorización. | Cotejo humano 14, 7-dic-2026; antecedente J-28 | Alta — afecta recuperación de tabla normativa | M3–M5, después de aceptación M1/M2 | ⬜ Abierto |

**Revisión de Acciones Prioritarias PPCU:** PR-01 a PR-09 están resueltos tras revisión humana. El JSON contiene 10 bloques, 31 acciones prioritarias y 32 contenidos de «Acción relacionada». PR-08 conserva AP-B09-01 como una sola acción y documenta los dos grupos asociados. Cline reportó 13 validaciones aprobadas. El archivo mantiene needs_review: true y estado_revision: por_validar; falta aceptación formal del usuario. No se considera validación jurídica ni autorización automática para integrar al RAG.

**Estado de M1:** avances sustanciales documentados, pero M1 permanece abierto por los elementos parciales del inventario PPCU, el cotejo de la matriz de p.119, J-29/J-30 y la aceptación formal del JSON de Acciones Prioritarias. M2 no debe comenzar hasta que M1 se cierre o sus bloqueos residuales sean aceptados expresamente.


---

## 4. Pendientes de infraestructura y operación

| ID | Descripción | Origen | Estado |
|---|---|---|---|
| I-01 | Diseñar y documentar procedimiento seguro de control de costos: qué recursos detener, cuáles conservar, cómo reconstruir. AWS Budgets y Cost Anomaly Detection activos. | Bitácora S3, sección 10 | 🟡 Parcial (scripts `dev-up/status/down` existen; falta documentar estrategia completa) |
| I-02 | Antes de apagar DEV: conservar `salida/embeddings_mvp.jsonl`, chunks fuente, JSON estructurados de tablas, y verificar que `terraform/base` permanece intacto. | Bitácora S3, S5 | ⬜ Abierto como checklist |
| I-03 | Implementar ingesta directa desde S3 (el cargador actual solo lee archivo local `salida/embeddings_mvp.jsonl`). | Bitácora S4, limitación | ⬜ Abierto |
| I-04 | Documentar en `Instructivo_operacion.md` la secuencia completa de reconstrucción de DEV: `dev-up` → `init_db.sh` → `load_embeddings.py` → pruebas → `dev-down`. | Bitácora S5 | 🟡 Parcial (mencionado, verificar completitud) |
| I-05 | Verificar que tras `dev-down` los recursos de `terraform/base` (S3, IAM) permanecen intactos. | Bitácora S3 | ⬜ Abierto como checklist recurrente |
| I-06 | Revisar que la contraseña de Aurora se recupere siempre de Secrets Manager después de reconstruir DEV (no asumir vigencia de credenciales anteriores). | Bitácora S3 | ✅ Regla documentada; verificar en cada reconstrucción |
| I-07 | Confirmar que los VPC endpoints (`bedrock-runtime`, `secretsmanager`, `logs`) siguen activos y que no hay NAT Gateway. | Bitácora S7 | ⬜ Abierto como checklist |
| I-08 | Revisar si la API sin autenticación debe mantenerse así al cierre del MVP o si se agrega un control mínimo. | Bitácora S7 | ⬜ Abierto — requiere decisión del usuario |
| I-09 | Investigar la discrepancia de Terraform en `terraform/dev`: `terraform -chdir=terraform/dev output -raw admin_test_instance_id` no devolvió valor, aunque AWS SSM confirmó `i-01c97f8252c888fa0` como `Online`. Revisar outputs declarados, estado local/backend/workspace y consistencia entre `terraform output`, el estado y los recursos activos. No editar manualmente `.tfstate` ni aplicar cambios de infraestructura sin diagnóstico y autorización. | Reconstrucción DEV y comprobación SSM, 16-nov-2026 | ⬜ Abierto |

---

## 5. Pendientes de documentación y control de versiones

### Fuente maestra y sincronización documental (regla vigente desde 16-nov-2026)

- La raíz del repositorio GitHub, rama `mvp-estancia`, es la **fuente maestra** de los documentos de control.
- Las copias de la Biblioteca del proyecto son referencias secundarias y deben mantenerse sincronizadas con GitHub; no constituyen una fuente maestra paralela.
- Toda actualización documental se realiza en GitHub y se refleja en la copia correspondiente de la Biblioteca dentro de la misma operación de trabajo. No dejar versiones divergentes ni continuar usando una copia secundaria desactualizada.
- Si se detecta una diferencia, prevalece GitHub, salvo que el usuario indique expresamente recuperar información concreta de una copia secundaria; en ese caso, integrar primero esa información en GitHub y después sincronizar la Biblioteca.
- Conservar exactamente los nombres `Bitacora.md`, `Instructivo_operacion.md`, `AGENTS.md` y `ajustes_pendientes.md`. No crear variantes activas con sufijos como `_actualizada`, `_actualizado`, `(1)` o `(2)`.
- Registrar en `Bitacora.md` las decisiones documentales relevantes.
- Los cambios documentales en GitHub generan commits en `mvp-estancia`; esta instrucción autoriza la sincronización documental solicitada, pero no autoriza cambios de código, infraestructura ni operaciones Git locales no solicitadas.


| ID | Descripción | Origen | Estado |
|---|---|---|---|
| D-01 | Revisar el diff de `.gitignore` antes de versionar. | Bitácora 10-oct | ⬜ Abierto |
| D-02 | Inspeccionar `generar_embeddings.py` y `generar_embeddings_persistente.py` antes de decidir si se versionan. | Bitácora 10-oct | ⬜ Abierto |
| D-03 | Revisar archivos de `sql/` y `scripts/` antes de commit/push. | Bitácora 10-oct | ⬜ Abierto |
| D-04 | Actualizar `README.md` con comandos de operación (validar/cargar embeddings, generar JSONL completo). | Bitácora 12-oct | 🟡 Parcial |
| D-05 | Verificar que los reportes semanales S1–S7 estén subidos a Drive. | Bitácora + link Drive | ⬜ Abierto — requiere confirmación del usuario |
| D-06 | Verificar que `scripts/probar_retriever.py` y `scripts/evaluar_semana5.py` y `scripts/diagnostico_ranking.py` estén en el repo antes de S9. | Bitácora 18-oct | ⬜ Abierto |
| D-07 | Documentar en `Instructivo_operacion.md` el procedimiento de reconstrucción de API Gateway y Lambda. | Bitácora S7, pendiente #4 | ⬜ Abierto |
| D-08 | Revisar `git diff --check` y `git status` antes de cada commit; no hacer `git add .` automático. | Regla permanente | ✅ Activa |
| D-09 | Pedir autorización expresa del usuario antes de commit/push. | Regla permanente | ✅ Activa |
| D-10 | Reestructurar y aclarar `Instructivo_operacion.md` para distinguir la prueba temporal con `PGPASSWORD` de la actualización persistente de `.pgpass` mediante `PGPASSFILE`. Documentar paso a paso la recuperación de la contraseña vigente desde Secrets Manager, la actualización segura del archivo (formato y permisos), la comprobación de conexión y el uso posterior de los cargadores. | Incidencia de autenticación y reconstrucción DEV, 16-nov-2026 | ⬜ Abierto |
| D-11 | Actualizar y reorganizar `Instructivo_operacion.md` como guía integral de reconstrucción de DEV, incluyendo la renovación y propagación de identificadores dinámicos de AWS después de destruir y recrear el entorno. Documentar cómo recuperar y verificar los valores vigentes (ARN del secreto de Aurora, endpoint de Aurora, ID de instancia EC2, endpoint/ID de API Gateway y otros recursos efímeros), cómo comprobar que Terraform actualiza las referencias dependientes —en particular `secretsmanager:GetSecretValue` en la política IAM de Lambda— y cómo refrescar la configuración del frontend y los pasos de operación. Aclarar que Lambda no conserva ni actualiza automáticamente el ARN del secreto: Terraform define la referencia mediante `aws_rds_cluster.aurora.master_user_secret[0].secret_arn`; tras una reconstrucción debe verificarse que la política aplicada autorice el ARN nuevo. Diferenciar recursos persistentes de `terraform/base` y recursos efímeros de `terraform/dev`, sin asumir que todos los identificadores permanecen iguales. | Error E2E `AccessDeniedException` por ARN anterior en IAM, reconstrucción DEV, 16-nov-2026 | ⬜ Abierto |

---

## 6. Pendientes post-MVP (trabajo futuro — NO implementar ahora)

Estos pendientes provienen del documento `Alcance_y_limitaciones_Proyecto_Ismael.docx`, columna "Dejarás para después de la semana 10", y de decisiones de la bitácora. **No se implementan durante el MVP.** Si el usuario los solicita, se registran aquí y se recuerda que están fuera de alcance.

| ID | Descripción | Origen |
|---|---|---|
| F-01 | Integración con WhatsApp Business (Meta Cloud API) + FSM de AgentesMX. | Alcance + Bitácora fase 3 |
| F-02 | Panel administrativo para abogados y líderes vecinales. | Alcance |
| F-03 | Sistema de seguimiento de denuncias (hitos, notificaciones SES/SNS). | Alcance |
| F-04 | Alta disponibilidad Multi-AZ y plan formal de continuidad/recuperación ante desastres. | Alcance |
| F-05 | WAF + Shield y Object Lock para retención de evidencia legal. | Alcance |
| F-06 | Optimización de costos vía modelo escalonado (Haiku/Sonnet) y prompt caching. | Alcance |
| F-07 | Separación de ambientes staging/producción en Terraform (más allá de base/dev). | Alcance |
| F-08 | Reindexado por lotes con instancias EC2 Spot. | Alcance |
| F-09 | Conjunto completo de alarmas en CloudWatch (más allá de logs básicos). | Alcance |
| F-10 | Ampliar corpus más allá de los 5 instrumentos actuales (incorporar los 15 documentos restantes ya procesados). | Bitácora S1 |
| F-11 | Nuevas tablas `legal_tables`, `legal_table_rows`, `legal_embeddings` (esta última ya existe; las otras no crear sin validación). | Bitácora S3 |
| F-12 | Rediseño de arquitectura de tablas/cuadros normativos (múltiples tablas en PPCU y PDU Cuauhtémoc). | Bitácora S5 |
| F-13 | Migración a `mx-central-1` (región de México). | Bitácora fase 5 |
| F-14 | Simulacro de failover. | Bitácora fase 5 |
| F-15 | Ampliar la política de observabilidad y telemetría para producción: conservar logs operativos por un periodo superior a los 14 días del MVP; evaluar 90 días como retención inicial, sujeta a costos, finalidad y obligaciones aplicables. | Decisión del usuario, 10-nov-2026 |
| F-16 | Diseñar un registro de interacción para analítica de uso y perfilado agregado del usuario principal. En producción se requerirá registrar las preguntas y respuestas, además de metadatos técnicos mínimos (por ejemplo, sistema operativo, navegador y tipo de dispositivo derivados del User-Agent). Separar estos registros de los logs operativos de API Gateway/Lambda. | Decisión del usuario, 10-nov-2026 |
| F-17 | Diseñar e implementar, después del MVP, un procedimiento controlado para actualizar los textos fuente de las leyes cuando se publiquen reformas (por ejemplo, las reformas recientes a la Ley de Cultura Cívica). El procedimiento debe detectar/recibir avisos de cambios en fuentes oficiales; identificar decreto, publicación y fecha de entrada en vigor; descargar y archivar el texto oficial con URL, fecha de consulta y hash; comparar la versión anterior y la reformada; actualizar PDF fuente, texto extraído/revisado, metadatos y chunks; regenerar embeddings y actualizar tablas estructuradas únicamente cuando la reforma las afecte; ejecutar pruebas de regresión de recuperación y respuestas/citas; obtener revisión jurídica humana; conservar versiones anteriores y trazabilidad; y desplegar/cargar la nueva versión de forma controlada con rollback. No actualizar ni marcar normativa como vigente automáticamente sin verificación oficial y revisión jurídica. | Necesidad identificada por el usuario, 29-nov-2026 |
| F-18 | Obtener y cotejar una versión legible del texto original de la matriz PPCU «Niveles de intervención por calidad de catalogación» (PDF p.119). Identificar la fuente original o reproducción de mejor calidad; verificar encabezados, columnas, filas y valores sin completar por inferencia. Mantener el asunto fuera del cronograma de 10 semanas y no sustituir el PDF del corpus sin autorización. | Cotejo humano 9, 7-dic-2026 |

### 6.1 Ajustes de producción: seguridad, operación y calidad

| ID | Descripción | Origen / criterio |
|---|---|---|
| P-01 | Revisar y ajustar el throttling de API Gateway con datos de operación real y pruebas de carga. Partir del valor de referencia del MVP (5 req/s, burst 10), sin asumir que será adecuado para producción. | Acuerdo del usuario 10-nov-2026 |
| P-02 | Instrumentar en CloudWatch el seguimiento operativo del API y sus dependencias: volumen de solicitudes, respuestas 429 por throttling, errores 4xx/5xx, latencia, fallos y señales de saturación/capacidad. Definir métricas, dashboards y alarmas según necesidades y costos. | Acuerdo del usuario 10-nov-2026; ampliar F-09 |
| P-03 | Diseñar un proceso escalable y versionado de evaluación de calidad para el corpus legal completo (más de 20 instrumentos). Mantener un conjunto de referencia con preguntas por instrumento, materia y tipo de consulta; fuentes y disposiciones esperadas; casos sin evidencia suficiente; criterios de relevancia; y revisión humana de respuestas/citas. Reportar resultados globales y desglosados por instrumento, además de pruebas de regresión cada vez que se incorpore o actualice normativa. | Acuerdo del usuario 10-nov-2026 |
| P-04 | Definir control de versiones y trazabilidad entre versión del corpus, documentos normativos, chunking, embeddings, configuración del retriever, prompt y conjunto de evaluación, para que las comparaciones de calidad sean reproducibles. | Derivado de P-03 |
| P-05 | Establecer política de telemetría para operación posterior al MVP: datos recolectados, finalidad, minimización, anonimización, acceso, retención y mecanismo de información/consentimiento cuando corresponda. Mantener separados los logs operativos y los datos etiquetados para evaluación. | S9-11; acuerdo del usuario 10-nov-2026 |

### Requisitos de diseño para F-15 y F-16 (posterior a Semana 10)

- **Retención:** tomar 90 días como hipótesis inicial para logs operativos y telemetría; confirmar el plazo definitivo con un análisis de costos, finalidad y obligaciones legales. La retención de 14 días se mantiene como configuración del MVP, salvo cambio aprobado dentro de su alcance.
- **Contenido de interacción:** conservar pregunta y respuesta solo en un repositorio de telemetría diseñado para ese propósito; no incorporarlas indiscriminadamente a los access logs de API Gateway ni a los logs generales de Lambda.
- **Metadatos técnicos:** evaluar captura de sistema operativo, navegador, versión mayor y categoría de dispositivo. Preferir atributos derivados y normalizados del User-Agent; evitar conservar el User-Agent completo si no es necesario. No recolectar huella digital del dispositivo.
- **Perfilado:** definir qué significa “usuario principal”, qué preguntas de producto se quieren responder y qué decisiones se tomarán con esos datos. Priorizar estadísticas agregadas y cohortes; no inferir atributos personales sensibles.
- **Minimización y seudonimización:** evitar nombres, correos, teléfonos, direcciones, identificadores publicitarios, IP completa y otros datos personales si no son indispensables. Usar identificadores seudónimos y separar cualquier dato de contacto que eventualmente se requiera.
- **Transparencia y control:** antes de activar la captura de preguntas/respuestas, revisar el aviso de privacidad, la finalidad, la base de tratamiento/consentimiento que corresponda, los mecanismos para ejercer derechos y el plazo de conservación conforme al marco mexicano aplicable.
- **Seguridad:** definir cifrado en tránsito y en reposo, acceso por roles y mínimo privilegio, auditoría de accesos, eliminación al vencer la retención y tratamiento de solicitudes de eliminación. No registrar credenciales, tokens, secretos ni encabezados de autorización.
- **Separación de datos:** mantener diferenciados (a) logs operativos y de seguridad, (b) contenido de conversaciones para analítica y (c) dataset de evaluación jurídica/RAG, que debe ser versionado, controlado y etiquetado por separado. Las conversaciones reales no se convierten automáticamente en benchmark.
- **Gobernanza:** documentar esquema, responsables, permisos, retención por tipo de dato, anonimización/agregación y procedimiento de respuesta a incidentes antes del despliegue productivo.

**Alcance:** F-15 y F-16 son requisitos de producción posteriores al cierre de Semana 10. No autorizan almacenar preguntas/respuestas durante el MVP ni ampliar ahora los campos de CloudWatch. Su implementación requiere diseño técnico y revisión de privacidad específicos, además de autorización del usuario.

---

## 7. Decisiones que NO deben revertirse

| ID | Decisión | Origen |
|---|---|---|
| DEC-01 | Corpus MVP = 5 instrumentos (no 2-3, no 20). | Bitácora S3 |
| DEC-02 | Rama de trabajo = `mvp-estancia` (no `main`). | Bitácora S2 |
| DEC-03 | `terraform/base` persistente + `terraform/dev` efímero. | Bitácora S3 |
| DEC-04 | Embeddings = `amazon.titan-embed-text-v2:0`, 1024 dimensiones. | Bitácora S4 |
| DEC-05 | Generación = Claude Sonnet 4.6, `us.anthropic.claude-sonnet-4-6`. | Bitácora S6 |
| DEC-06 | Un solo modelo generativo (sin escalonamiento Haiku/Sonnet). | Alcance |
| DEC-07 | No duplicar el sistema de chunking; reutilizar `legal_document_processor.py`. | Bitácora S3 |
| DEC-08 | Corregir metadatos en el procesador, no en el JSON de salida. | Bitácora S3 |
| DEC-09 | Conservar `needs_review` / `pendiente_revision`. | Bitácora S4, S5 |
| DEC-10 | No inferir permisos/prohibiciones en tablas de uso de suelo. | Bitácora S5 |
| DEC-11 | No crear `legal_tables` ni `legal_table_rows` sin validación previa. | Bitácora S3 |
| DEC-12 | No regenerar embeddings si el artefacto correcto existe. | Bitácora S3 |
| DEC-13 | API sin autenticación es limitación conocida del MVP, no apta para producción; la autenticación se programa para Semana 10. | Bitácora S7 + acuerdo 10-nov-2026 |
| DEC-14 | Throttling inicial de referencia para las pruebas del MVP: 5 solicitudes por segundo y burst 10; no constituye dimensionamiento definitivo para producción. | Acuerdo del usuario 10-nov-2026 |
| DEC-15 | La evaluación de calidad comienza con el corpus MVP de cinco instrumentos, pero el diseño del proceso debe poder escalar al corpus legal completo (más de 20 instrumentos), con resultados por instrumento y pruebas de regresión. | Acuerdo del usuario 10-nov-2026 |

---

## 8. Datos consultados al usuario (registro)

Este apartado documenta los datos que faltaron y que se preguntaron al usuario, junto con la respuesta, para evitar preguntar lo mismo dos veces.

| Fecha | Dato faltante | Respuesta del usuario |
|---|---|---|
| (por registrar) | Estructura del frontend (vanilla vs framework) | Pendiente de definir en S8 |
| (por registrar) | Formato de presentación de citas en UI | Pendiente de definir en S8 |
| (por registrar) | ¿Mostrar `pendiente_revision` al usuario final? | Pendiente de definir en S8 |
| 10-nov-2026 | ¿Cuándo abordar autenticación de la API? | Incorporarla en Semana 10; no adelantarla a Semana 9. |
| 10-nov-2026 | ¿Qué throttling adoptar para pruebas y cómo tratarlo en producción? | Usar 5 req/s y burst 10 como punto de partida del MVP; en producción observar comportamiento mediante CloudWatch y ajustar con datos reales y pruebas de carga. |
| 10-nov-2026 | ¿Cómo plantear la evaluación de calidad ante la ampliación del corpus? | Recuperar ahora la evaluación con los cinco instrumentos del MVP, diseñándola desde el inicio para escalar a más de 20 instrumentos y permitir análisis por instrumento y regresiones. |

---

## 9. Historial de pendientes cerrados
| J-22 | Integración de recuperación estructurada de Tabla 22 PPCU en el flujo público de Lambda y generación de respuestas. | Semana 9 — 24-nov-2026 | Commit `1a138f7de8cee5a4cd83b2a06eac6205e0e13feb`; consulta puntual con `activity`/`zonification` por API y consulta general desde CloudFront reportadas como probadas. No cierra validación jurídica ni captura de parámetros en frontend. |

| ID | Descripción | Cerrado en | Evidencia |
|---|---|---|---|
| — | Preprocesamiento y chunking del corpus | Semana 1–2 | `legal_document_processor.py`, 1,235 chunks |
| — | Infraestructura base AWS (VPC, subredes, S3, IAM) | Semana 2 | `terraform/base`, `Apply complete!` |
| — | Aurora PostgreSQL Serverless v2 + pgvector | Semana 3 | `psql` verificado, `vector 0.8.2` |
| — | Separación `terraform/base` y `terraform/dev` | Semana 3 | `dev-up/down/status` probados |
| — | Carga de 1,235 chunks y 1,369 embeddings | Semana 4 | `salida/embeddings_mvp.jsonl` cargado |
| — | Retriever híbrido + `land_use_compatibility` (Tabla 22) | Semana 5 | 357 celdas cargadas, pruebas documentadas |
| — | Generación de respuestas con citas | Semana 6 | Commit `85d7377`, 6 pruebas offline |
| — | Backend serverless + API Gateway | Semana 7 | Endpoint `https://1zhgtujka8.execute-api.us-east-1.amazonaws.com/consulta` |
| — | Frontend web estático, S3 privado, CloudFront y CORS de API Gateway | Semana 8 | URL `https://d3oqt1m39hvkdh.cloudfront.net`; distribución `E34XFAO1L3C0JJ`; prueba pública confirmada por el usuario |
| — | Corrección del endpoint en el `config.js` publicado | 16-nov-2026 | Objeto S3 de 102 bytes actualizado; CloudFront devolvió HTTP 200 y contenido coincidente con el local, ETag `7cecceb9efc8ed7e399a2cde9ff2630d`; no se invalidó la distribución |
| S9-14 | Recuperación híbrida de Tabla 22 conectada al flujo público de Lambda | 24-nov-2026 | Commit `1a138f7de8cee5a4cd83b2a06eac6205e0e13feb`; consulta puntual por API y consulta general desde CloudFront comprobadas. La captura de parámetros en UI sigue pendiente en S9-16 |

---

### Cotejos humanos con resultado confirmado — 7 de diciembre de 2026

Los siguientes resultados se registran como resueltos en cuanto al cotejo humano descrito; no equivalen a aceptación global de M1 ni a revisión jurídica:

| ID | Resultado cerrado | Evidencia / límite |
|---|---|---|
| CH-01 | PPCU Tabla 08: «Sinaloa s/Nuevo» coincide con el PDF. | Confirmación visual del usuario, p.35. |
| CH-02 | PPCU Tabla 09: dos filas y correspondencias Cámara de Comercio–Guanajuato #69 y Amado Nervo–Bajío #307; «Choapan» correcto. | Confirmación visual del usuario, pp.36–37. |
| CH-03 | Fragmento de Operación Hidráulica corresponde a la celda anterior del subprograma Mejoramiento Ambiental. | Confirmación visual del usuario, pp.111–112. |
| CH-04 | Equipamiento: una celda contiene dos acciones y una instrumentación; la nota del JSON es correcta. | Confirmación visual del usuario, p.112. |
| CH-05 | Vialidad y transporte: extracción correcta. | Confirmación visual del usuario, p.112. |
| CH-07 | Infraestructura: textos completos. | Confirmación visual del usuario, p.114. |
| CH-11 | PDDU Cuadro 15: contenido y alcance descriptivo de notas 1 y 2 aclarados. | Confirmación del usuario; revisión jurídica del efecto normativo sigue pendiente. |
| CH-12 | PDDU inmuebles con uso autorizado: páginas 89–93; conservar la leyenda completa del Art. 26 por inmueble/dirección. | Confirmación del usuario y correspondencia con metadatos del JSON. |
| CH-13 | LEM 5.4: chunk 7605c19b4822 existe con artículo 4/fracción XIII e incorpora XIII bis, ter y quáter; J-28 sí regeneró y publicó chunks. | Verificado en GitHub, commit f11866baabecb8f2907364f799b3b72307d51810; archivo actual 343 chunks. |

**No cerrados:** CH-06 (diferencia de representación sin decisión de cambio), CH-08 (archivo de 56 páginas reportado en local, no inspeccionado/versionado), CH-09 (pospuesto; F-18), CH-10 (J-31) y CH-14 (J-32).

## 10. Próxima acción

### Actualización de estado — 24 de noviembre de 2026

- **Recuperación híbrida:** desplegada en `todo-derecho-vecino-api`, con Lambda `LastUpdateStatus: Successful`. Commit de código: `1a138f7de8cee5a4cd83b2a06eac6205e0e13feb`.
- **Prueba API:** una consulta puntual de compatibilidad respondió HTTP 200 con una invocación real autorizada de Bedrock; esa autorización fue de una sola consulta y ya se consumió.
- **Prueba CloudFront:** una consulta general explícita de Tabla 22 fue respondida correctamente según confirmación del usuario. La matriz presentada quedó truncada y no se considera exhaustiva.
- **Parámetros de compatibilidad:** revisión estática de `script.js` y `config.js` en GitHub realizada el 25-nov-2026 (commit `e822fe7`). No se observó incompatibilidad en la petición general ni en el procesamiento de `answer`, `citations`, `limitations` y `status`. La UI continúa enviando solo `{question}`, por lo que la consulta puntual requiere implementar captura de `activity` y `zonification`. Ver S9-16.
- **Pruebas automatizadas:** se reportaron 119 pruebas offline/unitarias aprobadas; no son pruebas reales contra AWS ni invocaciones de Bedrock.
- **CloudWatch:** logs básicos de Lambda comprobados, retención de 14 días y eventos REPORT. La correlación específica de éxito/fallo y la inspección de todos los campos registrados permanecen pendientes.
- **IAM:** revisión esencial realizada. Lambda resultó acotada en la revisión; el rol Terraform tiene permisos amplios y puede modificar su propia política; el grupo `Admin-V3` otorga `AdministratorAccess` a `Administrator-V3`. No se modificaron permisos.
- **Cierre S9:** todavía no procede. Permanecen abiertos, entre otros, el diagnóstico HTTP 500, la verificación efectiva del throttling, el benchmark y métricas, la rúbrica humana, la inspección de contenido de logs y la política mínima de privacidad.
- **Siguiente prioridad:** decidir el diseño de mínimo privilegio para despliegue sin perder acceso administrativo; después completar las pruebas E2E pendientes y el registro documental. No cambiar políticas ni ejecutar pruebas reales de Bedrock sin autorización expresa.

### Incidencia prioritaria registrada el 23-nov-2026

1. Revisar CloudWatch de `todo-derecho-vecino-api` para identificar las excepciones de las dos consultas que devolvieron `Internal Server Error`. La corrección de `top_k` ya está desplegada y Lambda figura activa, pero aún no se ha verificado la causa de esos 500.
2. La integración estructurada de Tabla 22 en Lambda ya fue desplegada y probada en escenarios puntuales el 24-nov-2026. No repetir su implementación. Mantener pendiente la auditoría de cobertura, procedencia, notas, metadatos de citas y correspondencia de todas las celdas con el PDF original; no modificar datos ni marcas de revisión sin autorización.
3. Completar S9-16: diseñar e implementar en el frontend la captura explícita de actividad y zonificación para consultas puntuales. El frontend actual envía solo `{question}`; no inferir los parámetros ni presentar una consulta semántica como sustituto de la consulta estructurada.
4. Ampliar las pruebas E2E con casos válidos, evidencia insuficiente y errores técnicos. Distinguir las pruebas offline/unitarias de las pruebas reales en AWS. Cualquier nueva invocación real de Bedrock requiere autorización expresa; la autorización de una consulta del 24-nov-2026 ya fue consumida.

La siguiente tarea de auditoría documental PPCU se realizará con un agente de programación en VS Code (Kilo Code o GitHub Copilot), con AWS apagado. El agente trabajará primero sobre el PPCU Hipódromo y no pasará al PDDU hasta cerrar y validar esta auditoría inicial.

1. Confirmar rama `mvp-estancia`, consultar `git status` y `git diff`; no descartar, sobrescribir ni incluir cambios locales ajenos a esta tarea. No ejecutar Terraform ni comandos que activen AWS.
2. Identificar y registrar SHA, tamaño, páginas y procedencia de `leyes_cdmx/PPCU_Hipodromo.pdf`, `PPCU_Hipodromo_extracted.txt`, `PPCU_Hipodromo_reviewed.txt` (si existe), `PPCU_Hipodromo_reviewed_chunks.json` y `PPCU_Hipodromo_tabla_22.json`. No usar `main` como fuente de trabajo ni mezclar archivos entre ramas.
3. Abrir el PDF original y cotejar visualmente el índice (inicialmente páginas 2–3, verificando la numeración real del visor) con los encabezados del texto extraído, texto revisado y JSON. Crear una matriz de correspondencia con: número de sección, título literal, página impresa, página PDF, presencia en cada derivado y observaciones.
4. Identificar y clasificar todos los rótulos de tablas/cuadros que aparezcan en el PDF. Registrar número, título literal, página(s), continuidad, notas, encabezados y si el contenido es tabla, figura, mapa o cuadro. Investigar expresamente la aparente ausencia de Tabla 23 y cualquier diferencia con el inventario preliminar de extracción; no dar por confirmado el total hasta recorrer el documento.
5. Entregar un informe de auditoría PPCU con evidencia de página y una lista priorizada de defectos. Distinguir errores confirmados, sospechas y puntos que requieren criterio jurídico. No corregir ni completar valores normativos por inferencia.
6. En esta primera fase no modificar el PDF original, el JSON de chunks, el JSON de Tabla 22, los embeddings, SQL ni el procesador. Primero presentar la matriz e informe para validación del usuario. Después de esa validación, proponer correcciones concretas y aplicarlas únicamente con autorización.
7. Una vez aprobado el inventario, cotejar la Tabla 22 página por página, incluidas filas, columnas, símbolos, notas y zonificaciones; mantener `por validar` y `needs_review=true` donde no exista evidencia inequívoca.
8. Solo después de cerrar el PPCU, repetir el mismo método para el PDDU Cuauhtémoc; luego corregir extracción/JSON, rediseñar chunking, regenerar embeddings e integrar recuperación estructurada, siguiendo los pendientes J-19 a J-24.

El agente debe trabajar paso a paso, mostrar archivos y diferencias antes de editar, y esperar aprobación humana para cambios de contenido legal. No hacer commit/push desde VS Code salvo autorización expresa; la actualización documental de este archivo se realiza por la sincronización maestra aprobada por el usuario.

### Criterios de aceptación de la auditoría de fuentes

- Cada PDF tiene versión, SHA, número de páginas y procedencia identificados.
- El índice y la secuencia de secciones de cada programa están cotejados contra el original.
- Cada tabla/cuadro tiene número, título, páginas y clasificación funcional.
- Cada celda estructurada conserva el valor literal del original, su nota y su página; las dudas permanecen como `por validar`.
- No existen chunks vacíos o de solo encabezado usados como evidencia, ni chunks gigantes sin segmentación semántica.
- No se generan embeddings a partir de fuentes o JSON cuya integridad no haya sido validada.
- La auditoría no equivale a validación jurídica de vigencia o aplicabilidad; esta requiere revisión especializada.

### Estado de ejecución

- Pruebas unitarias offline anteriores: 35 aprobadas, 1 warning de compatibilidad de pytest; sin fallos.
- Pruebas relacionadas con la integración híbrida reportadas el 24-nov-2026: 119 aprobadas en ocho archivos; suite offline/unitaria con mocks, no prueba E2E contra AWS.
- Estado AWS (23-nov-2026): se desplegó la corrección `top_k = body.get("top_k", 5)` en `todo-derecho-vecino-api`; Lambda quedó `State Active` y `LastUpdateStatus Successful`. Esto confirma el despliegue de esa versión, pero no acredita por sí solo que las consultas E2E estén resueltas ni el estado de todos los recursos DEV.
- Auditoría estática inicial de JSON: realizada el 11-nov-2026; los hallazgos J-16, J-17 y J-20 siguen abiertos hasta cotejo visual con los PDF.
- No regenerar embeddings, modificar SQL, cargar datos ni levantar AWS antes de completar los pasos previos y recibir autorización.

### Actividades complementarias de Semana 9 (después de validar la auditoría documental)

Una vez completada y validada la auditoría de las fuentes PPCU y PDDU, continuar con estas actividades:

1. **S9-07 — Inspección de logs:** revisar Lambda y API Gateway para determinar qué datos de las consultas se registran. Mantener separados los logs operativos y el contenido de las conversaciones; no incorporar preguntas ni respuestas completas a los logs operativos.
2. **S9-08 a S9-10 — Evaluación:** proponer y validar un conjunto fijo de preguntas para los cinco instrumentos del corpus MVP, con fuentes y disposiciones esperadas, criterios de relevancia y revisión humana. Separar las métricas de recuperación, generación de respuestas y calidad de citas. No presentar los resultados del MVP como representativos de un corpus futuro de más de 20 instrumentos.
3. **S9-11 — Telemetría y privacidad:** definir finalidades, datos mínimos, acceso, retención y tratamiento de información antes de conservar consultas reales. Mantener separados los logs operativos, los datos de analítica y el conjunto de evaluación jurídica.
4. **Throttling:** utilizar 5 solicitudes por segundo y burst 10 como referencia inicial para pruebas, verificando primero la configuración real. No asumir que esos valores son adecuados para producción.
5. **Autenticación:** mantener la autenticación de la API como pendiente de Semana 10 (S10-08), sin adelantar su implementación ni modificar el alcance sin autorización.

Estas actividades también deben ejecutarse paso a paso, con validación del usuario antes de realizar cambios.

## Diferencias locales pendientes de conciliación y antecedentes conservados — 6 de diciembre de 2026
La sección y tabla remotas anteriores permanecen vigentes como estructura principal. Los registros locales que siguen se conservan con su fecha y procedencia; no reemplazan ni reabren estados remotos. Las diferencias que requieren decisión humana se mantienen explícitas.

### Filas del registro local anterior conservadas íntegramente (corte local previo)
Las filas se reproducen sin cambiar texto ni estado; incluyen dos entradas locales con el identificador J-25. Se conservan como antecedente y no como una nueva asignación de IDs.

| ID | Descripción | Origen | Prioridad | Semana objetivo | Estado |
|---|---|---|---|---|---|
| J-17 | Auditar visual y jurídicamente la Tabla 22 PPCU antes de modificar `land_use_compatibility`. El JSON tiene 78 actividades y 546 celdas: 136 permitido, 13 permitido (*), 2 permitido (**), 1 por validar, 394 prohibido. 78 actividades x 7 zonificaciones (H, HC, HO, HM, HCS, E, EA). Sincronización de `land_use_compatibility` en Aurora completada. | `PPCU_Hipodromo_tabla_22.json` en `mvp-estancia` + extracción, auditoría 11-nov-2026 | Cerrado — 26-nov-2026 | J-17 cerrado: Aurora `land_use_compatibility` sincronizada con 78 actividades / 546 celdas. Conteo verificado: 546 filas. 51/357 conservado como antecedente histórico. |
| J-19 | Inventariar y estructurar los cuadros del PDDU Cuauhtémoc. La extracción identifica Cuadros 1–17; no existe actualmente un JSON estructurado de cuadros en `leyes_cdmx` en la rama `mvp-estancia`. Clasificar cada cuadro por función y priorizar Cuadro 15 (usos del suelo) y Cuadro 16 (normas de ordenación sobre vialidad). | PDDU PDF/extracción + árbol Git de `mvp-estancia`, auditoría 11-nov-2026 | Alta | S9 | 🟡 Parcial — 26-nov-2026: inventario completo (`inventario_cuadros_PDDU.md`); Cuadro 15 validado visualmente celda por celda; inmuebles (pp. 89–93), Cuadro 16 y Cuadro 17 recuperados y validados literalmente (`tests/pddu_cuadros_texto_parser.py`, `tests/validacion_cuadros_texto.py`, informe `auditoria_PDDU_cuadros.md`). Pendiente: revisión humana de filas de continuación del Cuadro 17-B (celdas fusionadas), Cuadros 1–14 (estadísticos) y Anexo de Patrimonio Cultural (pp. 124–315) |
| J-22 | Integrar la recuperación estructurada de tablas al flujo de consulta. `retrieve_land_use()` existe de forma independiente y consulta Tabla 22, pero no está conectada al flujo `lambda_handler` → `answer_question()`. La revisión del código de `mvp-estancia` del 23-nov-2026 confirma que Lambda solo ejecuta `retrieve()` (búsqueda semántica); `retrieve_land_use()` usa `psql`/`PGPASSFILE` y túnel local, por lo que no es reutilizable tal cual en Lambda. Implementar una vía estructurada compatible con Aurora/Secrets Manager, integrar sus resultados al contexto y a las citas de `answer_question()`, y probar actividades y zonificaciones sin inferir valores. | Auditoría estática 11-nov-2026 y revisión de `lambda_function.py`, `retriever.py` y `generar_respuesta.py` en `mvp-estancia`, 23-nov-2026 | Alta — afecta respuestas de compatibilidad de uso de suelo | S9 | 🟡 Parcial — 27-nov-2026 (J-22): integración local completada y probada sin AWS/Aurora. Registro `INSTRUMENTOS_ESTRUCTURADOS` en `retriever.py` (PPCU Tabla 22 y PDDU Cuadro 15, con CB y sin HCS en el Cuadro 15); `resolve_instrumento()` enruta zonas exclusivas (CB→PDDU, HCS→PPCU) y conserva el instrumento por defecto PPCU cuando no se indica; SQL de `land_use_compatibility` parametrizado por `documento_id`/`tabla_id` (nunca mezcla instrumentos); `retrieve_hybrid()` acepta `instrumento` y etiqueta cada fila con documento/tabla/instrumento; `generar_respuesta.py` deriva `cita_legal` y `articulo` del instrumento etiquetado (fallback PPCU para filas previas); `lambda_function.py` acepta campo opcional `instrumento` en el body. Validación local del Cuadro 15 (`load_land_use_compatibility.py --cuadro-15`): 118 filas, 826 celdas, 283 permitido / 543 prohibido, 10 notas conservadas; la carga está RECHAZADA por diseño: la tabla actual no admite CB ni conserva `notas_celda`, y el Cuadro 15 requiere su propia estrategia de `alias_busqueda` (el JSON recuperado no lo trae). Continuación 27-nov-2026: `_get_nota()` transmite `notas_celda` por zonificación (formato Cuadro 15); `retrieve_hybrid()` rechaza de forma controlada combinaciones instrumento/zonificación incompatibles antes de consultar la base. DDL y plan de carga propuestos (no ejecutados) en `propuesta_carga_cuadro15.md`. Pruebas: `tests/test_retriever_multi_instrumento.py` (25), `tests/test_load_land_use_compatibility_cuadro15.py` (4) + regresión completa en verde. Pendiente de autorización: cambios de esquema en Aurora (CHECK de zonificación con CB, columna para notas, alias del Cuadro 15), carga de datos, despliegue de Lambda y actualización del frontend |
| J-25 | Revisión humana de `alias_busqueda` para el Cuadro 15 del PDDU Cuauhtémoc antes de su carga a Aurora: el JSON recuperado no trae aliases y el matching estructurado los usa. La propuesta de carga (`propuesta_carga_cuadro15.md`) sugiere iniciar con `[actividad_original]` y añadir sinónimos con revisión jurídica. | Continuación J-22, 27-nov-2026 | Alta — condiciona la carga del Cuadro 15 | S9–S10 | ⬜ Abierto |
| J-26 | Correcciones de integridad y vigencia detectadas en la validación de las tres leyes (27-nov-2026): (1) LDU 5.1 — encabezados de los artículos 18, 60 y 90 con dígitos partidos por OCR ("1 8", "6 0", "9 0") en reviewed/extracted; el contenido está en chunks pero con metadato `articulo` del artículo previo, por lo que la cita por artículo falla; además el reviewed omite las pp. 61–69 del PDF (transitorios de los decretos de reforma). (2) LCC 2.9 — existe reforma publicada en la G.O. CDMX el 21-ago-2026 (arts. 31, 32/cuadro, relativo al 29 fracc. III/IV) posterior al corte declarado del corpus (10-abr-2026): actualizar versión o justificar corte. (3) LEM 5.4 — registrar la invalidez del art. 4, fracción XIII bis (Controversias Constitucionales 252–256/2023) y confirmar que no haya reformas de 2026 sin incorporar. Correcciones en el procesador/fuente y actualizaciones de versión requieren autorización; no se modificó reviewed.txt. Evidencia y URLs en `Bitacora.md` (27-nov-2026). | Validación integral con pymupdf + búsqueda en fuentes oficiales (PAOT/Gaceta Oficial CDMX), consultadas 27-nov-2026 | Alta — afecta citas y vigencia de fundamentos | S9–S10 | ⏸ Postergado por decisión del usuario (1-dic-2026): trabajar exclusivamente con las versiones de los PDF ya presentes en el corpus; no incorporar reformas posteriores, no sustituir documentos, no modificar fechas ni metadatos para simular vigencia. Más adelante se diseñará un mecanismo para agregar y gestionar actualizaciones normativas. — 1-dic-2026: reconfirmado en la revisión integral M1 y ampliado con dos reformas posteriores al corte del corpus: (a) LEM 5.4 — adición publicada en la G.O. CDMX el 23-jul-2026 (compilación PAOT `paot.org.mx/centro/leyes/df/pdf/2026/LEY_ESTABLECIMIENTOS_MERCANTILES_CDMX_23_07_2026.pdf`, snippet "10 Adición publicada en la GOCDMX el 23 de julio de 2026"); (b) LDU 5.1 — decreto que reforma el art. 59 publicado en la G.O. CDMX el 22-jul-2026 (`data.consejeria.cdmx.gob.mx/portal_old/uploads/gacetas/ea479ed4b3e22bbbb3081b060f74550e.pdf`). La LCC 2.9 conserva el pendiente ya registrado (decreto 21-ago-2026, arts. 31, cuadro del 32 y relativo del 29 fracc. III/IV). Ver también J-28. |
| J-25 | Revisar el valor literal `permitido (*)` detectado en el registro 29 de `PPCU_Hipodromo_tabla_22.json`, cotejándolo con la tabla y la nota correspondiente del PDF fuente. Determinar qué representa el asterisco y adaptar, si procede, el esquema/validador de `scripts/load_land_use_compatibility.py` para admitirlo sin borrar ni reinterpretar información normativa. No convertirlo automáticamente en `permitido` ni cargar la tabla hasta resolverlo y validar el criterio. | Error de validación del cargador, 16-nov-2026: registro 29, zonificación H, estado no admitido `permitido (*)` | Alta — bloquea carga de Tabla 22 | S9 | ⬜ Abierto |
| J-27 | Divergencia entre los dos JSON de la Tabla 22 del PPCU Hipódromo (revisión integral M1, 1-dic-2026). El JSON raíz `leyes_cdmx/PPCU_Hipodromo_tabla_22.json` tiene 79 actividades / 553 celdas / 401 prohibido y es MÁS FIEL al PDF (incluye "Terminales de autotransporte urbano y foráneo", presente en p. 81, y grafías correctas: "verificentros", "paqueteria", "Industria vecina y pequeña"). El JSON `leyes_cdmx/tablas_estructuradas/PPCU_Hipodromo_tabla_22.json` tiene 78 / 546 / 394, omite esa fila, tiene las 3 desviaciones de transcripción citadas, pero conserva el esquema normalizado con `referencias_notas` y catálogo de notas (`PPCU_Hipodromo_tabla_22_notas.json`, con 2 microdiscrepancias literales: coma de la nota 2 y "catalogados" vs "catalogadas"). Aurora `land_use_compatibility` se sincronizó (J-17) con 78/546, es decir, con la versión que omite una fila del PDF. Decisión requerida: definir cuál JSON es canónico, corregir el derivado en el procesador y re-sincronizar Aurora (requiere autorización; prohibido tocar Aurora en M1). Spot-check vs PDF: 10/10 celdas coinciden. | Revisión integral M1 (agente auditor de solo lectura), 1-dic-2026 | Alta — afecta completitud de Tabla 22 y sincronía con Aurora | S9–S10 | ✅ Resuelto (1-dic-2026): el usuario corrigió manualmente el JSON raíz `leyes_cdmx/PPCU_Hipodromo_tabla_22.json` agregando la entrada faltante (79 actividades / 553 celdas / 401 prohibido; verificado por el agente: 79/553/401 y set `permitido (*)`/`permitido (**)` en actividad_065). Decisión del usuario: no regenerar sus JSON, no sincronizar Aurora, no reabrir salvo evidencia concreta de otro error. Los tests de `test_load_land_use_compatibility.py` se alinearon a los valores corregidos (78→79, 546→553, 394→401, actividad_064→065) como consecuencia documentada. |
| J-28 | Correcciones de metadatos, encabezados y cobertura de chunks en las tres leyes (revisión integral M1, 1-dic-2026). Según AGENTS.md la corrección va en el procesador, no en los JSON de salida; requiere regeneración autorizada: (1) LEM 5.4 — los transitorios de la Ley y de 8 decretos de reforma (PDF pp. 47–62) no tienen ningún chunk; (2) LDU 5.1 — los transitorios y firmas de decretos (PDF pp. 61–69) no tienen ningún chunk (el reviewed actual SÍ los contiene, 69/69 páginas: el registro del 27-nov-2026 está desactualizado); arts. 18/60/90 sin chunk ni metadato propio: su contenido quedó en chunks con `articulo` '17', '59' y '89'; "Artículo 9 0" sigue partido en `reviewed.txt` (18 y 60 reparados); (3) LCC 2.9 — 13 chunks del art. 47 llevan `articulo='46'` (IDs: bfac259f5e57, 0af6543597b3, be300d060b12, 894496dd47cc, 31eaf759f7b9, 4b56629a8b7e, 853d65a71e54, dfd2ed6c8404, aaeea3ce7917, ea01968d2143, aba9a34011d8, 2af5c6f79164, 14fec95afd65) y el contenido real del art. 46 está ausente de los chunks; el PDF trae encabezados malformados "Artículo. 29.-", "Articulo. 30.-", "Artículo. 34.-", "Artículo.47.-", "Artículo73.-" (los supuestos "huecos" 29/30/34/47/73 existen en la fuente; solo el 29 quedó normalizado en reviewed); arts. 28 BIS/29/30, 34 y 73 absorbidos sin metadato propio; `fecha_publicacion='2017-12-29'` en 452 chunks no coincide con la portada ("EL 07 DE JUNIO DE 2019"); (4) las tres leyes — artículos BIS sin distinción en el campo `articulo`. La tabla del art. 32 LCC (pp. 20–21) no perdió filas en texto corrido, pero no existe archivo estructurado. | Revisión integral M1 (agente auditor de solo lectura), 1-dic-2026 | Alta — afecta citas por artículo y cobertura de transitorios | S9–S10 | ✅ Corregido (1-dic-2026), detalles en `Bitacora.md`. Procesador `legal_document_processor.py` (marca J-28): PUBLICACION_RE tolera PUBLICADA/PUBLICADO y días partidos; extract_document_dates solo en portada (2000 chars); ARTICULO_RE tolera encabezados malformados ("Artículo.47.-", "Artículo73.-"); reparación de dígitos partidos ("Artículo 9 0"→90, "Artículo 2 4 Ter"→24 Ter); separación de transitorios en chunks propios; preámbulo de artículos con fracciones conservado (antes se descartaba; recuperó fracc. I perdidas en Alcaldías 71 y Autorregulación 35/113 y el texto del art. 42 Ley Ambiental). Regenerados SOLO los 3 chunks JSON afectados: LEM 321→343 (22 bloques de transitorios; art. 81 sin los ~50,530 chars pegados), LDU 397→418 (18 bloques; arts. 18/60/90 con chunk y metadato propios, verificados contra PDF; fecha_publicacion 2010-07-15), LCC 452→489 (15 bloques; arts. 46 y 47 separados y con metadato correcto; fecha_publicacion 2019-06-07). Spot-checks contra PDF (pymupdf): LDU 18/60/90 + transitorios PRIMERO, LCC 46/47 + portada 07-jun-2019, LEM transitorios: coinciden. Sin chunk_ids duplicados. "TRANSITOR IOS" corregido en extracted LEM (artefacto; PDF trae "TRANSITORIOS" limpio). Restantes como observación (fuera de alcance J-28): artículos BIS/TER sin distinción en campo `articulo`; artículos cortos ("Se deroga", 9 chars) se descartan por el filtro len<10 (REGTO Verificación 89–93, ya faltaban 89–92 antes); texto pre-artículo-1 (portada+decreto) sin chunks; encabezados BIS/TER partidos de LDU en `extracted.txt` (no consumido por el pipeline). |
| J-29 | Enriquecimiento semántico de `PPCU_Hipodromo_tabla_09.json` (Equipamiento. Subsistema Educación, PDF pp. 36–37). El campo `Establecimiento` está vacío en algunos registros porque así aparece en la fuente (celdas combinadas/implícitas por bloque), pero el contexto del bloque permite inferir el tipo de establecimiento. Ejemplo detectado por el usuario: domicilio `Cozumel #55`, nombre `Cuauhtémoc`, aparentemente jardín de niños. Requisito: NO reemplazar ni rellenar el dato literal de la fuente como si estuviera impreso. Propuesta para evaluación posterior: incorporar campos separados para (a) el dato literal, (b) la clasificación inferida, (c) el fundamento contextual de la inferencia y (d) su estado de revisión. | Revisión humana del PDF por el usuario, 4-dic-2026 | Media — mejora utilidad de recuperación sin alterar literalidad | S9–S10 | ⬜ Pendiente de diseño y validación. No modificar el JSON en esta tarea. |
| J-30 | Normalización editorial de «Baquetas» en `PPCU_Hipodromo_instrumentacion_imagen_urbana_espacio_publico.json` (PDF p. 113). Texto literal de la fuente: «Accesibilidad de Baquetas y Camellones». El usuario confirmó visualmente que es una errata de la fuente; la corrección editorial es «Accesibilidad de Banquetas y Camellones». Requisito: conservar el texto literal y almacenar separadamente el texto normalizado (no sustituir el literal). | Revisión humana del PDF por el usuario, 4-dic-2026 | Baja — corrección editorial; la errata es de la fuente impresa | S9–S10 | ⬜ Pendiente de implementación. No modificar el JSON en esta tarea. |

### Corte local de auditoría M1 — 1 de diciembre de 2026 (antecedente histórico)
Este corte se conserva íntegro. El resumen remoto del 6-dic. refleja una actualización posterior; no se elimina ni se reescribe el estado anterior.

### Estado de la revisión integral M1 — 1 de diciembre de 2026

Verificación de solo lectura contra los PDF fuente (pymupdf), sin comandos git, sin
modificar Aurora, embeddings, retriever, Lambda, frontend ni infraestructura.

**Archivos verificados (verificados contra fuente primaria):**
- PPCU Hipódromo: PDF (SHA `aec2baaf…`, 122 pp), `extracted.txt` (SHA `25636a08…`), `reviewed.txt` y `reviewed_chunks.json` (regenerados localmente; las 9 omisiones y las fusiones de la auditoría del índice del 12-nov-2026 están corregidas en la versión actual, 76 chunks), Tabla 22 (raíz + estructurado + notas), Tabla 20 (10/10 filas), tablas 1–21 y 24 + instrumentación (manifiesto: 20 cotejadas, 10 parciales, 2 pendientes: `acciones_prioritarias` y `matriz_intervencion_catalogacion`).
- PDDU Cuauhtémoc: PDF (SHA `ab2966c6…`, 316 pp), `reviewed.txt` (314/316 marcadores), Cuadro 15 (118 filas, 826 celdas, 84/84 celdas de spot-check), Cuadro 16 (5/5), inmuebles (63/63 numeración), Cuadro 17 (A: 3, B: 64 bandas, lista p. 105), zona CB representada en cuadro_15.json y reviewed.
- LEM 5.4: PDF 62 pp, SHA `93b451f3…`; artículos 1–81 completos; "Artícu lo 55" corregido en reviewed y con metadato correcto en chunks.
- LDU 5.1: PDF 69 pp, SHA `6309bb77…`; reviewed actual 69/69 (incluye transitorios pp. 61–69).
- LCC 2.9: PDF 59 pp, SHA `f67b7b59…`; artículos 1–142 + 28 BIS sin huecos reales.

**Confirmado contra fuente:** Tabla 23 del PPCU NO existe (barrido exhaustivo de 122 pp: 0 rótulos); los rótulos "17-A"/"17-B" del PDDU no existen en el PDF (denominaciones de los derivados; el PDF solo rotula "Cuadro 17" en p. 97); la duplicación pp. 105–106 del PDDU está documentada.

**Pendientes explícitos abiertos:** J-27 (canon de Tabla 22 y resincronización Aurora), J-28 (metadatos/chunks de las tres leyes), J-26 (vigencia: LEM 23-jul-2026, LDU 22-jul-2026, LCC 21-ago-2026), J-16/J-20/J-21 (chunking de programas), J-25 (aliases Cuadro 15; literal `permitido (*)`), J-18 (tablas PPCU parciales/pendientes del manifiesto), J-23/J-24 (evaluación). Revisión jurídica humana: pendiente en los cinco instrumentos.

**No se corrigió ningún archivo derivado en esta revisión:** toda corrección identificada requiere o bien decisión de canon (J-27), o bien regeneración vía procesador con autorización (J-28), o bien acceso a Aurora (prohibido en M1).

### Discrepancias que no se resuelven por inferencia

#### X-01 — Dos asuntos distintos llevan localmente ID J-25: aliases del Cuadro 15 y significado de permitido (*). La versión remota conserva J-25 para permitido (*), no incluye por separado el pendiente de aliases.

**Procedencia:** ajustes_pendientes.md local, filas previas L162 y L164; comparación previa con GitHub mvp-estancia. **Tratamiento:** Conservar ambos textos y procedencias; no reasignar ID, cambiar estado ni borrar ninguno. Esta reconciliación actualiza ambos documentos, conforme a la instrucción vigente.

#### X-02 — S10-05 figura Pendiente en la tabla principal y Parcial en el snapshot actualizado del 6-dic.

**Procedencia:** ajustes_pendientes.md local y GitHub, snapshot S10 con fecha 6-dic-2026; comparación previa. **Tratamiento:** Conservar ambos estados y distinguir tabla/snapshot; no declarar un estado único ni cambiar las filas originales. Documentar la discrepancia en ambos archivos.

#### J-17/J-27 — 78/546 en Aurora y 79/553 en el JSON de referencia

El antecedente local registra la carga histórica de Aurora como 78 actividades/546 celdas y el cambio posterior del JSON raíz a 79/553. El estado remoto J-17/J-27 no documenta una resincronización posterior; por tanto, el contenido actual de Aurora queda **sin confirmar**. No cambiar la marca de revisión ni asumir una resincronización.

Registro remoto vigente:

```text
| J-17 / J-27 | Revisión de Tabla 22 PPCU. La revisión de J-27 se reporta resuelta; conservar el registro histórico y las marcas de revisión que correspondan. No inferir estados ni afirmar validación jurídica integral. | ✅ J-27 resuelto; J-17 actualizado por la evidencia posterior |
```

#### J-22 — cierre técnico remoto y alcance local de Cuadro 15/multiinstrumento

El antecedente local del 27-nov. conserva como parcial el trabajo de Cuadro 15, los cambios de esquema/carga y la integración multiinstrumento pendiente. El registro remoto describe como completada técnicamente la integración pública de Tabla 22 PPCU; ese cierre se mantiene limitado a ese alcance y no se extiende por inferencia a Cuadro 15, Aurora, frontend o validación jurídica.

```text
| J-22 | Integración de recuperación estructurada de Tabla 22 PPCU en el flujo público de Lambda y generación de respuestas. | Semana 9 — 24-nov-2026 | Commit `1a138f7de8cee5a4cd83b2a06eac6205e0e13feb`; consulta puntual con `activity`/`zonification` por API y consulta general desde CloudFront reportadas como probadas. No cierra validación jurídica ni captura de parámetros en frontend. |
```

#### Cortes M1 del 1 y 6 de diciembre

El corte local del 1-dic. informa 20 elementos cotejados, 10 parciales y 2 pendientes; el registro remoto del 6-dic. informa 21 cotejados, 10 parciales y 2 pendientes. Se conservan ambos cortes con su fecha y procedencia.

#### J-25 — dos antecedentes locales distintos

El registro local asignaba J-25 tanto a `alias_busqueda` del Cuadro 15 como al significado de `permitido (*)`; el remoto mantiene J-25 para `permitido (*)`. Ambos antecedentes se conservan en la tabla histórica previa. El pendiente de aliases no recibe un ID nuevo ni un estado reinterpretado.

```text
| J-25 | El estado literal permitido (*) requiere conservar su procedencia y la resolución específica que corresponda; no cambiarlo por inferencia. | ⬜ Mantener abierto salvo evidencia específica de cierre |
```

#### S10-05 — estado de tabla y snapshot

Se conservan ambos estados remotos: la tabla principal muestra Pendiente y el snapshot del 6-dic. muestra Parcial. No se elige un único estado ni se edita ninguna de las dos filas.

```text
| S10-05 | Verificar consistencia entre `Bitacora.md`, `Instructivo_operacion.md` y `ajustes_pendientes.md`. | ⬜ Pendiente | — |
| S10-05 | 🟡 Parcial | Se actualizaron Bitacora.md y ajustes_pendientes.md en GitHub; falta alinear la copia local y comprobar la consistencia con Instructivo_operacion.md y AGENTS.md. |
```

### Marcas de revisión y estados jurídicos

PR-01 a PR-09 permanecen como decisiones humanas resueltas; no se cambia `needs_review: true` ni `estado_revision: por_validar`. J-26 se mantiene postergado; J-27/J-28 resueltos; J-29/J-30 pendientes. M1 permanece abierto. No se afirma que la resolución humana de PR-01 a PR-09 sea validación jurídica o autorización para integrar al RAG.
