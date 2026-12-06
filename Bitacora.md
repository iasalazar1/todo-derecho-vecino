Bitácora — Todo Derecho Vecino
Ruta de trabajo (v4) — fases del proyecto

Acordada al retomar el repo todo-derecho-vecino como línea base. Código antes que AWS: el preprocesamiento y la FSM de WhatsApp no dependen de infraestructura en la nube y provisionar Aurora/Fargate antes de tener el corpus y el esquema validados arriesga tener que rehacer la infraestructura a medias.

Fase	Foco	Qué se hace	Depende de AWS	Estado
0. Preparación	—	Revisión manual de OCR (_reviewed.txt); en paralelo, iniciar verificación del número de WhatsApp Business en Meta	No	✅ Completada
1. Preprocesamiento — orquestador y chunking	Preprocesamiento	legal_document_processor.py: chunking por artículo/fracción, enriquecido con autoridad_ner.py y procedimiento_ner.py, esquema de metadatos completo	No	✅ Completada (18/20 documentos sólidos; PDDU/PPCU pendientes de limpieza manual)
2. RAG local (sin Bedrock ni Aurora)	Preprocesamiento	Cargar los JSON de chunks en un vector store local, validar retrieval + cita exacta, iterar el prompt de generación con la API de Claude directamente	No	🔵 En curso
3. Integración WhatsApp — FSM	WhatsApp	Adaptar la FSM de AgentesMX (estados, validators.py, router.py) al dominio legal; migrar el canal de Twilio a Meta Cloud API; correr local con ngrok	No	⬜ Pendiente
4. Entorno AWS	Infraestructura	Terraform (red, IAM, Aurora Serverless v2 + pgvector con el esquema ya validado, Fargate), CI/CD, migración de embeddings del vector store local a pgvector	Sí	⬜ Pendiente
5. Corte a producción	Infraestructura	Multi-AZ, monitoreo con alertas, simulacro de failover, mx-central-1, AWS Budgets	Sí	⬜ Pendiente
Completado
legal_document_processor.py construido y validado contra el corpus real (no contra datos de prueba):
Chunking por artículo/fracción para leyes y reglamentos, con metadatos (título/capítulo/sección, cita_legal, fechas de publicación/reforma extraídas del propio texto).
Tres correcciones al regex de detección de artículos, cada una encontrada probando contra texto real, no a priori:
El patrón capturaba referencias cruzadas dentro del texto ("de conformidad con el artículo 11...") — se corrigió exigiendo puntuación de cierre inmediata después del número.
Algunos documentos usan "ARTÍCULO" en mayúsculas — se hizo insensible a mayúsculas/minúsculas.
Algunos documentos usan "Artículo N." (solo punto) en vez de "Artículo N .-" (con guion) — se quitó la exigencia del guion y en su lugar se añadió validación de secuencia ascendente para seguir filtrando referencias cruzadas.
Modo de lote (--batch documentos_config.json) para procesar todo el corpus con un solo comando, saltando sin error los documentos que aún no tienen _reviewed.txt.
Rama especializada para Programas de Desarrollo Urbano (PDDU/PPCU), que no usan "Artículo N." sino secciones numeradas con decimales (4.3.1, 4.4.2...); incluye limpieza de bloques de índice interno que interferían con la detección de secciones.
18 de 20 documentos del corpus procesados con resultados sólidos: ~7,200+ fragmentos generados entre leyes y reglamentos, cada uno con cita_legal verificable.
documentos_config.json armado y depurado: 20 documentos, con corrección de varios nombres de archivo que no coincidían entre el config y el disco (acentos, espacios, versiones de documento distintas a las anotadas originalmente).
Pendiente
 Completar las URLs reales de la Gaceta Oficial en documentos_config.json — los 20 documentos siguen con "fuente": "PENDIENTE: URL de la Gaceta Oficial". Buscar en data.consejeria.cdmx.gob.mx.
 Limpiar manualmente los bloques de índice duplicados en PPCU Hipódromo — se detectó que la numeración de secciones (1.1 a 8.4) aparece repetida en al menos tres pasadas distintas dentro del mismo documento, lo que confunde el chunker automático. Revisar durante la pasada de OCR y eliminar los bloques de índice que no tengan desarrollo de contenido real debajo.
 Regenerar el JSON de PDDU-Cuauhtémoc con el título correcto — se procesó por error con --titulo "Programa Parcial de Desarrollo Urbano Hipódromo" (el título de PPCU, no el suyo).
 Confirmar que las versiones de dos documentos son las correctas, no un desfase accidental de descarga:
Ley Orgánica de Alcaldías: el config original decía v6.1, el archivo real es v6.4.
Reglamento de la Ley de Establecimientos Mercantiles: el config original decía v2, el archivo real es v1.
 Validar autoridad_ner.py (spaCy + es_core_news_sm) en el entorno local — no se pudo probar en el entorno de Claude; confirmar que sujetos_obligados se llena correctamente al correr el pipeline completo.
 Afinar la heurística de tipo_disposicion — actualmente casi el 100% de los fragmentos del corpus quedan marcados needs_review: true; conviene revisar ejemplos reales de varias leyes para mejorar las reglas léxicas.
 Revisión manual de calidad: inspeccionar una muestra de chunks de cada documento contra el PDF original, con prioridad en PDDU/PPCU (mayor tasa de error esperada que en las leyes).
 Fase 2 del roadmap: motor RAG local (retrieval + generación con citas) sobre los 18 documentos ya validados, antes de tocar infraestructura de AWS.
Decisiones tomadas
documentos_config.json se mantiene con solo 4-5 campos por documento (reviewed_path, titulo, fuente, tipo_documento, y opcionalmente autoridad_principal). Se decidió no agregar palabras clave, autoridades ni procedimientos a nivel de documento completo: esa información varía por artículo/fracción, no por ley, y ya está contemplada como salida automática por fragmento dentro de legal_document_processor.py (tema_principal, sujetos_obligados, tipo_disposicion). Agregarla al config duplicaría trabajo manual en un nivel de detalle menos útil que el automático.

## Actualización del proyecto – Definición del MVP y estado de desarrollo
### Octubre de 2026

### 1. Reorientación y cierre del alcance del MVP

Se decidió desarrollar una versión acotada de **Todo Derecho Vecino** para la estancia de 10 semanas en INFOTEC–CENIDET. El objetivo del MVP es construir el núcleo funcional indispensable: un asistente capaz de recibir una consulta sobre uso de suelo, recuperar información pertinente de un corpus jurídico controlado y generar una respuesta fundamentada con cita a la fuente normativa.

El alcance mantiene como componentes principales una interfaz web sencilla, un backend serverless, un motor RAG, un almacén vectorial basado en Aurora PostgreSQL con pgvector, un único modelo de lenguaje, infraestructura definida mediante Terraform y registros básicos mediante CloudWatch. Las funcionalidades adicionales se mantienen como trabajo futuro y no constituyen requisitos para el cierre del MVP.

Esta delimitación es consistente con el documento de alcance de la estancia, cuyo criterio es conservar únicamente lo indispensable para que el asistente responda preguntas con base en el corpus jurídico y cite sus fuentes. [Referencia: documento de alcance funcional a 10 semanas.]

### 2. Corpus jurídico definitivo del MVP

Como decisión de diseño se estableció un corpus jurídico específico de cinco instrumentos relacionados con las consultas de uso de suelo y convivencia urbana en la Ciudad de México:

1. Programa Parcial de Desarrollo Urbano de la colonia Hipódromo.
2. Programa de Desarrollo Urbano de la Alcaldía Cuauhtémoc.
3. Ley de Establecimientos Mercantiles de la Ciudad de México.
4. Ley de Desarrollo Urbano del Distrito Federal.
5. Ley de Cultura Cívica de la Ciudad de México.

La selección de cinco instrumentos representa una modificación respecto de la indicación inicial del documento de alcance, que planteaba seleccionar entre dos y tres normas prioritarias. Se decidió ampliar el corpus a cinco porque permite cubrir de manera más adecuada las diferentes dimensiones normativas que intervienen en las consultas previstas para el MVP.

Los documentos jurídicos adicionales que ya existen en el proyecto no se consideran eliminados. Se mantienen como posible corpus ampliado para una etapa posterior, mientras que el desarrollo y la evaluación del MVP se concentrarán en los cinco instrumentos definidos.

### 3. Arquitectura simplificada adoptada

Se decidió utilizar una arquitectura deliberadamente sencilla para reducir la complejidad de implementación y concentrar el esfuerzo en el funcionamiento del RAG y la fundamentación jurídica.

La arquitectura objetivo queda definida de la siguiente manera:

Usuario
  ↓
Frontend web estático
  ↓ HTTPS/JSON
API Gateway
  ↓
AWS Lambda
  ├── procesamiento de la consulta
  ├── generación/uso del embedding
  ├── recuperación de fragmentos relevantes
  ├── construcción del prompt
  ├── llamada al modelo de lenguaje
  └── construcción de la respuesta con cita normativa
  ↕
Aurora PostgreSQL Serverless v2 + pgvector
  ↕
Amazon Bedrock / modelo de lenguaje
  ↓
Respuesta fundamentada

Además:

S3 → almacenamiento de documentos originales y artefactos de ingesta
CloudWatch → registros básicos
IAM → control de permisos y mínimo privilegio

Se decidió utilizar una sola función Lambda como orquestador en lugar de dividir prematuramente el sistema en múltiples microservicios. También se decidió mantener un frontend web estático sencillo y utilizar un solo modelo de lenguaje durante el MVP.

### 4. Decisiones de infraestructura y seguridad

La infraestructura AWS se está definiendo mediante Terraform para que pueda reproducirse a partir del código y no dependa de configuraciones manuales.

Se establecieron las siguientes decisiones:

- VPC dedicada para el proyecto.
- Subredes privadas para los recursos que no necesitan exposición pública.
- Aurora PostgreSQL Serverless v2 en configuración Single-AZ.
- Extensión pgvector para almacenamiento y búsqueda vectorial.
- S3 para almacenamiento de documentos.
- IAM con principio de mínimo privilegio para los recursos de aplicación.
- Cifrado en reposo utilizando las capacidades administradas de AWS.
- CloudWatch para registros básicos.
- Uso de MFA y controles de seguridad de la cuenta AWS.
- AWS Budgets y Cost Anomaly Detection como mecanismos de control de costos.
- Se evita incorporar durante el MVP servicios y mecanismos que no son indispensables, como Multi-AZ, WAF, Shield, Object Lock, separación staging/producción y sistemas avanzados de recuperación ante desastres.

### 5. Organización del desarrollo mediante una rama específica

Se decidió mantener el repositorio existente:

https://github.com/iasalazar1/todo-derecho-vecino

en lugar de crear un repositorio nuevo.

Para aislar el desarrollo correspondiente a la estancia se creó la rama:

mvp-estancia

La rama fue creada a partir de `main` y ya se encuentra publicada en GitHub. El desarrollo del MVP de la estancia continuará en esta rama, manteniendo `main` como línea principal del proyecto.

La estrategia permite conservar el trabajo previo del proyecto y, al mismo tiempo, mantener identificable el desarrollo específico del MVP de 10 semanas.

### 6. Avances técnicos realizados

Antes de la definición final del MVP ya existía trabajo de procesamiento del corpus jurídico, incluyendo extracción, estructuración y fragmentación de documentos legales. El proyecto cuenta con código para el procesamiento de documentos y generación de chunks con metadatos jurídicos.

También se avanzó en la infraestructura AWS mediante Terraform. Se definieron recursos base de red, almacenamiento e IAM y posteriormente se incorporó la infraestructura necesaria para la base de datos.

Durante la Semana 3 se desplegó Aurora PostgreSQL Serverless v2 en configuración Single-AZ, con PostgreSQL compatible y configuración Serverless v2. Se configuró una instancia `db.serverless` y se estableció la infraestructura necesaria para permitir el acceso controlado desde el entorno de prueba.

Para las pruebas de administración y conectividad se incorporó temporalmente una instancia EC2 de prueba con acceso mediante AWS Systems Manager, junto con los endpoints necesarios y una regla controlada para permitir la conexión hacia Aurora por el puerto 5432. Esta infraestructura tiene carácter de apoyo al desarrollo y deberá revisarse posteriormente para mantener únicamente los recursos necesarios para el MVP.

### 7. Estado actual

El proyecto se encuentra en una transición entre la infraestructura base y la implementación del flujo RAG sobre AWS.

Los principales elementos ya definidos o avanzados son:

- Alcance funcional del MVP.
- Corpus jurídico objetivo.
- Arquitectura AWS simplificada.
- Estrategia de ramas y control de versiones.
- Infraestructura base mediante Terraform.
- VPC y subredes.
- Almacenamiento S3.
- Roles y controles IAM.
- Aurora PostgreSQL Serverless v2.
- Infraestructura inicial para pruebas de conectividad.
- Procesamiento y fragmentación preliminar del corpus jurídico.

El siguiente objetivo técnico es completar la preparación del corpus seleccionado, diseñar y validar el esquema de datos jurídico en PostgreSQL/pgvector y realizar la ingesta y vectorización del corpus del MVP.

### 8. Próximos pasos

La prioridad inmediata es continuar con la Semana 4 del cronograma:

1. Confirmar los cinco documentos que constituyen el corpus del MVP.
2. Revisar y normalizar los documentos jurídicos seleccionados.
3. Definir el esquema definitivo de documentos, fragmentos y metadatos jurídicos.
4. Implementar o adaptar el proceso de chunking para el corpus definitivo.
5. Generar los embeddings.
6. Cargar los fragmentos y vectores en Aurora PostgreSQL con pgvector.
7. Ejecutar consultas de similitud para verificar la recuperación.
8. Documentar los resultados en la bitácora y en el reporte semanal correspondiente.

El desarrollo continuará priorizando el funcionamiento verificable del núcleo RAG sobre la incorporación de funcionalidades adicionales.

## Actualización — Cierre de Semana 2: infraestructura base AWS

### Decisiones tomadas

Se decidió alinear la implementación de AWS con el alcance formal de 10 semanas. Para la Semana 2 se limita el trabajo a infraestructura base mediante Terraform: VPC, subredes, tabla de rutas, IAM y S3. Se evita adelantar Aurora PostgreSQL/pgvector, Lambda, API Gateway u otros componentes correspondientes a semanas posteriores.

La infraestructura se implementa como Infrastructure as Code (IaC) con Terraform, con el objetivo de que pueda reproducirse mediante `terraform apply` y mantenerse sincronizada con el estado real de AWS.

La red se definió inicialmente con una VPC `10.0.0.0/16` y dos subredes privadas en `us-east-1a` y `us-east-1b`. No se creó todavía una subred pública, Internet Gateway ni NAT Gateway, ya que no son necesarios para el entregable de esta semana.

Para almacenamiento se definió un bucket S3 destinado a los documentos jurídicos. Se habilitaron bloqueo de acceso público, cifrado SSE-S3 mediante AES256 y versionado.

Para reducir la dependencia del usuario administrativo se creó el rol `TodoDerechoVecino-TerraformDeployRole`, con una política IAM específica para las operaciones requeridas por Terraform. Se mantiene temporalmente el usuario administrativo como acceso de respaldo mientras se continúa afinando el esquema de mínimo privilegio.

### Avances realizados

La infraestructura Terraform quedó desplegada correctamente en AWS.

Recursos principales:

* VPC: `vpc-0d72a23ee92829fb1`
* Subred privada A: `10.0.1.0/24` — `us-east-1a`
* Subred privada B: `10.0.2.0/24` — `us-east-1b`
* Tabla de rutas privada: `rtb-084cbe1af456f1c0e`
* Bucket S3: `todo-derecho-vecino-857385469837-us-east-1`
* Rol IAM: `TodoDerechoVecino-TerraformDeployRole`

El despliegue final mediante `terraform apply` terminó con:

`Apply complete! Resources: 8 added, 1 changed, 0 destroyed.`

Posteriormente se ejecutó `terraform plan` y Terraform confirmó:

`No changes. Your infrastructure matches the configuration.`

Por lo tanto, la infraestructura declarada en Terraform coincide actualmente con la infraestructura desplegada en AWS.

### Problemas y resolución

Durante el primer despliegue se identificaron permisos insuficientes en el rol de Terraform, específicamente para `ec2:DescribeVpcAttribute`. El permiso fue agregado a la política del rol y posteriormente se actualizó mediante Terraform.

El primer despliegue dejó parcialmente creados algunos recursos y Terraform marcó inicialmente la VPC y el bucket S3 como `tainted`. Se verificó directamente su estado en AWS, se confirmó que correspondían a la configuración prevista y se retiró el estado `tainted` mediante `terraform untaint`, evitando su reemplazo innecesario.

Después de corregir los permisos y el estado de Terraform, se ejecutó nuevamente el despliegue completo, que terminó correctamente.

### Git y control de versiones

El trabajo de infraestructura quedó incorporado a la rama `mvp-estancia`.

Commits relevantes:

* `0421b07` — `feat(terraform): add base network and S3 infrastructure`
* `ddd80ed` — `feat(terraform): semana 2 infrastructura como codigo`

El árbol de trabajo quedó limpio y los cambios fueron publicados en `origin/mvp-estancia`.

### Estado del proyecto

**Semana 2 completada y en tiempo.**

El entregable de infraestructura base definido para esta semana quedó implementado, desplegado y verificado.

La siguiente etapa corresponde a la **Semana 3: Base de datos y almacén vectorial**, cuyo objetivo será desplegar Aurora PostgreSQL Serverless v2 en modo Single-AZ con `pgvector` y diseñar el esquema para los documentos que serán ingeridos posteriormente.


## Semana 3 — Revisión del procesador y diseño de ingestión jurídica

### Estado al 2 de octubre de 2026

Se completó la validación inicial de Aurora PostgreSQL Serverless v2 y de la extensión `pgvector`. La base de datos se encuentra desplegada y accesible mediante un entorno de prueba privado utilizando una instancia EC2 y AWS Systems Manager Session Manager.

La extensión `vector` se encuentra instalada en versión 0.8.2 sobre PostgreSQL 16.15.

El esquema inicial de `legal_documents` y `legal_chunks` fue probado con datos ficticios. Se verificaron correctamente la relación documento/chunk, la clave foránea, eliminación en cascada, almacenamiento JSONB y restricción de unicidad. Los datos de prueba fueron eliminados posteriormente.

### Corpus definitivo del MVP

El corpus jurídico definitivo del MVP queda limitado a cinco documentos:

1. `PPCU_Hipodromo_reviewed.txt`
2. `PDDU-CUAUHTÉMOC_reviewed.txt`
3. `LEY_DE_ESTABLECIMIENTOS_MERCANTILES_PARA_LA_CDMX_5.4_reviewed.txt`
4. `LEY_DE_DESARROLLO_URBANO_DEL_DF_5.1_reviewed.txt`
5. `LEY_DE_CULTURA_CIVICA_DE_LA_CIUDAD_DE_MEXICO_2.8_reviewed.txt`

El Reglamento de la Ley de Establecimientos Mercantiles fue sustituido por la Ley correspondiente y no forma parte del corpus definitivo del MVP.

No se deben incorporar Reglamentos al corpus definitivo sin una decisión explícita posterior.

### Revisión de los JSON de chunks

Se revisaron:

* `leyes_cdmx/PPCU_Hipodromo_reviewed_chunks.json`
* `leyes_cdmx/PDDU-CUAUHTÉMOC_reviewed_chunks.json`
* `documentos_config.json`

Los JSON generados por el procesador ya contienen metadatos jurídicos relevantes, entre ellos:

`chunk_id`, `tipo_documento`, `titulo_completo`, `jurisdiccion`, `fecha_publicacion`, `fecha_ultima_reforma`, `estado_vigencia`, `titulo`, `capitulo`, `seccion`, `articulo`, `fraccion`, `contexto_superior`, `tema_principal`, `tipo_disposicion`, `sujetos_obligados`, `cita_legal`, `fuente`, `texto` y `needs_review`.

Estos metadatos deben aprovecharse durante la ingestión en Aurora y no debe crearse un segundo sistema paralelo de procesamiento jurídico.

### Problema detectado en PDDU

El archivo:

`PDDU-CUAUHTÉMOC_reviewed_chunks.json`

contiene 13 chunks.

Sin embargo, el primer chunk presenta incorrectamente:

`"titulo_completo": "Programa Parcial de Desarrollo Urbano Hipódromo"`

aunque corresponde al:

`Programa Delegacional de Desarrollo Urbano de Cuauhtémoc`.

También presenta una cita legal asociada incorrectamente al PPCU.

Este problema confirma que los metadatos del PDDU deben corregirse en el proceso de generación y no mediante edición manual del JSON resultante.

La siguiente acción será revisar `legal_document_processor.py` para identificar el origen del error.

### Hallazgo sobre tablas y cuadros normativos

Se comprobó que las estructuras normativas especiales de los programas urbanos están llegando a los JSON, pero actualmente permanecen embebidas dentro del campo `texto` de los chunks.

En PPCU se localizaron referencias a:

* `Tabla 20`
* `Normatividad por vialidad`

En PDDU se localizaron referencias a:

* `Cuadro 15`
* `Cuadro 16`
* `Tabla de Usos del Suelo`
* `Normas de Ordenación sobre Vialidad`

Estas estructuras todavía no se representan como tablas estructuradas.

### Decisión arquitectónica provisional

No se sustituirá `legal_chunks`.

Se propone una segunda etapa de procesamiento que trabaje sobre los chunks existentes:

```text
Documento revisado
        |
        v
legal_document_processor.py
        |
        v
Chunks JSON
        |
        +----> legal_chunks
        |
        +----> extracción de estructuras normativas
                         |
                         v
                    legal_tables
                         |
                         v
                  legal_table_rows
```

El objetivo es conservar simultáneamente:

* el texto original;
* su contexto;
* los metadatos jurídicos;
* la procedencia;
* y una representación estructurada de las tablas/cuadros normativos.

Esto permitirá que el agente utilice extracción estructurada para preguntas exactas y recuperación semántica/contextual para preguntas jurídicas más complejas.

### Tablas prioritarias para validación

La primera tabla piloto será la **Tabla 20 del PPCU Hipódromo: “Normatividad por vialidad”**.

La tabla contiene, entre otras, las columnas:

* Calle
* Tramo
* Zona
* Intensidad
* Usos permitidos

Debe conservarse la condición de aplicabilidad según la cual la zonificación corresponde a los predios con frente a la vialidad indicada.

Debe conservarse también el valor original de la intensidad, ya que no todos los registros tienen la misma estructura.

La referencia `Usos permitidos → Tabla de compatibilidad` no debe convertirse en usos concretos mediante inferencia.

Posteriormente se validarán:

* Cuadro 15 del PDDU: “Tabla de Usos del Suelo en Suelo Urbano”.
* Cuadro 16 del PDDU: “Normas de Ordenación sobre Vialidad”.

### Regla conceptual

La prioridad del MVP es la interpretación jurídica con contexto y procedencia, no únicamente la extracción de texto.

Por ello, las estructuras normativas deben conservar:

* contexto;
* aplicabilidad;
* excepciones;
* notas;
* condiciones;
* referencias cruzadas;
* procedencia documental.

No se deben inferir permisos, prohibiciones o condiciones que no estén explícitamente sustentados en el documento fuente.

### Estado de las tablas Aurora

Todavía NO se han creado:

* `legal_tables`
* `legal_table_rows`
* `legal_embeddings`

No se debe crear `legal_embeddings` hasta definir el modelo de embeddings y su dimensión.

### Próximo paso

Antes de modificar Aurora o crear nuevas tablas:

1. revisar `legal_document_processor.py`;
2. identificar cómo se construyen los metadatos documentales;
3. explicar y corregir el error de metadatos del PDDU;
4. revisar el tratamiento especial que reciben PDDU y PPCU;
5. regenerar y validar sus JSON;
6. diseñar la extracción estructurada de tablas/cuadros;
7. probar primero con la Tabla 20 del PPCU;
8. validar posteriormente Cuadro 15 y Cuadro 16;
9. sólo después incorporar las estructuras validadas a Aurora.

**No modificar infraestructura ni esquema de Aurora hasta completar esta validación.**

# Bitácora — Todo Derecho Vecino

## Semana 3 — Segunda parte

### Base de datos, acceso, validación, versionamiento y cierre de evidencia

**Rama:** `mvp-estancia`
**Periodo:** 30 de septiembre – 3 de octubre de 2026

---

## 1. Contexto

Esta bitácora corresponde a la **segunda parte de la Semana 3** de desarrollo de Todo Derecho Vecino.

La primera parte de la semana estuvo orientada principalmente a la preparación y despliegue de la infraestructura de base de datos mediante Terraform, así como a la actualización y validación del corpus jurídico MVP.

En esta segunda parte se cerró la validación de la base de datos, se recuperaron las credenciales necesarias para acceder a Aurora, se estableció nuevamente el acceso mediante AWS Systems Manager, se verificó el esquema directamente con `psql`, se documentó la ausencia de datos de prueba y finalmente se versionaron y publicaron los cambios de infraestructura en GitHub.

El objetivo de Semana 3, de acuerdo con el alcance del proyecto, es disponer de **Aurora PostgreSQL Serverless v2 en modo Single-AZ con `pgvector` y un esquema de datos diseñado para los documentos que serán ingeridos**, dejando una base accesible desde el entorno de prueba.

---

# 2. Actividades realizadas

## 2.1. Recuperación de las credenciales de Aurora

Al intentar continuar con las pruebas de `psql`, se identificó que no se tenía disponible la contraseña del usuario administrativo de PostgreSQL.

Se revisó la configuración de Aurora y se confirmó que el recurso fue definido mediante Terraform utilizando:

```text
manage_master_user_password = true
```

Por lo tanto, la contraseña no se encontraba escrita en `aurora.tf`, sino que AWS la administra mediante **AWS Secrets Manager**.

Se obtuvo primero el ARN del secreto asociado al cluster:

```text
arn:aws:secretsmanager:us-east-1:857385469837:secret:rds!cluster-4c3fc386-d1da-4de9-ade5-3849f8b22f21-Tfw3dM
```

Posteriormente se recuperó el contenido del secreto mediante AWS CLI.

La contraseña se utilizó únicamente para establecer la conexión de prueba y **no se incorporó al repositorio ni a los archivos de Terraform**.

**Estado: RESUELTO.**

---

## 2.2. Reactivación de la sesión de acceso mediante SSM

Se detectó que la sesión de AWS Systems Manager necesaria para acceder a Aurora no se encontraba activa.

Se restableció el port forwarding mediante:

```bash
aws ssm start-session \
  --target i-04a1bd28964bbf829 \
  --document-name AWS-StartPortForwardingSessionToRemoteHost \
  --parameters '{"host":["todo-derecho-vecino-aurora.cluster-cmh6wme8kwix.us-east-1.rds.amazonaws.com"],"portNumber":["5432"],"localPortNumber":["5432"]}'
```

Esto permitió establecer desde el equipo local una conexión a PostgreSQL a través del puerto local `5432`.

Posteriormente se utilizó:

```bash
psql -h localhost -p 5432 -U tdv_admin -d tododerechovecino
```

La conexión fue exitosa.

**Estado: RESUELTO.**

---

# 3. Validación de la base de datos

Una vez dentro de `psql`, se realizaron consultas exclusivamente de lectura para obtener evidencia del estado real de Aurora.

## 3.1. Base de datos y usuario

Se confirmó:

```text
current_database
-------------------
tododerechovecino
```

y:

```text
current_user
--------------
tdv_admin
```

## 3.2. Versión de PostgreSQL

La instancia reportó:

```text
PostgreSQL 16.15 on aarch64-linux, compiled by gcc-10.5.0, 64-bit
```

## 3.3. Extensión pgvector

Se verificó:

```sql
SELECT extname, extversion
FROM pg_extension
WHERE extname = 'vector';
```

Resultado:

```text
extname | extversion
---------+-----------
vector  | 0.8.2
```

Con esto quedó comprobado que la extensión requerida para el almacén vectorial se encuentra instalada.

**Estado: RESUELTO.**

---

# 4. Validación del esquema

La consulta:

```text
\dt
```

confirmó la existencia de:

```text
public | legal_chunks
public | legal_documents
```

Posteriormente se inspeccionó la estructura de ambas tablas.

## 4.1. `legal_documents`

La tabla contiene campos para:

* identificación del documento;
* nombre;
* tipo documental;
* autoridad;
* fuente;
* fecha de publicación;
* fecha de reforma;
* versión;
* referencia al objeto almacenado en S3;
* hash del documento;
* fechas de creación y actualización.

## 4.2. `legal_chunks`

La tabla contiene campos para:

* identificación del fragmento;
* documento al que pertenece;
* índice del fragmento;
* título;
* capítulo;
* sección;
* artículo;
* fracción;
* cita legal;
* texto;
* metadatos `JSONB`;
* fecha de creación.

## 4.3. Relación entre documentos y fragmentos

Se confirmó la existencia de la relación:

```text
legal_chunks.document_id
        ↓
legal_documents.id
```

mediante una llave foránea con:

```text
ON DELETE CASCADE
```

También se confirmó la restricción:

```text
UNIQUE (document_id, chunk_index)
```

Esto evita que un mismo documento tenga dos fragmentos con el mismo índice.

**Estado: RESUELTO.**

---

# 5. Comprobación de datos de prueba

Durante la construcción del esquema se habían utilizado datos ficticios para probar las relaciones y restricciones de la base.

Antes de cerrar la Semana 3 se verificó que esos datos hubieran sido eliminados.

Se ejecutó:

```sql
SELECT
    (SELECT COUNT(*) FROM legal_documents) AS documentos,
    (SELECT COUNT(*) FROM legal_chunks) AS fragmentos;
```

Resultado:

```text
documentos | fragmentos
-----------+-----------
0          | 0
```

Por lo tanto, la base queda preparada para recibir posteriormente los datos reales del corpus jurídico.

**Estado: RESUELTO.**

---

# 6. Validación de Terraform

Después del despliegue se ejecutó:

```bash
terraform plan
```

Terraform respondió:

```text
No changes. Your infrastructure matches the configuration.
```

Esto confirmó que no había diferencias pendientes entre la infraestructura declarada y los recursos desplegados.

La infraestructura de esta etapa quedó incorporada al repositorio mediante:

```text
terraform/access.tf
terraform/aurora.tf
terraform/plan-semana3.txt
```

**Estado: RESUELTO.**

---

# 7. Versionamiento y publicación en GitHub

Al intentar publicar los cambios mediante:

```bash
git push origin mvp-estancia
```

Git rechazó inicialmente la operación porque GitHub contenía un commit que no se encontraba en la copia local.

Se ejecutó:

```bash
git fetch origin
```

y se comprobó que el cambio remoto correspondía únicamente a:

```text
f2da9fe Revise README description for clarity on legal tool
```

El cambio afectaba solamente:

```text
README.md
```

Para evitar sobrescribir trabajo remoto se utilizó:

```bash
git pull --rebase origin mvp-estancia
```

El rebase integró correctamente el cambio remoto y reaplicó los tres commits locales de esta etapa.

Posteriormente se realizó nuevamente:

```bash
git push origin mvp-estancia
```

El envío terminó correctamente:

```text
f2da9fe..38284e3  mvp-estancia -> mvp-estancia
```

La rama `mvp-estancia` quedó publicada y sincronizada con GitHub.

El commit principal de infraestructura de Semana 3 quedó como:

```text
38284e3 feat(terraform): semana 3 infraestructura de base de datos
```

**Estado: RESUELTO.**

---

# 8. Estado de los temas principales

| Tema                                          | Estado                                  |
| --------------------------------------------- | --------------------------------------- |
| Aurora PostgreSQL Serverless v2               | ✅ Resuelto                              |
| Configuración Single-AZ                       | ✅ Resuelto                              |
| PostgreSQL 16.15                              | ✅ Verificado                            |
| `pgvector`                                    | ✅ Instalado y verificado, versión 0.8.2 |
| Base `tododerechovecino`                      | ✅ Verificada                            |
| Usuario `tdv_admin`                           | ✅ Verificado                            |
| Recuperación de contraseña                    | ✅ Resuelto mediante Secrets Manager     |
| Acceso mediante SSM                           | ✅ Resuelto                              |
| Conexión mediante `psql`                      | ✅ Verificada                            |
| Tabla `legal_documents`                       | ✅ Creada y verificada                   |
| Tabla `legal_chunks`                          | ✅ Creada y verificada                   |
| Relación documento → fragmentos               | ✅ Verificada                            |
| Restricción de índices de fragmentos          | ✅ Verificada                            |
| Datos ficticios residuales                    | ✅ Eliminados                            |
| Terraform                                     | ✅ Validado sin cambios pendientes       |
| Infraestructura versionada                    | ✅                                       |
| GitHub actualizado                            | ✅                                       |
| Corpus jurídico MVP actualizado a versión 2.9 | ✅                                       |
| Ingesta real del corpus                       | ⏳ Pendiente, corresponde a Semana 4     |
| Generación de embeddings                      | ⏳ Pendiente, corresponde a Semana 4     |
| Carga de embeddings en `pgvector`             | ⏳ Pendiente, corresponde a Semana 4     |
| Consultas de similitud                        | ⏳ Pendiente, corresponde a Semana 4     |
| Evaluación del retriever                      | ⏳ Pendiente, corresponde a Semana 5     |

---

# 9. Pendientes que se dejan abiertos

Los siguientes asuntos quedan deliberadamente pendientes y **no se consideran fallas de la Semana 3**.

## 9.1. Ingesta del corpus jurídico

La base está preparada, pero todavía no se ha realizado la carga definitiva de los 1,235 fragmentos del corpus MVP.

Esto corresponde a la Semana 4.

## 9.2. Generación de embeddings

Todavía no se ha realizado la vectorización definitiva del corpus.

También corresponde a la Semana 4.

## 9.3. Pruebas de similitud vectorial

La extensión `pgvector` está instalada, pero todavía no se ha realizado la prueba completa de recuperación semántica sobre el corpus real.

Queda para la siguiente etapa de desarrollo.

## 9.4. Evaluación formal del retriever

La evaluación mediante preguntas de prueba, criterio de corrección y métrica corresponde a la Semana 5.

No debe adelantarse como requisito de cierre de Semana 3.

---

# 10. Pendiente especial: control de costos de AWS

Durante esta segunda parte surgió una necesidad operativa importante: **evitar que los recursos de AWS permanezcan generando cargos cuando no se esté trabajando activamente en el proyecto**.

Este tema se identificó, pero deliberadamente **no se modificó todavía la infraestructura de Semana 3** para resolverlo.

La razón es mantener separado el entregable de la semana de una estrategia posterior de operación y ahorro.

Queda pendiente diseñar y documentar un procedimiento seguro que permita:

1. trabajar con los recursos de AWS cuando sean necesarios;
2. detener o eliminar los recursos que generen cargos cuando no se utilicen;
3. conservar los datos necesarios para poder continuar posteriormente;
4. evitar borrar accidentalmente infraestructura o información requerida por el proyecto;
5. definir qué recursos pueden detenerse, cuáles deben conservarse y cuáles conviene recrear mediante Terraform;
6. determinar qué componentes pueden continuar generando costos aunque una parte de la infraestructura se encuentre detenida.

Este punto será tratado **después de cerrar formalmente el reporte de Semana 3**, como una actividad adicional de operación y control de costos.

**Estado: PENDIENTE.**

---

# 11. Pendientes operativos para continuar el proyecto

Al retomar el proyecto, la secuencia prevista es:

### Primero

Cerrar y entregar el reporte de Semana 3.

### Después

Resolver la estrategia de operación de AWS para evitar cargos innecesarios durante los periodos en que no se trabaje en el proyecto.

### Posteriormente

Iniciar la Semana 4:

**Ingesta y vectorización del corpus jurídico.**

El objetivo será cargar el corpus seleccionado, generar sus embeddings e incorporarlos a `pgvector`, dejando funcionando consultas de similitud en las pruebas correspondientes.

---

# 12. Estado de cierre de esta segunda parte

La segunda parte de la Semana 3 queda **cerrada técnicamente**.

La infraestructura está desplegada, la base de datos es accesible, PostgreSQL y `pgvector` fueron verificados, el esquema fue inspeccionado directamente mediante `psql`, los datos de prueba fueron eliminados, Terraform no presenta cambios pendientes y los commits fueron publicados correctamente en GitHub.

Lo que queda pendiente ya no corresponde a problemas abiertos de la infraestructura de Semana 3, sino a:

* la preparación del reporte formal;
* el control operativo de costos de AWS;
* y las actividades de ingesta y vectorización correspondientes a la Semana 4.

La infraestructura queda, por tanto, en condiciones de ser utilizada como base para la siguiente etapa del proyecto.

## Cierre operativo de la infraestructura DEV — Semana 3

### Decisión de arquitectura

Durante la semana 3 se completó la separación de la infraestructura Terraform en dos ambientes con responsabilidades diferentes:

* `terraform/base`: infraestructura persistente.
* `terraform/dev`: infraestructura efímera para desarrollo y pruebas.

La separación se realizó para que el ambiente de desarrollo pueda destruirse completamente cuando no se esté utilizando, sin afectar los recursos que deben permanecer disponibles, principalmente el almacenamiento S3 de los documentos jurídicos y el rol IAM utilizado para despliegues.

La decisión es consistente con el alcance del proyecto, que establece que la infraestructura utilizada debe quedar definida en Terraform y que el sistema debe poder reconstruirse a partir del código.

### Migración del estado Terraform

Antes de modificar el estado se realizaron respaldos del estado original.

Posteriormente se migraron los recursos correspondientes a los estados independientes de `terraform/base` y `terraform/dev`.

Después de la migración se verificó que:

```text
terraform/base plan → No changes
terraform/dev plan  → No changes
```

El estado Terraform de la raíz quedó vacío, mientras que los recursos fueron administrados desde sus respectivos directorios.

### Protección de infraestructura persistente

Se agregó `prevent_destroy = true` al bucket S3 de documentos jurídicos y al rol IAM de despliegue.

La intención es evitar que una operación destinada al ambiente DEV pueda destruir accidentalmente infraestructura persistente.

El bucket S3 se mantiene como almacenamiento de los documentos fuente del corpus jurídico. Aurora no debe considerarse el almacenamiento permanente de esos documentos.

### Validación del ciclo de vida DEV

Se implementaron scripts operativos para controlar el ambiente:

```text
./terraform/dev-up.sh
./terraform/dev-status.sh
./terraform/dev-down.sh
```

Se ejecutó el ciclo completo de operación.

Primero se destruyó el ambiente DEV y se verificó la eliminación de sus recursos. Posteriormente se reconstruyó desde Terraform y se verificó nuevamente su funcionamiento.

La reconstrucción creó nuevamente:

* Aurora PostgreSQL Serverless v2;
* instancia Aurora;
* VPC y subredes privadas;
* Security Groups;
* EC2 temporal `admin_test`;
* roles e instance profile necesarios para administración;
* VPC endpoints de Systems Manager.

Después de las pruebas se volvió a ejecutar `dev-down`.

En la última ejecución se destruyeron los 20 recursos administrados por `terraform/dev`.

Posteriormente se verificó:

```text
terraform/base plan → No changes
```

Esto confirmó que la destrucción completa de DEV no afecta la infraestructura persistente.

### Pruebas de Aurora

La instancia reconstruida utilizó:

```text
Aurora PostgreSQL Serverless v2
PostgreSQL 16.15
Single-AZ
min_capacity = 0.5 ACU
max_capacity = 2 ACU
Puerto = 5432
Acceso público = No
Cifrado = Habilitado
```

Se verificó el acceso mediante una instancia EC2 temporal y AWS Systems Manager.

La conectividad TCP desde `admin_test` hacia Aurora fue comprobada satisfactoriamente.

Posteriormente se estableció un túnel SSM desde el equipo local y se realizó una conexión mediante `psql`.

Se verificó:

* nombre de la base de datos;
* usuario actual;
* versión de PostgreSQL;
* conectividad con Aurora.

### Gestión de credenciales

Se confirmó que Aurora utiliza:

```hcl
manage_master_user_password = true
```

Por lo tanto, la contraseña maestra no se almacena directamente en Terraform.

AWS Secrets Manager administra la credencial de Aurora.

No fue necesario modificar Terraform para permitir la reconstrucción del ambiente. La intervención manual solamente es necesaria cuando se requiere acceder administrativamente a PostgreSQL.

Esto establece una distinción importante entre:

```text
Reconstrucción de infraestructura
        ↓
Automatizada mediante Terraform

Acceso administrativo a PostgreSQL
        ↓
Requiere recuperar el secreto vigente de AWS Secrets Manager
```

Después de destruir y reconstruir Aurora no debe suponerse que una contraseña utilizada anteriormente continúa vigente.

### Verificación de pgvector

Después de la reconstrucción de Aurora se creó la extensión PostgreSQL:

```sql
CREATE EXTENSION IF NOT EXISTS vector;
```

La extensión quedó verificada con versión:

```text
vector | 0.8.2
```

La base de datos todavía no contiene el esquema definitivo ni las tablas del corpus, por lo que `\dt` no mostró relaciones.

Esto se considera normal en esta etapa.

La inicialización del esquema, chunking, embeddings y carga del corpus quedan como trabajo posterior de la etapa de ingesta y vectorización.

### Problema identificado y solución

El principal problema operativo detectado fue que Aurora, al ser parte de la infraestructura efímera, pierde su estado de base de datos al ser destruida.

La solución arquitectónica adoptada es no depender de Aurora como repositorio permanente de los documentos fuente.

La estrategia será:

```text
S3
 ↓
documentos jurídicos fuente
 ↓
chunking
 ↓
embeddings
 ↓
Aurora + pgvector
```

De esta forma, Aurora puede reconstruirse y posteriormente volver a poblarse a partir del corpus almacenado en S3.

### Resultado

Se considera validada la separación entre infraestructura persistente y efímera.

El ambiente DEV puede:

```text
crear → probar → destruir → reconstruir
```

sin afectar los recursos persistentes de BASE.

El ambiente queda apagado al finalizar esta etapa para evitar mantener recursos AWS innecesarios mientras no se desarrolla.

### Estado frente al cronograma

La infraestructura correspondiente a la semana 3 quedó desplegable y accesible desde el entorno de prueba, incluyendo Aurora PostgreSQL Serverless v2 y pgvector.

La infraestructura puede reconstruirse desde Terraform.

Queda pendiente para la siguiente etapa:

* definición/implementación del esquema de datos;
* extracción y chunking del corpus;
* generación de embeddings;
* carga de documentos en pgvector;
* pruebas de consultas de similitud.

Esto corresponde al objetivo de ingesta y vectorización previsto para la siguiente etapa del cronograma.

## Actualización de seguimiento — 12 de octubre de 2026

### Preparación local del cargador de embeddings

Esta actualización registra los avances posteriores a la preparación del esquema. El usuario confirma que DEV fue verificado y que Aurora se apagó nuevamente al terminar; por tanto, el estado operativo actual es DEV apagado intencionalmente. No se encendió AWS ni se escribieron datos en Aurora durante esta sesión.

#### Trabajo realizado y archivos

- Se añadió `scripts/load_embeddings.py`, cuyo propósito es validar e ingerir en Aurora los documentos, los chunks existentes y los embeddings ya generados. No vuelve a generar vectores ni introduce otro proceso de chunking.
- El cargador identifica documentos mediante la ruta del JSON de chunks y vincula cada embedding usando el archivo fuente, `chunk_id` y la posición determinista del chunk. Conserva los metadatos jurídicos y `needs_review`.
- Antes de cualquier conexión valida que cada embedding corresponda a un segmento del corpus configurado, que el texto coincida con el segmento, que el modelo sea `amazon.titan-embed-text-v2:0`, que existan 1024 valores numéricos finitos y que no haya registros duplicados.
- Por defecto el cargador solo valida y muestra conteos. Para ejecutar escrituras exige `--apply`; usa `psql`, `PGPASSFILE`/`.pgpass` con permisos restringidos y no acepta contraseñas como argumentos.
- El modo piloto se habilita explícitamente con `--allow-incomplete`; es incremental, no elimina embeddings existentes y aborta si detecta que el corpus fuente ya cargado tiene contenido distinto. La carga completa rechaza segmentos faltantes y sincroniza chunks/embeddings de los documentos incluidos en la configuración, dentro de una transacción.
- Se actualizó `README.md` con los comandos para validar/cargar el piloto y generar, validar y cargar el JSONL completo. También recuerda que los datos de Aurora DEV se pierden al destruir el entorno y que deben conservarse los artefactos fuente.
- Se generó `salida/embeddings_piloto_25bc7c1d8a1e.jsonl`, artefacto local ignorado por Git, con un embedding del chunk `25bc7c1d8a1e` (Ley de Desarrollo Urbano, artículo 12). Su propósito es probar el formato y el camino de ingesta con un solo segmento sin generar el corpus completo.

#### Validaciones locales

- El `dry-run` de `generar_embeddings_persistente.py --limit 0 --dry-run` encontró los cinco documentos configurados, 1,235 chunks y 1,369 segmentos estimados; no llamó a Bedrock ni creó vectores.
- El piloto generó correctamente un vector de 1024 dimensiones. El cargador lo validó localmente con `--allow-incomplete`: encontró 1 embedding y 1,368 segmentos todavía faltantes. Sin `--allow-incomplete`, rechazó el archivo parcial, como medida para impedir una carga piloto accidental como carga completa.
- El cargador no se conectó a PostgreSQL, no ejecutó `--apply` y no modificó Aurora. `problems` no reportó errores en `scripts/load_embeddings.py` y `git diff --check` pasó.
- Se confirmó que los 1,235 chunks actuales están marcados `needs_review=true`. El procesador usa esa marca para metadatos inferidos que requieren confirmación humana; por decisión del usuario se conservarán las marcas y se incluirán los registros durante esta etapa, no se filtrarán automáticamente.
- Existen dos vectores locales anteriores con modelo/dimensión correctos, pero corresponden a chunks de solo 10 caracteres; no se usarán como evidencia de una prueba semántica útil. Se mantuvieron sin cambios.

#### Pendiente — secuencia para completar la prueba de similitud

1. Mantener Aurora apagada mientras se termina de preparar el JSONL completo con `generar_embeddings_persistente.py --limit 0 --output salida/embeddings_mvp_completos.jsonl`; revisar el resultado antes de cargarlo. El corpus completo requiere hasta 1,369 llamadas de generación; el piloto ya realizado fue una llamada adicional independiente.
2. Validar el archivo completo con `scripts/load_embeddings.py` sin `--allow-incomplete` y sin `--apply`; exigir cero segmentos faltantes.
3. Cuando el usuario decida trabajar en AWS, encender DEV mediante `terraform/dev-up.sh`, revisar el plan y confirmar la conectividad. El usuario informa que el esquema fue creado/verificado previamente; como DEV se apagó después, volver a comprobar el esquema tras el próximo encendido, aplicándolo con el inicializador solo si hace falta.
4. Abrir el túnel SSM y cargar primero el piloto con `--allow-incomplete --apply`; revisar los conteos y el resultado de una consulta de cercanía antes de iniciar una carga completa.
5. Para la carga completa, ejecutar el cargador sobre `embeddings_mvp_completos.jsonl` sin `--allow-incomplete` y con `--apply`; registrar conteos de documentos, chunks y segmentos. La prueba de similitud debe usar un embedding de consulta generado por el mismo modelo y dimensión, y mostrar resultados con citas legales.
6. Antes de apagar DEV, conservar el JSONL completo y registrar evidencia sin secretos. El cargador se preparó localmente; la escritura real y la búsqueda vectorial continúan pendientes.

## Actualización de seguimiento — 10 de octubre de 2026
### Esquema SQL, inicializador y preparación de la prueba de despliegue 
Esta nota distingue los cambios locales de las pruebas que siguen pendientes. Al cierre de esta actualización, Aurora no existe porque `terraform/dev` está apagado intencionalmente; este estado es esperado y no debe registrarse como fallo de infraestructura. ### Trabajo realizado - Se definió `sql/001_initial_schema.sql` con `legal_documents`, `legal_chunks` y `legal_embeddings`. - Se conserva `legal_chunks` como tabla de fragmentos del procesador existente; no se crea un sistema paralelo de chunking. - `legal_embeddings` relaciona embedding, chunk y documento mediante una clave foránea compuesta; `embedding` se define como `VECTOR(1024)`. - Se conserva `UNIQUE(document_id, chunk_index)` y `UNIQUE(legal_chunk_id, segment_index)`. No se presupone que `chunk_id` sea único por documento. - Se añadieron índices B-tree/GIN para consulta de documento y metadatos. HNSW queda pospuesto hasta después de la carga y de evaluar recursos en Aurora Serverless v2 con máximo configurado de 2 ACU. - Se preparó `scripts/init_db.sh` para consultar Aurora, obtener `admin_test_instance_id` desde Terraform, comprobar SSM, recuperar credenciales desde Secrets Manager, abrir túnel privado, ejecutar SQL y verificar extensión/tablas/tipo vectorial. - `bash -n scripts/init_db.sh` pasó; `git diff --check` no reportó errores; el archivo tiene permisos `700`. - El paso de contraseña a Python se cambió para evitar incluirla en los argumentos del proceso. Sigue siendo información sensible: no imprimirla ni guardarla en Git. - Los outputs necesarios ya están declarados en `terraform/dev/aurora.tf`: `aurora_cluster_endpoint`, `aurora_reader_endpoint`, `aurora_port`, `aurora_database_name`, `admin_test_instance_id` y `vpc_id`. No crear un `outputs.tf` duplicado. - Se inspeccionó `terraform/dev-up.sh`: `init`, `plan`, solicitud explícita de `APPLY`, `apply -auto-approve` y outputs. No se ejecutó en esta actualización. ### Decisiones vigentes 1. `terraform/base` es persistente; `terraform/dev` es efímero. No destruir ni modificar `base` durante pruebas de DEV. 2. Aurora puede estar destruido cuando DEV está apagado. Es un estado intencional y no un incidente por sí mismo. 3. S3 es la fuente persistente para reconstruir documentos y artefactos; los datos dentro de Aurora se pierden al destruir DEV. 4. La inicialización del esquema no equivale a ingesta: no carga ni regenera documentos, chunks o embeddings. 5. Modelo de embeddings acordado: `amazon.titan-embed-text-v2:0`, 1024 dimensiones. Los artefactos existentes en S3 no deben regenerarse para resolver problemas de esquema. 6. La ingesta y consultas de similitud corresponden a Semana 4; evaluación del retriever a Semana 5. 7. PPCU Tabla 20 y PDDU Cuadros 15/16 requieren revisión separada. No agregar aún `legal_tables`. ### Estado: comprobado y pendiente **Comprobado localmente:** el SQL existe; el inicializador existe y es ejecutable; `bash -n` y `git diff --check` pasan; los outputs de Terraform están declarados. **Pendiente de prueba real:** DEV sigue apagado intencionalmente y Aurora no existe al cierre de esta actualización; no se ejecutó el encendido de prueba; no se ejecutó el SQL en una instancia nueva; no se reconfirmó `vector` tras reconstrucción; no se probó el túnel SSM + `psql`; no se cargaron los 1,235 chunks ni los 1,369 segmentos; no se ejecutó búsqueda semántica; no se hizo commit ni push de los archivos locales nuevos. ### Matriz de fuentes de fallo | Punto | Posible fallo | Respuesta de diagnóstico | |---|---|---| | Git | Rama equivocada o cambios no identificados | Revisar rama y `git status`; no hacer `git add .` automáticamente | | Terraform | Estado ausente, obsoleto o de otro backend/workspace | Confirmar directorio/workspace/backend y outputs; nunca editar JSON de state manualmente | | Plan | Cambios inesperados o afectación a `base` | No escribir `APPLY`; revisar recursos y acciones del plan | | Aurora | Cluster ausente o no `available` | Diferenciar DEV apagado de fallo de despliegue; revisar estado y outputs | | Secrets Manager | `MasterUserSecret` ausente o permisos insuficientes | Revisar configuración/IAM sin mostrar el secreto | | SSM | Instancia no `Online` | Revisar perfil IAM, SSM Agent, endpoints, DNS, rutas y SG | | Red | EC2 no alcanza Aurora por TCP 5432 | Revisar rutas privadas y regla de entrada entre SGs | | Herramientas | Falta AWS CLI, Terraform, `psql`, `pg_isready`, Python o plugin SSM | Validar dependencias antes de abrir túnel | | Túnel | Puerto 15432 ocupado o sesión termina | Identificar proceso y revisar `/tmp/tdv-init-db-ssm.log` | | pgvector | Extensión no disponible/autorizada tras reconstrucción | Verificar compatibilidad con la versión desplegada; no asumir resultados históricos | | SQL | Tablas previas incompatibles | `IF NOT EXISTS` no migra; inspeccionar catálogo antes de modificar/borrar | | Embeddings | Modelo o dimensión no coincide | Confirmar modelo, 1024 dimensiones y correspondencia segmento/chunk/documento | | Credenciales | Secretos expuestos en terminal/logs | No imprimir valores sensibles ni compartir `SecretString` | | Costos | DEV queda encendido | Registrar encendido/apagado y comprobar estado final | | Git | Se incluyen scripts temporales o archivos sensibles | Revisar `.gitignore` y los dos scripts de generación antes de stage/commit | ### Pendientes inmediatos 1. Revisar el diff de `.gitignore`. 2. Inspeccionar `generar_embeddings.py` y `generar_embeddings_persistente.py` antes de decidir si se versionan. 3. Revisar archivos de `sql/` y `scripts/`; no hacer commit/push todavía. 4. Preparar y ejecutar la prueba controlada solo después de revisar el plan y recibir autorización explícita. 5. Registrar outputs, estado de Aurora/SSM, versión de `vector`, tablas y tipo `vector(1024)`. 6. Decidir el apagado de DEV con autorización y confirmar que `terraform/base` permanece intacto. 7. Revisar las tablas normativas especiales antes de cerrar la preparación de ingesta. ### Evaluación del cronograma El diseño y la preparación local están avanzados, pero la Semana 3 no se considera completada por validar la sintaxis únicamente. Se requiere una prueba real de base desplegada y accesible con `pgvector` y esquema verificados. La ingesta permanece en Semana 4. 

## Semana 4. Ingesta, vectorización y consultas de similitud

**Fecha de cierre:** 16 de octubre de 2026
**Estado:** Entregable técnico de la semana completado.

### Objetivo

Cargar el corpus jurídico preparado en Aurora PostgreSQL con pgvector y comprobar que se pueden recuperar fragmentos mediante consultas de similitud ejecutadas desde el entorno local.

### Trabajo realizado

- Se validó el conjunto de cinco instrumentos jurídicos del MVP.
- Se validaron 1,235 chunks fuente y 1,369 segmentos de embeddings.
- Se comprobó que no faltaban segmentos esperados en el archivo de embeddings.
- Se inicializó el esquema de la base de datos: `legal_documents`, `legal_chunks` y `legal_embeddings`.
- Se cargaron los cinco documentos, los 1,235 chunks y los 1,369 embeddings en Aurora PostgreSQL.
- Se verificó que todos los vectores tienen 1,024 dimensiones.
- Se comprobó que los 1,369 registros de embeddings y los 1,235 chunks conservan `needs_review = true`.
- Se ejecutaron consultas de similitud desde el entorno local, generando el vector de la pregunta con `amazon.titan-embed-text-v2:0` y consultando Aurora a través de un túnel privado de AWS Systems Manager (SSM).

### Resultados de las pruebas

La búsqueda independiente sobre el Programa Parcial de Desarrollo Urbano de la colonia Hipódromo recuperó, entre otros resultados, la sección 29.90, relacionada con condiciones de convivencia y permisos provisionales para ocupar la vía pública, y la sección 6.3, con antecedentes del desarrollo urbano de la colonia.

La búsqueda independiente sobre la Ley de Establecimientos Mercantiles para la Ciudad de México recuperó disposiciones vinculadas con:

- Artículo 10, fracción XV: ruido al exterior que afecte los derechos de terceros.
- Artículo 30: límites de emisiones sonoras dentro de los establecimientos.
- Artículo 10, fracción IX: exhibición del horario de servicio y otra información.
- Artículo 15: restricciones para la colocación de enseres en determinados espacios.
- Artículo 29: prohibición de la modalidad de barra libre y promociones similares.

Los resultados muestran que pgvector ordena fragmentos por similitud semántica. Sin embargo, la cercanía vectorial no demuestra por sí sola la pertinencia jurídica ni la aplicabilidad de una disposición a un predio o establecimiento concreto. La consulta amplia sobre uso de suelo, horarios, ruido y molestias vecinales tampoco garantizó que aparecieran resultados de todos los instrumentos solicitados en una sola lista.

### Estado de los datos

| Elemento | Resultado |
|---|---:|
| Instrumentos cargados | 5 |
| Chunks fuente | 1,235 |
| Segmentos de embeddings | 1,369 |
| Dimensión mínima y máxima de los vectores | 1,024 |
| Embeddings pendientes de revisión jurídica | 1,369 |
| Chunks pendientes de revisión jurídica | 1,235 |

### Limitaciones conocidas

- La carga realizada se alimentó desde el archivo local `salida/embeddings_mvp.jsonl`. Aunque los artefactos también están almacenados en S3, el cargador utilizado no implementa todavía una ingesta directa desde S3.
- Las consultas ejecutadas fueron pruebas técnicas de similitud; todavía no existe un retriever evaluado formalmente con un conjunto fijo de preguntas.
- No se ha calculado precisión, recall ni una calificación manual de recuperación correcta.
- Los resultados jurídicos siguen pendientes de revisión; no se modificó el indicador `needs_review`.
- No se modificó el modelo de embeddings ni se regeneraron los vectores.

### Criterio de cierre

Se considera cumplido el entregable de la Semana 4: el corpus está cargado e indexado en Aurora PostgreSQL con pgvector y se verificaron consultas de similitud desde el entorno local.

Este cierre acredita el funcionamiento técnico inicial de la búsqueda vectorial, no la calidad jurídica definitiva de las respuestas.

### Siguiente etapa: Semana 5. Motor de recuperación (retriever)

- Implementar una función reutilizable de recuperación sobre el corpus indexado.
- Definir un conjunto fijo de preguntas de prueba y los fragmentos o fundamentos esperados para cada pregunta.
- Establecer un criterio explícito para considerar correcta una recuperación.
- Ejecutar las pruebas y documentar una métrica real, mediante precisión/recall o calificación manual.
- Registrar los errores de recuperación y las limitaciones identificadas.


## Actualización de seguimiento — 18 de octubre de 2026
### Recuperador híbrido, consulta estructurada de la Tabla 22 y preparación de operación reproducible

#### Trabajo realizado

- Se incorporó `retrieve_land_use()` en `retriever.py` para consultar `land_use_compatibility` por actividad y zonificación, sin sustituir la búsqueda semántica existente.
- Se añadieron las opciones de CLI `--activity` y `--zonification`; la modalidad semántica conserva la forma de uso anterior: `python retriever.py "pregunta" --top-k 5`.
- Se comprobó que la consulta estructurada devuelve los estados originales de la Tabla 22, la referencia del archivo y las páginas, y conserva `pendiente_revision: true`.
- Se probaron la coincidencia exacta de «Vivienda» en H (`permitido`) y E (`prohibido`), el alias «inhumación» (`por validar`), una actividad inexistente, una zonificación inválida y una actividad vacía.
- Se consultó «Centros nocturnos y discotecas» en H, HC, HO, HM, HCS, E y EA. Las siete consultas devolvieron `prohibido`, con referencia a `PPCU_Hipodromo-80-81.pdf`, página 81, y `pendiente_revision: true`.
- Se ejecutó una prueba de regresión en una sola ejecución: la consulta estructurada y la búsqueda semántica devolvieron resultados, y todos los fragmentos semánticos mantuvieron `pendiente_revision: true`.
- La búsqueda semántica sobre obligaciones por ruido devolvió fragmentos pertinentes —incluidos los artículos 10, fracción XV, y 30 de la Ley de Establecimientos Mercantiles—, pero también resultados secundarios o irrelevantes. La consulta sobre uso de suelo para un bar no recuperó la celda de compatibilidad específica en sus primeros cinco resultados.

#### Evaluación técnica

La integración básica funciona. La similitud vectorial es útil para encontrar texto normativo, pero no debe sustituir la consulta de datos tabulares cuando la respuesta depende de una actividad y una zonificación concretas. La consulta estructurada responde el estado registrado en la Tabla 22, pero no determina automáticamente la zonificación real de un predio ni demuestra por sí sola que exista autorización definitiva para abrir un establecimiento.

Todos los datos jurídicos siguen pendientes de revisión. No se modificó `needs_review`/`pendiente_revision`, no se regeneraron embeddings y no se sustituyeron las fuentes originales.

#### Notas de arquitectura que deben conservarse para una fase posterior

1. Primero mantener operativo y verificable el MVP; no ampliar ahora el procesamiento de todas las tablas ni rediseñar la arquitectura prematuramente.
2. Después evaluar si la arquitectura actual es la más adecuada, no solo si funciona. En particular, revisar el tratamiento de las múltiples tablas de `PPCU_Hipodromo` y del `PDU_Cuauhtemoc`.
3. Revisar los JSON estructurados y los scripts de extracción/preprocesamiento: conservar las matrices tabulares, los rótulos originales, las páginas y los estados literales. No inferir que una celda ausente significa permitido o prohibido y no convertir `por validar` en una decisión definitiva.
4. Evitar duplicar el sistema de chunking ya existente. Las tablas especiales deben integrarse como representación estructurada complementaria del procesamiento actual, no como una segunda extracción paralela sin necesidad.
5. Revisar la precisión de los metadatos documentales: los programas urbanos usan secciones, cuadros, planos y tablas que no siempre equivalen a artículos de una ley. No etiquetar automáticamente una sección decimal como artículo jurídico tradicional.
6. La tabla `land_use_compatibility` actual representa la Tabla 22 de Hipódromo; no debe asumirse que ya resuelve las tablas/cuadros del PDU de Cuauhtémoc ni otras tablas del PPCU.

#### Operación reproducible y riesgo de pérdida de datos

Aurora en `terraform/dev` es efímera. `./terraform/dev-down.sh` destruye los recursos DEV y los datos almacenados dentro de Aurora, incluidas las tablas y los embeddings cargados. Antes de apagar, conservar los artefactos fuente y de embeddings fuera de Aurora, preferentemente en S3 y/o en el repositorio/entorno local según corresponda. Al reconstruir DEV hay que recrear o verificar el esquema y volver a cargar los documentos, chunks y embeddings; `dev-up.sh` por sí solo no restaura los datos.

La secuencia completa queda documentada en `Instructivo_operacion.md`. El cargador de embeddings debe ejecutarse desde el entorno virtual activo `.venv`. Inicializar el esquema no es lo mismo que poblarlo: los embeddings deben insertarse en `legal_embeddings` y asociarse a sus documentos/chunks mediante el cargador existente. Antes de una escritura, ejecutar primero el modo de validación documentado y revisar sus conteos; no regenerar los embeddings si el artefacto correcto ya existe.

#### Pendiente

- El ejecutor interactivo `scripts/probar_retriever.py` ya está documentado y disponible en el paquete de documentación; verificar que también esté presente en el árbol de trabajo del repositorio antes de versionar.
- Completar la evaluación semántica con un conjunto fijo de preguntas, fragmentos esperados y un criterio consistente de corrección. El resultado de Precision@5 descrito abajo es preliminar y corresponde a una sola pregunta; no representa la métrica global del retriever.
- Validar manualmente las citas y la vigencia jurídica antes de tratar los resultados como fundamentos confirmados.
- Antes de apagar/destruir DEV, verificar y conservar fuera de Aurora los archivos fuente, chunks, embeddings y datos estructurados necesarios para reconstruir el ambiente. Seguir la lista de comprobación del `Instructivo_operacion.md`.
- No se realizó commit ni push como parte de esta actualización. La actualización documental aún debe revisarse en el árbol de trabajo y después versionarse con autorización explícita.

#### Ampliación de evaluación semántica — 18 de octubre de 2026

- Se revisó la pregunta «¿Qué obligaciones tienen los establecimientos mercantiles para evitar que el ruido afecte a terceros?». Como referencias esperadas se identificaron los artículos 10, fracción XV, y 30 de la Ley de Establecimientos Mercantiles para la Ciudad de México. La evaluación es técnica y no constituye dictamen jurídico.
- Se comparó el ranking vectorial con un ranking híbrido que resta al valor de distancia una contribución textual limitada por `LEAST(relevancia_textual, 1.0) * 0.08`. Para esta consulta, el ajuste no cambió los primeros cinco resultados.
- Se diagnosticó el comportamiento de `plainto_tsquery('spanish', ...)`, que exige coincidencia de todos los términos normalizados. Se comparó de forma diagnóstica con una consulta OR sobre los mismos 20 candidatos vectoriales. La alternativa OR mejoró la posición de algunos candidatos —por ejemplo, una referencia al artículo 2, fracción XIV, pasó de la posición 19 a la 13—, pero no entró en los primeros cinco. Esta variante fue un diagnóstico específico, no una implementación general del retriever.
- Para esta única pregunta y bajo una etiqueta preliminar estricta de relevancia, se observaron dos resultados relevantes en los primeros cinco: Precision@5 = 2/5 = 40 %. No debe extrapolarse a otras preguntas ni presentarse como métrica final del sistema. Hace falta fijar etiquetas esperadas y repetir el procedimiento sobre el conjunto completo.
- Archivos locales de trabajo mencionados durante la evaluación: `tests/evaluacion_semana5.json`, `scripts/evaluar_semana5.py` y `scripts/diagnostico_ranking.py`. Confirmar que existan y revisar `git status` en el repositorio real antes de afirmar que están incluidos en el paquete de entrega.
- No se modificó el retriever para incorporar la variante OR; no se regeneraron embeddings ni se alteró `retrieve_land_use()`. Los resultados semánticos continúan marcados para revisión (`needs_review = true` / `pendiente_revision: true`).

#### Registro de Tabla 22 — datos estructurados

La Tabla 22 del `PPCU_Hipodromo-80-81.pdf` (páginas 80–81) se incorporó a `land_use_compatibility` como 357 celdas únicas: 51 actividades por siete zonificaciones (H, HC, HO, HM, HCS, E y EA). El conteo registrado fue de 31 estados `permitido`, 198 `por validar` y 128 `prohibido`. Las 357 celdas mantienen `needs_review = true`; se reportaron cero celdas incorrectas en la verificación efectuada, pero esto no equivale a validación jurídica definitiva. Los estados originales, las páginas y la procedencia deben conservarse. La cobertura no debe extrapolarse a otras tablas del PPCU ni a los cuadros del PDDU de Cuauhtémoc.

#### Estado de cierre AWS y control de versiones

Esta actualización documental no demuestra que Aurora se haya apagado ni que los cambios se hayan publicado en GitHub. Antes de ejecutar el apagado/destrucción de DEV, comprobar el estado real de AWS, conservar los artefactos de reconstrucción y confirmar que no se necesitan más pruebas en Aurora. Después, revisar `git diff --check`, `git status` y los cambios completos; solo realizar `git add`, `commit` y `push` cuando el usuario lo autorice expresamente.


## Evaluación semántica del recuperador — 26 de octubre de 2026

### Objetivo y alcance

Se ejecutó la batería de evaluación de la Semana 5 para observar el comportamiento del recuperador semántico sobre consultas relacionadas con los cinco instrumentos jurídicos del MVP. La ejecución incluyó 11 casos estructurados y 16 consultas semánticas, con un máximo previsto de cinco resultados por consulta.

La evaluación técnica no equivale a una validación jurídica. La pertinencia de un fragmento para una pregunta tampoco demuestra, por sí sola, que la norma esté vigente, que la cita sea exacta o que la respuesta jurídica derivada sea correcta.

### Resultados estructurados

La ejecución registrada reportó 11 de 11 pruebas estructuradas aprobadas. Este resultado acredita que los casos incluidos satisficieron las comprobaciones implementadas por el ejecutor. No demuestra la corrección de todos los usos de suelo posibles ni la cobertura completa de las tablas y zonificaciones del corpus.

### Resultados semánticos anotados manualmente

Se revisaron 16 consultas y 80 posiciones de resultados. Las etiquetas utilizadas fueron:

- 2: relevancia directa.
- 1: relevancia parcial.
- 0: resultado irrelevante para la consulta.

Conteo de las anotaciones revisadas:

- Relevancia directa (2): 21 de 80 resultados (26.25 %).
- Relevancia parcial (1): 24 de 80 (30 %).
- Irrelevantes (0): 35 de 80 (43.75 %).
- Resultados con relevancia directa o parcial (1 o 2): 45 de 80 (56.25 %).

Si se consideran relevantes tanto los resultados directos como los parciales, la precisión provisional agregada entre los resultados anotados es 45/80 = 56.25 %. Este valor se puede interpretar como una Precision@5 agregada únicamente bajo estas condiciones: las 16 consultas tienen cinco resultados anotados cada una, y las etiquetas corresponden al orden de recuperación de la ejecución revisada. No debe confundirse con una métrica de calidad jurídica ni con una evaluación independiente de todas las consultas posibles.

Una consulta, HIP-SEM-002, no recuperó ningún resultado marcado como relevante entre sus cinco posiciones. Las anotaciones identificaron problemas de extracción de tablas, fragmentos incompletos, referencias normativas pertinentes que no aparecieron en el ranking y resultados que no respondían al aspecto específico de la pregunta.

### Limitaciones de la evidencia

El ejecutor `scripts/evaluar_semana5.py` muestra solamente los primeros 500 caracteres de cada fragmento (`fragmento[:500]`). Por tanto, algunas observaciones de texto cortado pueden deberse a la presentación del registro y no necesariamente al contenido completo almacenado en la base de datos. Antes de atribuir el problema al chunking, hay que exportar y revisar el fragmento completo, su identificador y sus metadatos.

Las anotaciones también describen problemas que no se explican únicamente por el límite de presentación: extracción o representación deficiente de tablas, pérdida de contexto, fragmentos que combinan contenido discontinuo, referencias de artículo inadecuadas y ausencia de resultados pertinentes en algunas consultas.

El inventario registrado previamente contiene 1,235 chunks y 1,369 embeddings de 1,024 dimensiones. La diferencia de conteos requiere una auditoría de relaciones, identificadores, duplicados y reglas de asociación. La dimensión vectorial por sí sola no identifica el modelo de embeddings ni demuestra que exista un error. No debe modificarse el modelo ni regenerarse el conjunto de embeddings hasta verificar su procedencia y consistencia.

### Decisiones y siguientes pasos

1. Conservar la salida original de la ejecución y las anotaciones revisadas como evidencia histórica, sin sobrescribirlas.
2. Mejorar el ejecutor para guardar, por ejecución, las consultas, los resultados completos, el orden, los identificadores estables de chunks, los metadatos, las distancias o puntuaciones, los errores y la configuración relevante.
3. Persistir las anotaciones manuales en un archivo versionado que identifique de forma inequívoca la ejecución y cada resultado evaluado.
4. Auditar extracción, chunking y metadatos. Diferenciar artículos legales de secciones, cuadros y tablas de programas urbanos; conservar el contexto necesario para interpretar cada fragmento.
5. Auditar la asociación entre chunks y embeddings, el modelo y su versión, la dimensión, la normalización, la métrica de distancia y la coherencia entre el modelo usado para documentos y consultas.
6. Comparar cambios de extracción, chunking, contexto o solapamiento mediante evaluaciones controladas contra una línea base. No cambiar simultáneamente varias etapas sin poder atribuir el efecto.
7. Evaluar después, y por separado, alternativas de recuperación híbrida, expansión de sinónimos, filtros y reranking. No asumir que mejorarán los resultados sin medirlos.
8. Repetir la batería estructurada y semántica después de cada cambio relevante, registrar regresiones y validar las citas y la vigencia normativa antes de usar los resultados como fundamento jurídico confirmado.

### Estado de infraestructura y validación

Aurora PostgreSQL fue detenida por el usuario después de la ejecución evaluada. Los resultados del 26 de octubre son evidencia histórica; no representan una nueva ejecución posterior al apagado. Las pruebas de integración que dependan de Aurora deberán esperar a que exista una base de pruebas disponible y se haya verificado el procedimiento seguro de reconstrucción.

No se debe modificar la infraestructura `terraform/base`, cambiar `needs_review = true` ni `pendiente_revision = true`, ni reemplazar fuentes originales como parte de esta fase de diagnóstico.

### Conclusión

La evaluación estructurada de la Semana 5 pasó los 11 casos incluidos, pero la evaluación semántica revela una calidad de recuperación insuficiente para considerar el recuperador validado: 56.25 % de los resultados anotados fueron directos o parcialmente pertinentes, y una consulta no recuperó resultados pertinentes en el top 5. La prioridad es mejorar la trazabilidad y diagnosticar extracción, chunking, metadatos y embeddings antes de modificar la estrategia de recuperación.

La aceptación del recuperador deberá basarse en un protocolo versionado, un conjunto fijo de consultas, anotaciones reproducibles, métricas explícitas, ausencia de regresiones críticas y revisión de las citas. El criterio formal de éxito se documentará en `docs/protocolo_evaluacion_retriever.md` y deberá aplicarse sobre una nueva ejecución reproducible; los resultados actuales constituyen la línea base inicial, no una aprobación final.

## Semana 6 — Generación de respuestas con citas

### Objetivo
Integrar la recuperación del corpus con un único modelo de lenguaje para generar respuestas en español, fundamentadas en los fragmentos recuperados y acompañadas de referencias identificables a sus fuentes.

### Trabajo realizado
- Se integró `generar_respuesta.py` como módulo reutilizable para construir el contexto, invocar el modelo generativo y estructurar la respuesta.
- Se definió el prompt jurídico en `prompts/respuesta_legal.txt`, con instrucciones para responder con base en la evidencia recuperada, incluir citas y reconocer cuando la información disponible sea insuficiente.
- Se utilizó un único modelo generativo: Claude Sonnet 4.6 mediante Amazon Bedrock, con identificador `us.anthropic.claude-sonnet-4-6` en `us-east-1`.
- Se mantuvo Amazon Titan Embed Text V2 (`amazon.titan-embed-text-v2:0`) para generar embeddings de consulta de 1024 dimensiones.
- Se incorporó `answer_question()` como punto de entrada reutilizable del flujo de pregunta, recuperación, generación y estructuración de respuesta.
- Se incorporó la identificación de fuentes mediante etiquetas `[F1]`, `[F2]`, etc., vinculadas con los fragmentos recuperados.
- Se mantuvo la separación entre los modos de recuperación local y Aurora en `retriever.py`.
- Se añadieron `scripts/responder_cli.py` y pruebas unitarias offline.

### Validaciones y resultados
- Las seis pruebas offline implementadas para esta etapa fueron aprobadas.
- Se verificó la generación de respuestas y la inclusión de identificadores de fuentes.
- Se conservaron controles para reconocer evidencia insuficiente.
- La integración quedó incorporada en el repositorio mediante el commit `85d7377`, publicado en la rama `mvp-estancia`.

### Limitaciones
- Las pruebas unitarias offline no demuestran por sí solas la conectividad ni el funcionamiento integral con Aurora.
- La validación automatizada comprueba la correspondencia de los identificadores de fuente, pero no determina si cada fragmento respalda semánticamente todas las afirmaciones.
- Los fragmentos del corpus continúan marcados como pendientes de revisión jurídica.

### Estado
**Semana 6 completada en su componente de generación y pruebas offline.** La validación jurídica de las fuentes permanece pendiente.

## Semana 7 — Backend serverless y publicación de la API

### Fecha de cierre
8 de noviembre de 2026.

### Objetivo
Integrar el flujo RAG en un backend serverless desplegado en AWS y exponerlo mediante un endpoint HTTPS para recibir consultas sobre uso de suelo en la Ciudad de México.

### Arquitectura implementada

```text
Cliente HTTP
    |
    | POST /consulta
    v
Amazon API Gateway (HTTP API)
    |
    v
AWS Lambda: todo-derecho-vecino-api
    |
    +--> Amazon Titan Embed Text V2
    |
    +--> Aurora PostgreSQL + pgvector
    |       recuperación de fragmentos
    |
    +--> Prompt jurídico
    |
    +--> Amazon Bedrock / Claude Sonnet 4.6
    |
    v
Respuesta JSON con respuesta y fuentes
```

### Trabajo realizado

#### 1. Función Lambda
Se desplegó `todo-derecho-vecino-api` con runtime Python 3.12, arquitectura x86_64, memoria de 512 MB y timeout de 28 segundos. La función se ejecuta en subredes privadas y utiliza un grupo de seguridad dedicado. Se configuraron las variables de entorno para la conexión con Aurora y la lectura del secreto administrado por AWS Secrets Manager.

El paquete `build/lambda-deployment.zip` incorpora `lambda_function.py`, `generar_respuesta.py`, `retriever.py`, `generar_embeddings.py`, `prompts/respuesta_legal.txt` y las dependencias de ejecución. El paquete se validó antes del despliegue. La actualización del código de Lambda mediante Terraform terminó con un recurso modificado y sin altas ni destrucciones.

#### 2. Conectividad privada y permisos
Se configuraron endpoints de interfaz para `bedrock-runtime`, `secretsmanager` y `logs`, desplegados en la subred privada A. El grupo de seguridad de Lambda permite salida hacia Aurora por el puerto 5432 y hacia los endpoints por HTTPS/443; el grupo de seguridad de los endpoints permite entrada HTTPS/443 desde Lambda.

Se creó el rol de ejecución `TodoDerechoVecino-Lambda-Execution`, con permisos para ejecución dentro de VPC, invocación de los modelos de Bedrock y lectura del secreto de Aurora. La configuración evita incorporar una salida general a Internet mediante NAT Gateway.

#### 3. Prueba directa de Lambda
Antes de publicar la API se invocó directamente la función con una consulta sobre las actividades reguladas por la Ley de Establecimientos Mercantiles de la Ciudad de México. La invocación devolvió `StatusCode: 200` y una respuesta en español con `status: answered`, modelo `us.anthropic.claude-sonnet-4-6` y fuentes `[F1]` a `[F5]`.

Esta prueba confirmó el funcionamiento integrado de Lambda, Secrets Manager, Aurora, pgvector, Titan y Claude antes de incorporar API Gateway.

#### 4. API Gateway
Se creó mediante Terraform una API HTTP con integración proxy AWS hacia Lambda, ruta `POST /consulta`, formato de payload `2.0` y etapa `$default` con despliegue automático. Se añadió el permiso para que API Gateway invoque la función Lambda.

La etapa quedó configurada con throttling de 5 solicitudes por segundo y ráfaga de 10. El despliegue concluyó con:

```text
Apply complete! Resources: 5 added, 0 changed, 0 destroyed.
```

Endpoint HTTPS:

`https://1zhgtujka8.execute-api.us-east-1.amazonaws.com`

Ruta:

`POST https://1zhgtujka8.execute-api.us-east-1.amazonaws.com/consulta`

La API quedó sin autenticación (`authorization_type = "NONE"`). Esta configuración permite realizar las pruebas del MVP, pero cualquier persona que conozca la URL puede intentar invocarla; no debe considerarse apta para producción.

### Pruebas HTTP y resultados

Las pruebas se realizaron desde el equipo local mediante `curl` contra el endpoint publicado.

| Prueba | Solicitud | Resultado observado | Evaluación |
|---|---|---|---|
| Consulta válida | `POST /consulta` con `question` | HTTP 200; JSON con `status: answered`, respuesta y cinco fuentes `[F1]`–`[F5]` | Aprobada |
| Campo obligatorio ausente | `POST /consulta` con `{}` | HTTP 400; `El campo question es obligatorio.` | Aprobada |
| Método no definido | `GET /consulta` | HTTP 404; `Not Found` | Aprobada |

La consulta válida fue: «¿Qué actividades regula la Ley de Establecimientos Mercantiles de la Ciudad de México?». La respuesta describió, con base en los fragmentos recuperados, la definición de establecimiento y giro mercantil, centros o plazas comerciales, salones de fiesta y establecimientos de hospedaje. Incluyó referencias a los artículos 2, 20 y 23 de la Ley.

### Resultados técnicos
Las pruebas confirman el recorrido de extremo a extremo: el cliente envía una petición HTTPS; API Gateway la entrega a Lambda; Lambda valida la solicitud; Titan genera el embedding; el recuperador consulta Aurora/pgvector; el generador construye el prompt e invoca Claude mediante Bedrock; finalmente Lambda devuelve JSON con respuesta, fuentes y limitaciones.

**Resultado: integración técnica del backend serverless y publicación de la API completadas y probadas mediante solicitudes HTTP reales.**

### Limitaciones y asuntos pendientes

#### Revisión jurídica
Las cinco fuentes de la respuesta de prueba conservaron el indicador `pendiente_revision: true`. Las pruebas demuestran que el sistema recupera fragmentos y los presenta como fuentes, pero no acreditan su validación jurídica ni que cada fragmento respalde semánticamente todas las afirmaciones.

Se requiere revisar manualmente la vigencia de las disposiciones y reformas, la correspondencia del texto con la fuente normativa, la exactitud de artículos y fracciones, la pertinencia de cada fragmento y la suficiencia de la evidencia para responder cada consulta.

#### Seguridad de la API
La API se encuentra publicada sin autenticación. Antes de cualquier uso con usuarios externos o información sensible deberá incorporarse un mecanismo de control de acceso y revisarse la protección contra abuso, los límites de consumo y los costos. El throttling configurado es una medida básica de control de solicitudes y no sustituye la autenticación.

#### Alcance de las pruebas
La prueba realizada acredita una consulta de extremo a extremo y dos comportamientos de validación HTTP. No representa una evaluación exhaustiva de la calidad del RAG, cobertura del corpus, precisión jurídica o comportamiento bajo carga.

### Estado frente al cronograma

**Semana 7 completada en su componente de backend serverless e integración HTTP.**

Entregables técnicos verificados:
- Lambda desplegada y ejecutable.
- Conexión funcional con Aurora PostgreSQL y pgvector.
- Integración con Titan Embed Text V2 y Claude Sonnet 4.6.
- API Gateway HTTP desplegado mediante Terraform.
- Endpoint HTTPS con ruta `POST /consulta`.
- Respuesta JSON con citas.
- Validación HTTP de consulta correcta, cuerpo incompleto y método no definido.

Pendientes:
1. Revisión jurídica y de vigencia del corpus y de las citas.
2. Evaluación semántica de respuestas con preguntas representativas.
3. Incorporación de autenticación antes de considerar el endpoint apto para producción.
4. Documentación de operación y reconstrucción del ambiente, incluyendo API Gateway y Lambda.
5. Revisión de costos y monitoreo de la infraestructura desplegada.

### Evidencia de despliegue y control de versiones
Los resultados de Terraform y las respuestas HTTP obtenidas el 8 de noviembre de 2026 constituyen la evidencia de esta etapa. El endpoint publicado fue `https://1zhgtujka8.execute-api.us-east-1.amazonaws.com`.

No se realizó en esta actualización ningún `terraform destroy`, cambio de puertos, commit ni push. Este archivo es una copia de trabajo actualizada; su incorporación al repositorio deberá realizarse después de revisar el diff y con autorización expresa.


## Semana 8 — Frontend web estático y publicación en CloudFront

### Fecha de cierre
9 de noviembre de 2026.

### Objetivo
Construir una interfaz web estática, conectarla con `POST /consulta` y entregar un MVP accesible desde un dominio HTTPS público.

### Trabajo realizado

#### 1. Frontend estático
Se publicaron `index.html`, `styles.css`, `script.js` y `config.js` en S3. El frontend se implementó con HTML, CSS y JavaScript, sin incorporar un framework.

#### 2. S3 y CloudFront
Se creó y desplegó la infraestructura del frontend en `terraform/base`: bucket S3 privado, distribución CloudFront, Origin Access Control (OAC) y política que permite a CloudFront leer el contenido del bucket.

- Bucket: `todo-derecho-vecino-frontend-857385469837-us-east-1`.
- Distribución: `E34XFAO1L3C0JJ`.
- Dominio: `d3oqt1m39hvkdh.cloudfront.net`.
- URL: https://d3oqt1m39hvkdh.cloudfront.net
- Estado observado: `Deployed`; distribución habilitada.

El despliegue Terraform de `base` concluyó con `Apply complete! Resources: 8 added, 1 changed, 0 destroyed.`

#### 3. CORS de API Gateway
Se actualizó `terraform/dev/api_gateway.tf` para incluir el origen HTTPS de CloudFront y conservar `http://localhost:5500`. Se mantuvieron `POST`, `OPTIONS`, `content-type` y `max_age = 300`. Se ejecutaron `terraform fmt`, `terraform validate` y `terraform plan`; el plan reportó un único recurso modificado y cero recursos creados o destruidos. Tras la aprobación del usuario, el apply concluyó con `Apply complete! Resources: 0 added, 1 changed, 0 destroyed.`

#### 4. Prueba pública
El usuario abrió el frontend de CloudFront, envió una consulta y confirmó que la respuesta fue correcta y similar a la obtenida desde el servidor local. Esto acredita la integración técnica del caso probado, no la calidad global del RAG ni la validez jurídica de las citas.

### Evidencia
- Frontend público: https://d3oqt1m39hvkdh.cloudfront.net
- API: `https://1zhgtujka8.execute-api.us-east-1.amazonaws.com/consulta`.
- CloudFront `E34XFAO1L3C0JJ`, estado `Deployed`.
- Bucket S3 `todo-derecho-vecino-frontend-857385469837-us-east-1`.
- CORS aplicado con un recurso modificado y sin altas ni destrucciones.
- Confirmación del usuario de respuesta correcta desde el frontend público.

### Limitaciones y pendientes
- La API sigue sin autenticación; es una limitación del MVP y no debe considerarse apta para producción.
- La prueba pública no es una medición de Precision@k, Recall@k ni una evaluación jurídica.
- No está confirmado que las preguntas y respuestas espontáneas queden almacenadas como dataset de evaluación. Inspeccionar código y CloudWatch durante Semana 9.
- Conservar `needs_review = true` / `pendiente_revision: true` hasta revisión jurídica.
- El estado de apagado de DEV no se infiere de este despliegue; verificarlo con `./terraform/dev-status.sh` antes de cualquier operación de apagado. `terraform/dev-down.sh` no elimina los recursos de frontend de `terraform/base`.

### Estado frente al cronograma
**Semana 8 completada.** El frontend está publicado y la integración pública con la API fue aceptada por el usuario en el caso probado.

### Siguiente etapa
Semana 9: pruebas E2E, revisión IAM, CloudWatch básico, throttling, decisión de autenticación y medición diferenciada de calidad operativa, recuperación y generación/citas.

### Control de versiones
Este registro se incorpora a la rama `mvp-estancia` mediante el commit documental de cierre de Semana 8.


## Actualización — Gobierno y sincronización de documentos de control

**Fecha:** 10 de noviembre de 2026.

Se compararon las versiones disponibles en la Biblioteca del proyecto, las copias de las carpetas `Contexto` y `Agente`, los archivos de la raíz de la Biblioteca y la rama `mvp-estancia` de GitHub. Se identificaron variantes con sufijos (`_actualizada`, `_actualizado` y `(2)`) y copias anteriores que no reflejaban el cierre de Semana 8.

Se establece como fuente maestra documental la carpeta `Contexto` para `Bitacora.md` e `Instructivo_operacion.md`, y la carpeta `Agente` para `AGENTS.md` y `ajustes_pendientes.md`. Los archivos de la raíz del repositorio en GitHub, con esos mismos nombres, son el espejo versionado que debe mantenerse sincronizado con las versiones maestras de la Biblioteca.

A partir de esta fecha, las actualizaciones se realizan primero en la carpeta de control correspondiente, conservan el nombre original y luego se reflejan en la rama `mvp-estancia`. No se crean archivos activos con nombres alternativos como `Bitacora_actualizada.md`, `ajustes_pendientes_actualizado.md` o `Instructivo_operacion(2).md`. Antes de sustituir una versión se comparan sus diferencias y se integran los datos únicos; no se sobrescribe información histórica sin revisión.

Esta actualización es documental: no modifica código, infraestructura AWS, datos de Aurora ni configuración de puertos.


## Complemento de evidencia de GitHub — Semanas 6 y 7

Durante la comparación con la versión de `Bitacora.md` que ya estaba en GitHub se localizaron detalles de ejecución que no aparecían en la copia de `Contexto`. Se integran aquí para conservar la evidencia histórica sin reemplazar los registros existentes.

### Semana 6 — Prueba integrada de generación

- La CLI `scripts/responder_cli.py` ejecutó el flujo de pregunta, recuperación, construcción del contexto, invocación de Claude Sonnet 4.6 y respuesta JSON.
- Para la prueba se verificó Aurora disponible, conectividad mediante SSM, acceso con `psql`, PostgreSQL 16.15 y disponibilidad del perfil de inferencia de Claude Sonnet 4.6 en `us-east-1`.
- Se registró una incidencia inicial por falta de `BEDROCK_MODEL_ID`; después se configuró la variable de entorno. También se resolvió un `ResourceNotFoundException` asociado a la habilitación de uso de Anthropic en Bedrock.
- La salida de prueba incluyó el fragmento `F3`, procedente del PPCU Hipódromo, sección 6.3, y advirtió que la fuente requería revisión jurídica.
- La respuesta se estructuró con campos como `status`, `question`, `answer`, `citations`, `limitations` y `model_id`. La validación de identificadores de cita solo comprueba que las referencias correspondan a fragmentos suministrados al modelo; no demuestra corrección jurídica.

### Semana 7 — Detalles de despliegue del backend

- Lambda `todo-derecho-vecino-api`: runtime Python 3.12, arquitectura x86_64, memoria 512 MB y timeout de 28 segundos; ejecución en subredes privadas.
- El rol de ejecución `TodoDerechoVecino-Lambda-Execution` incluye permisos para VPC, invocación de Bedrock y lectura del secreto de Aurora. Se documentaron endpoints privados para `bedrock-runtime`, `secretsmanager` y `logs`.
- API Gateway se desplegó como HTTP API con ruta `POST /consulta`, payload 2.0, etapa `$default` y despliegue automático. El throttling quedó configurado en 5 solicitudes por segundo y ráfaga de 10.
- La API permanece sin autenticación (`authorization_type = NONE`); el throttling no sustituye un control de acceso y el endpoint no es apto para producción.
- Las pruebas HTTP registradas fueron: consulta válida (200), cuerpo sin `question` (400) y método `GET` no definido (404). La consulta válida devolvió respuesta JSON con cinco fuentes.
- Estas pruebas acreditan el funcionamiento técnico del caso probado, no la calidad global del RAG, la cobertura del corpus ni la validez jurídica de las fuentes.

La información anterior se conserva como evidencia histórica recuperada de GitHub. No implica que esos estados de infraestructura sigan vigentes hoy; el estado actual debe comprobarse antes de operar AWS.

## Actualización del gobierno documental — 16 de noviembre de 2026

El usuario definió que los archivos de control ubicados en la raíz del repositorio GitHub, rama `mvp-estancia`, son las versiones canónicas del proyecto: `AGENTS.md`, `Bitacora.md`, `Instructivo_operacion.md` y `ajustes_pendientes.md`. Las copias alojadas en la Biblioteca del proyecto quedan como referencias secundarias y no constituyen una fuente maestra paralela. Cuando exista una diferencia, prevalece GitHub, salvo instrucción expresa del usuario para recuperar información concreta de una copia secundaria.

Se precisa también la función documental: `Instructivo_operacion.md` contiene los pasos y datos estables necesarios para encender el ambiente, cargar documentos, conectar y utilizar los componentes, y apagar DEV. `Bitacora.md` conserva la historia del desarrollo, decisiones, despliegues, resultados y evidencias.

La regla sustituye, a partir de esta fecha, la política de sincronización descrita en la entrada del 10 de noviembre de 2026. Esa entrada se conserva intacta como registro histórico de la decisión anterior.

Esta actualización modifica únicamente documentación en la rama `mvp-estancia`. No modifica código, corpus legal, datos de Aurora, configuración Terraform ni recursos AWS. El archivo de respaldo `Instructivo_operacion_2.md` queda fuera de esta actualización y no se modifica.

## Actualización — Corrección del endpoint del frontend publicado

**Fecha:** 16 de noviembre de 2026.

La auditoría del frontend público encontró que el `config.js` servido por CloudFront apuntaba al endpoint anterior `https://1zhgtujka8.execute-api.us-east-1.amazonaws.com/consulta`, mientras que el archivo local ya apuntaba al endpoint vigente `https://z4wmsm1i81.execute-api.us-east-1.amazonaws.com/consulta`.

Con autorización del usuario, se publicó únicamente `config.js` en el bucket `todo-derecho-vecino-frontend-857385469837-us-east-1`. No se modificaron otros objetos ni se invalidó la distribución. S3 confirmó una nueva versión del objeto (`_z8vwvN9GEwufC0rYZCQCLKXTl9hYyzl`), de 102 bytes y tipo `application/javascript`.

La verificación por HTTP de `https://d3oqt1m39hvkdh.cloudfront.net/config.js` devolvió `200`, el mismo ETag del objeto S3 y contenido idéntico al archivo local, con el endpoint vigente. La respuesta indicó `X-Cache: Miss from cloudfront`. Esta verificación confirma la configuración estática publicada; no se repitió una consulta funcional ni se hizo una nueva prueba desde navegador.

## Semana 9 — Integración E2E, verificación operativa y revisión de seguridad

**Fecha de corte:** 24 de noviembre de 2026.

### Objetivo de la semana

Verificar el flujo desplegado del MVP, integrar y probar la recuperación híbrida de la Tabla 22 del PPCU Hipódromo, revisar la operación básica en CloudWatch y realizar una revisión esencial de permisos IAM. Distinguir las pruebas técnicas reales de las pruebas offline y de la validación jurídica, que tienen alcances diferentes.

### 1. Despliegue del recuperador híbrido en Lambda

Se verificó el repositorio en la rama `mvp-estancia`. El código publicado correspondía al commit:

`1a138f7de8cee5a4cd83b2a06eac6205e0e13feb`

Se preparó un paquete específico para el despliegue híbrido, reutilizando las dependencias existentes e incorporando los módulos actuales de recuperación, generación de respuestas y prompt. El paquete fue validado mediante revisión de estructura, sintaxis y hashes de los archivos relevantes.

Datos de la publicación:

- Lambda: `todo-derecho-vecino-api`.
- Runtime: Python 3.12; arquitectura x86_64.
- Timeout: 28 segundos; memoria: 512 MB.
- ZIP: `build/lambda-deployment-hybrid-20261124.zip`.
- Tamaño: 21.36 MB.
- SHA-256: `a5e063be07052bf3f38683f9a882bc61f7c911badd02f3c1fb9e702ab7500032`.
- AWS confirmó `LastUpdateStatus: Successful` y coincidencia del `CodeSha256` esperado.

El despliegue actualizó el código de Lambda. No se modificaron Aurora, embeddings, tablas, Terraform, IAM, API Gateway ni el frontend durante esta publicación.

### 2. Pruebas reales del flujo híbrido

El endpoint vigente verificado el 24 de noviembre fue:

`https://z4wmsm1i81.execute-api.us-east-1.amazonaws.com/consulta`

La URL pública del frontend es:

https://d3oqt1m39hvkdh.cloudfront.net

#### 2.1 Consulta puntual de compatibilidad por API

Con autorización expresa para una sola invocación real de Bedrock, se ejecutó la consulta:

> ¿Es permitido el alojamiento y desayuno en zonificación H del PPCU Hipódromo?

Se enviaron explícitamente la actividad y la zonificación. La API respondió HTTP 200, con `status: answered` y el modelo `us.anthropic.claude-sonnet-4-6`.

El resultado recuperó el estado literal `permitido (*)`. La respuesta explicó que la condición aplica a inmuebles catalogados con Valor Relevante Sin Alterar, Valor Relevante Alterado y Valor Ambiental, por lo que es necesario verificar la catalogación del inmueble.

Las fuentes conservaron sus marcas de revisión. Se observó además que una cita de nota al pie presenta metadatos de artículo/sección que requieren cotejo con el PDF. La prueba demuestra el funcionamiento de ese caso puntual, no la validez jurídica de la interpretación ni la cobertura de todas las actividades y zonificaciones.

La autorización de consumo real de Bedrock correspondió a esa única consulta y quedó consumida. No se deben ejecutar nuevas consultas reales sin solicitar autorización específica.

#### 2.2 Consulta general de Tabla 22 desde CloudFront

El usuario probó desde la interfaz pública la pregunta:

> ¿Cuáles son los usos permitidos, condicionados y prohibidos en la Tabla 22 del PPCU Hipódromo?

La respuesta identificó la Tabla 22, sus siete zonificaciones y los estados recuperados. También incorporó las notas generales de los asteriscos. El usuario confirmó que la consulta funcionó.

La salida comenzó a presentar la matriz de actividades, pero se interrumpió antes de mostrarla completa. Por ello, la prueba acredita que CloudFront puede activar la recuperación general de Tabla 22 y presentar sus resultados, pero no acredita que toda la matriz se entregue completa ni que todas las celdas hayan sido cotejadas jurídicamente.

La tabla no contiene una categoría independiente denominada “condicionado”: deben conservarse los estados originales y las condiciones expresadas mediante asteriscos y notas. No se deben reinterpretar ni simplificar.

#### 2.3 Límite pendiente de la consulta puntual desde frontend

La inspección de `script.js` confirmó que el frontend envía únicamente `{question}`. La ruta estructurada puntual de Lambda requiere `activity` y `zonification` explícitos. Si faltan, el backend devuelve `missing_structured_parameters`; no debe inferir esos valores.

Por tanto, la consulta general de Tabla 22 desde CloudFront funciona en el caso probado, pero la interfaz todavía no captura ni envía los dos parámetros para una consulta puntual de compatibilidad. Este ajuste queda registrado para seguimiento en S9-16.

### 3. Pruebas automatizadas y alcance de la evidencia

Se reportaron 119 pruebas aprobadas en ocho archivos de pruebas relacionados con la integración híbrida. Son pruebas offline/unitarias con mocks; no equivalen a 119 pruebas contra AWS ni a 119 invocaciones reales de Bedrock.

La evidencia real de esta actualización se limita a la consulta puntual por API autorizada y a la consulta general de Tabla 22 confirmada por el usuario desde CloudFront. No se considera una evaluación exhaustiva de escenarios válidos, evidencia insuficiente, errores técnicos, carga, calidad del RAG o exactitud jurídica.

### 4. Revisión de CloudWatch

Se inspeccionó el grupo de logs:

`/aws/lambda/todo-derecho-vecino-api`

Resultados observados:

- Grupo de logs activo.
- Retención configurada a 14 días.
- Tamaño almacenado observado: 21,149 bytes.
- Streams recientes con eventos del 24 de noviembre.
- Eventos `REPORT` con duración, memoria utilizada e inicialización de Lambda.

En cuatro ejecuciones recientes se observaron duraciones aproximadas de 6.9 a 12.4 segundos, con memoria máxima cercana a 106–108 MB, sobre una configuración de 512 MB.

Esta evidencia confirma el funcionamiento básico de CloudWatch para los logs de Lambda. No se correlacionó de forma concluyente cada invocación exitosa y fallida con su request ID ni se verificó en esta revisión el contenido completo de todos los campos registrados. Tampoco demuestra que exista un historial de preguntas y respuestas o un dataset de evaluación. El usuario consideró demostrado el funcionamiento básico de CloudWatch.

### 5. Revisión esencial de IAM — solo lectura

No se modificaron políticas, roles, usuarios ni grupos.

#### 5.1 Rol de ejecución Lambda

Rol: `TodoDerechoVecino-Lambda-Execution`.

- Estado de Lambda: `Active`; última actualización: `Successful`.
- Relación de confianza limitada al servicio `lambda.amazonaws.com`.
- Política administrada adjunta: `AWSLambdaVPCAccessExecutionRole`.
- Una política en línea de aplicación con permisos de invocación de Bedrock y lectura del secreto de Aurora.
- El valor configurado en `DB_SECRET_ARN` coincide exactamente con el ARN autorizado en `secretsmanager:GetSecretValue`.
- `BEDROCK_MODEL_ID` está configurado como `us.anthropic.claude-sonnet-4-6`.

La revisión esencial no encontró permisos administrativos generales en el rol de ejecución. La política administrada de acceso VPC conserva permisos de administración de interfaces de red requeridos por Lambda en VPC.

#### 5.2 Rol de despliegue Terraform

Rol: `TodoDerechoVecino-TerraformDeployRole`.

- Su relación de confianza permite asumirlo al usuario `Administrator-V3`.
- No tiene políticas administradas adjuntas.
- Tiene una política en línea: `TodoDerechoVecino-TerraformDeployPolicy`.
- Los permisos de VPC y CloudFront incluyen acciones con `Resource: "*"`.
- El bloque `ManageTerraformDeployRole` permite modificar la relación de confianza y agregar, quitar o eliminar políticas del propio rol.
- Los permisos S3 están más acotados a buckets con prefijo `todo-derecho-vecino-*` y al bucket específico del frontend.
- No tiene `PermissionsBoundary`.

Conclusión: el rol es funcional para despliegues, pero no cumple estrictamente el principio de mínimo privilegio. La capacidad de modificar sus propios permisos es el hallazgo de mayor relevancia. Se recomienda diseñar una separación entre administración del rol y operación cotidiana de despliegue antes de modificarlo.

#### 5.3 Usuario administrador

El usuario `Administrator-V3` no tiene políticas en línea. Su política administrada directa es `IAMUserChangePassword`; sin embargo, pertenece al grupo `Admin-V3`, al que está adjunta la política administrada `AdministratorAccess`.

Por pertenecer a ese grupo, el usuario tiene privilegios administrativos sobre la cuenta AWS. Se recomienda reservar esta identidad para tareas administrativas excepcionales y utilizar una identidad de despliegue con permisos acotados para la operación ordinaria. No se retiraron permisos ni se alteró el grupo.

### 6. Estado de los objetivos de Semana 9

**Avances comprobados:**

- Recuperación híbrida desplegada en Lambda.
- Consulta puntual de compatibilidad probada por API con parámetros explícitos y una invocación real autorizada de Bedrock.
- Consulta general de Tabla 22 probada desde CloudFront.
- Logs básicos de Lambda comprobados en CloudWatch.
- Revisión esencial de los roles Lambda y Terraform y del usuario/grupo administrador.
- Identificación de los límites actuales de la interfaz para consultas puntuales.

**Pendientes que impiden declarar cerrada la semana:**

1. Completar la prueba E2E con casos válidos, evidencia insuficiente y errores técnicos; conservar evidencia diferenciada de pruebas reales y offline.
2. Resolver mediante decisión y autorización el hardening del rol Terraform y la separación de la identidad administrativa.
3. Verificar el throttling real de API Gateway; el valor histórico de referencia es 5 solicitudes por segundo y ráfaga 10, pero no se volvió a comprobar su configuración efectiva en esta revisión.
4. Inspeccionar el contenido de logs y determinar qué datos de las consultas registra actualmente el código, sin confundir logs operativos con dataset de evaluación.
5. Correlacionar y diagnosticar la incidencia HTTP 500 observada el 23 de noviembre.
6. Incorporar al frontend la captura explícita de actividad y zonificación para compatibilidad puntual.
7. Definir un conjunto fijo y versionado de evaluación, métricas de recuperación y rúbrica humana de respuestas y citas.
8. Definir la política mínima de telemetría y privacidad antes de registrar consultas reales para análisis.
9. Completar el cotejo jurídico y visual de Tabla 22, sus notas y metadatos de citas; conservar las marcas de revisión.

La autenticación de la API permanece diferida a Semana 10 por decisión previa. La mejora de visualización de resultados de Tabla 22 se considera una mejora posterior de interfaz, no un requisito técnico ya completado en Semana 9.

### 7. Conclusión de Semana 9

Al 24 de noviembre existe evidencia de que la recuperación híbrida está desplegada y funciona en los escenarios puntuales probados, incluyendo la consulta general de Tabla 22 desde CloudFront. También se comprobó la operación básica de CloudWatch y se completó una revisión esencial de IAM.

La semana presenta avances sustanciales, pero no debe declararse cerrada todavía. Persisten pendientes de mínimo privilegio, pruebas E2E más amplias, evaluación reproducible, diagnóstico de errores, telemetría/privacidad y revisión jurídica. La recuperación técnica de una celda o fragmento no equivale a una autorización administrativa ni a una validación legal definitiva.

**Esta entrada documenta exclusivamente actividades, resultados y pendientes de Semana 9. No modifica código, datos de Aurora, corpus legal, Terraform ni recursos AWS.**

## Actualización — Organización de pruebas experimentales del parser PPCU

### Propósito de la carpeta de pruebas

Se trasladaron a `tests/` tres archivos que originalmente se encontraban en
`experimental/`:

- `ppcu_parser_proto.py`: prototipo de parser jerárquico para el PPCU Hipódromo.
- `test_ppcu_parser.py`: pruebas automatizadas de encabezados, jerarquía,
  integridad de tablas, notas, referencias gráficas, páginas y conservación
  del texto fuente.
- `comparativa_resultados.py`: herramienta de comparación cuantitativa y
  cualitativa entre el parser experimental y la línea base histórica de
  52 fragmentos.

### Razón de su conservación

Estos archivos constituyen una línea experimental de investigación y
evaluación del procesamiento documental del PPCU Hipódromo. Su finalidad es
estudiar si una segmentación jerárquica permite conservar mejor la estructura
normativa, los apartados, las tablas, las referencias gráficas y la
procedencia del texto original.

Se conservan dentro de `tests/` porque su función es evaluar y documentar
comportamientos del procesamiento documental, no ejecutar el procesamiento
productivo del MVP.

### Límites de uso

- El prototipo no sustituye al procesador documental productivo.
- No modifica los chunks históricos ni regenera embeddings.
- No modifica la base de datos Aurora ni la infraestructura AWS.
- Sus resultados son evidencia experimental y requieren revisión técnica
  y humana.
- No constituyen validación jurídica del corpus ni autorización para integrar
  el parser al pipeline productivo.

Cualquier integración futura deberá evaluarse por separado y contar con
autorización expresa.

### Resultados de ejecución

- Pruebas del parser: 36 aprobadas, 0 fallidas.
- Comparativa contra línea base: 250 fragmentos experimentales frente a
  52 históricos.
- Integridad del archivo histórico: SHA256 coincidente; 316,017 bytes
  y 52 fragmentos.
- El parser experimental reconoció 27 tablas, conservó 4 referencias
  gráficas y produjo 248 fragmentos con jerarquía.
- Los fragmentos menores de 120 caracteres disminuyeron de 49 a 9.
- No se detectaron regresiones mediante los controles automatizados
  de la comparativa.

### Observaciones pendientes de revisión humana

- Verificar la representación de la sección histórica 3.1.
- Revisar el ejemplo antes/después que muestra una secuencia de
  signos de igualdad como fragmento.
- Confirmar que las tablas, notas, condiciones y referencias gráficas
  conservan su significado y contexto normativo.

Los resultados son experimentales. No constituyen validación jurídica
ni autorizan la sustitución del procesador documental productivo.

## Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva

**Fecha de registro:** 25 de noviembre de 2026  
**Rama:** `mvp-estancia`  
**Alcance de esta actualización:** registro documental del plan y del informe inicial de Cline. No acredita por sí mismo que las actividades técnicas descritas hayan sido ejecutadas o validadas de manera independiente.

### Objetivo de Semana 10

Consolidar el MVP de Todo Derecho Vecino mediante una revisión exhaustiva, reproducible y ordenada del corpus, sus artefactos derivados, la recuperación, las pruebas, la interfaz, la operación y la seguridad. El criterio rector es verificar cada punto y subpunto de la ruta de trabajo en orden, aunque varias tareas compatibles se agrupen en un mismo prompt de Cline. La agrupación de tareas no elimina la obligación de informar el resultado de cada punto por separado.

### Método de trabajo y control de avance

1. Cada paquete de trabajo deberá enumerar explícitamente los puntos y subpuntos que aborda.
2. Cline deberá marcar cada punto como **Comprobado**, **Parcial**, **Pendiente**, **Bloqueado** o **No aplica**, e incluir evidencia concreta: archivo/ruta, sección o identificador, comando ejecutado y resultado.
3. No se marcará un punto como completado por una inspección superficial, por la existencia de un archivo o por una afirmación sin evidencia reproducible.
4. Cuando una validación dependa de una fuente original, se cotejará contra esa fuente; los JSON, chunks, embeddings, informes anteriores y resúmenes no sustituyen al PDF o texto fuente.
5. Se preservarán los archivos originales, el historial y las marcas `needs_review`/`pendiente_revision`. No se inventará contenido ni se resolverán ambigüedades normativas por inferencia.
6. Se diferenciarán claramente las pruebas offline/mock, las pruebas locales con servicios reales, las pruebas AWS, las pruebas E2E y la revisión jurídica humana.
7. Se trabajará primero en local. No se ejecutarán invocaciones reales de Bedrock, cargas a Aurora, despliegues, cambios IAM/Terraform, modificaciones de API/frontend, commits/push ni destrucción/reconstrucción de DEV sin autorización específica.
8. Antes de cualquier modificación se revisarán la rama, el estado del árbol y el diff. Se preservará la eliminación local reportada de `tests/test_lambda_function.py` hasta conocer su origen y propósito; no se restaurará ni eliminará automáticamente.

### Ruta de trabajo ordenada

#### M1. Integridad de fuentes y procesamiento documental

**M1.1 PPCU Hipódromo**
- Cotejar el PDF fuente completo, el índice, el texto revisado y el JSON de chunks.
- Verificar individualmente las nueve secciones reportadas como omitidas: `1.8 Usos del Suelo`, `1.14 Vivienda`, `3.4.1 Usos del Suelo`, `3.6 Transporte`, `3.10 Vivienda`, `4.2 Zonificación`, `4.4 Polígonos de Actuación`, `V. Estrategia Económica` y `VI. Acciones Estratégicas`.
- Verificar individualmente las cuatro fusiones reportadas: `II. Imagen Objetivo` con `III. Estrategia de Desarrollo Urbano`; `1.24.4 Pronóstico` con encabezados posteriores; `3.14 Espacio Público` con `IV. Ordenamiento Territorial`; y `4.4 Polígonos de Actuación` con `V/VI`.
- Comprobar las líneas/fragmentos citados en el informe de Cline y registrar el identificador exacto del chunk, página PDF y encabezado fuente.
- Confirmar que los apartados realmente omitidos no estén conservados en otro artefacto o bajo una estructura diferente. No asumir que un encabezado ausente del JSON implica que el contenido está perdido sin revisar el texto completo.
- Evaluar jerarquía, continuidad, límites de chunk, contenido discontinuo, referencias cruzadas, páginas, tablas, notas y procedencia.

**M1.2 PDDU Cuauhtémoc**
- Verificar el título ya corregido contra el PDF; no volver a cambiarlo sin evidencia concreta.
- Cotejar el índice completo con los chunks actuales y documentar cada apartado ausente, incluida la discrepancia reportada entre 13 chunks y la estructura del documento.
- Confirmar los 17 cuadros identificados y sus títulos, páginas y ubicación; no usar informes con nombres de PPCU como evidencia de cuadros PDDU sin confirmar que corresponden a la fuente correcta.
- Confirmar que los Cuadros 15 y 16 son prioritarios: usos del suelo y normas de ordenación sobre vialidad.

**M1.3 Tres leyes**
- Revisar los artefactos de la Ley de Establecimientos Mercantiles, Ley de Desarrollo Urbano del DF y Ley de Cultura Cívica.
- Resolver documentalmente los desfases de versión reportados: config v2 frente a archivo v1 para Establecimientos Mercantiles; config v6.1 frente a archivo v6.4 para Desarrollo Urbano.
- Verificar configuración, fuente, fecha/versionado, chunks, embeddings, índice y cobertura por documento.
- Revisar la clasificación `tipo_disposición` y las marcas de revisión; no disminuir `needs_review` sin criterio probado y revisión humana.
- No declarar vigencia jurídica sin fuente oficial y comprobación jurídica.

**Criterio de aceptación M1:** cada discrepancia del índice y cada fusión/omisión queda cotejada contra fuente primaria, con evidencia trazable y resolución documentada o bloqueo explícito. No se regeneran artefactos hasta que la fuente y la estructura estén validadas.

#### M2. Chunks, embeddings y trazabilidad local

- Validar el esquema de chunks con el procesador productivo existente; no crear un segundo pipeline de chunking.
- Confirmar conteos por documento, jerarquía, encabezados, citas, páginas, metadatos y flags de revisión.
- Verificar correspondencia entre chunks fuente y segmentos de embeddings, considerando que un chunk puede producir varios segmentos.
- Confirmar modelo `amazon.titan-embed-text-v2:0`, dimensión 1024, identificadores, texto fuente, procedencia y asociación chunk/documento.
- Revisar duplicados, segmentos inesperados, embeddings huérfanos y diferencias entre los conteos históricos (1,235 chunks fuente y 1,369 segmentos reportados).
- Generar o regenerar chunks/embeddings únicamente después de resolver M1 y solo en local. No llamar Bedrock ni cargar Aurora en este paquete.
- Preservar artefactos existentes; no sobrescribir sin respaldo, comparación y autorización.

**Criterio de aceptación M2:** artefactos reproducibles, validación de correspondencia sin discrepancias no explicadas, conteos por documento y reporte de cualquier excepción. Los resultados deben ser verificables mediante comandos registrados.

#### M3. Inventario y estructuración de tablas/cuadros

**M3.1 PPCU**
- Inventariar y clasificar las Tablas 1–21 y 24, incluyendo título, páginas, estructura, notas, símbolos y relación con el texto.
- Tabla 22: conservar el registro existente de 357 celdas (51 actividades × 7 zonificaciones) y estados literales. Auditar procedencia y correspondencia visual.
- Mantener pendiente el significado jurídico de `permitido (*)` en el registro 29 (J-25); no inferir resolución.
- Tabla 23: no concluir que no existe hasta completar el cotejo visual exhaustivo del documento fuente.
- No convertir automáticamente tablas en embeddings ni modificar Aurora durante el inventario.

**M3.2 PDDU**
- Confirmar el inventario de 17 cuadros.
- Estructurar primero Cuadros 15 y 16, conservando `cuadro_id`, zonificaciones/celdas, estado original, páginas fuente y notas.
- No cargar ni modificar datos hasta validar el esquema y la extracción.

**Criterio de aceptación M3:** inventario completo con ubicación y estado de cada tabla/cuadro; los elementos prioritarios cuentan con representación estructurada y trazable o un bloqueo documentado.

#### M4. Cobertura del retriever e integración de recuperación estructurada

- Medir cobertura y diversidad de recuperación por cada uno de los cinco instrumentos del MVP.
- Verificar que las consultas semánticas no excluyan documentos por ranking global y registrar resultados por consulta y fuente.
- Evaluar la recuperación estructurada de Tabla 22 y definir cómo se integrarán otros cuadros/tablas sin inferir celdas ausentes.
- Revisar la integración actual en el backend/Lambda solo después de estabilizar el contrato de datos y de recuperación.
- No cambiar la estrategia de retrieval sin línea base, hipótesis, evaluación controlada y pruebas de regresión.

**Criterio de aceptación M4:** métricas y resultados por instrumento, conjunto de consultas versionado, cobertura/diversidad documentada y evidencia de que la recuperación estructurada se activa en los casos previstos.

#### M5. Pruebas reproducibles y evaluación

- Separar pruebas unitarias, offline/mock, integración local, integración AWS, E2E y evaluación jurídica humana.
- Revisar la existencia y contenido de los archivos de evaluación Semana 5; no asumir que un resultado histórico de Precision@5 representa la calidad actual.
- Fijar preguntas, fuentes/chunks esperados, criterio de relevancia, métricas (Precision@k/Recall@k cuando proceda) y rúbrica humana.
- Guardar salidas completas, IDs estables, scores, configuración, errores y anotaciones.
- Registrar cada prueba ejecutada y no afirmar aprobación sin comando y salida verificable.

**Criterio de aceptación M5:** evaluación reproducible, resultados trazables y distinción explícita entre evidencia técnica y validación jurídica.

#### M6. Arquitectura, API y experiencia de usuario

- Elaborar primero diagnóstico de arquitectura y dependencias; no reorganizar carpetas ni servicios por anticipado.
- Revisar contrato entre frontend, API, Lambda, retriever, recuperación estructurada y generador.
- Mantener pendiente la captura explícita de actividad y zonificación en frontend para consultas puntuales de Tabla 22 (S9-16).
- Revisar presentación de citas, tablas/matrices largas, estados de evidencia insuficiente y errores.
- Copilot se utilizará para frontend solo cuando el contrato de datos y recuperación esté estabilizado; Cline y Copilot no deben editar simultáneamente los mismos archivos.

**Criterio de aceptación M6:** propuesta de arquitectura respaldada por diagnóstico, contrato API documentado y pruebas de los flujos afectados antes de modificar UI/backend.

#### M7. Instructivo y replicación de AWS

- Actualizar `Instructivo_operacion.md` con la secuencia local y operativa vigente.
- Documentar identificación dinámica de recursos tras reconstrucciones Terraform, recuperación segura de Secrets Manager, túnel SSM, PGPASSFILE/PGPASSWORD, inicialización, carga y verificación.
- Diferenciar infraestructura persistente `terraform/base` de DEV efímero `terraform/dev`.
- Preparar una prueba de reconstrucción reproducible, pero no ejecutarla hasta autorización específica.
- Verificar el estado real de AWS antes de cualquier operación; no asumir que el estado histórico sigue vigente.

**Criterio de aceptación M7:** instructivo consistente con los scripts y outputs actuales, sin IDs efímeros obsoletos ni secretos.

#### M8. Seguridad, operación y cierre de DEV

- Revisar privacidad y contenido de logs, correlación de éxito/fallo, diagnóstico HTTP 500, throttling, autenticación y control de acceso.
- Revisar los pendientes S9 y S10 vinculados a logs, telemetría, errores, parámetros frontend, autenticación y presentación de matrices.
- No modificar IAM ni autenticación sin propuesta, revisión y autorización.
- Ejecutar pruebas E2E y replicación AWS únicamente con autorización específica.
- Destruir/reconstruir DEV solo al final, con aprobación explícita y comprobación de que los artefactos persistentes están respaldados; nunca afectar `terraform/base`.

**Criterio de aceptación M8:** riesgos y decisiones documentados, pruebas operativas diferenciadas, procedimiento reproducible y estado final de AWS confirmado.

### Registro del informe inicial de Cline — 25 de noviembre de 2026

Cline informó los siguientes resultados preliminares:

- PPCU: identificó las nueve omisiones y cuatro fusiones enumeradas en M1.1.
- PDDU: reportó 17 cuadros y señaló los Cuadros 15/16 como pendientes de JSON estructurado. El título del PDDU se considera ya corregido.
- Leyes: reportó chunks, embeddings e índice existentes; señaló los desfases de versión de Establecimientos Mercantiles y Desarrollo Urbano, y la alta proporción de `tipo_disposición` con `needs_review`.
- Artefactos: reportó 1,235 chunks fuente, 1,369 segmentos de embeddings y dimensión 1024.
- Tablas: reportó Tabla 22 con 357 celdas; Tablas PPCU 1–21 y 24 sin estructura normalizada; Tabla 23 no localizada.
- Pruebas: el informe afirma integridad JSON, dimensión y correspondencia chunk/embedding; sin embargo, los comandos descritos al cierre se limitan principalmente a inspección de Git/JSON. Estas afirmaciones quedan **reportadas por Cline, pendientes de reproducir y validar con comandos y salidas explícitos**.
- Cline indicó que no generó nuevos chunks ni embeddings y que no cargó Aurora ni invocó AWS/Bedrock.

**Evaluación de estado:** este informe es una inspección preliminar, no el cierre de M1 ni M2. La auditoría contra PDF, la resolución de omisiones/fusiones, la validación completa de artefactos y la aceptación de chunks/embeddings siguen pendientes. No se debe avanzar a M3 como trabajo de implementación hasta cerrar o documentar formalmente los criterios de M1 y M2.

### Siguiente paquete de trabajo

Preparar un único prompt de Cline para **M1 exclusivamente**: extracción y corrección de fuentes/artefactos, conforme a la actualización modular del 1-dic-2026. Enumerar cada subpunto, trabajar en orden y reportar archivo, ID/página, comando, resultado y evidencia. No iniciar M2, regenerar embeddings en lote, cargar Aurora ni desplegar. Si no puede confirmarse la fuente oficial, versión o estructura, detener ese punto y registrar el bloqueo. M2 solo se habilita tras el reporte y aceptación de M1.

### Restricciones vigentes

No se autoriza en esta entrada:
- despliegue o modificación de AWS/Terraform/IAM;
- carga, modificación o destrucción de datos Aurora;
- invocación real de Bedrock;
- modificación de retriever, API o frontend;
- reorganización de carpetas;
- commit/push de cambios de código;
- destrucción o reconstrucción de DEV.

Esta entrada registra el plan y el estado reportado. Las actividades se considerarán completadas únicamente cuando se incorporen evidencias verificables y la revisión correspondiente.

---

## Semana 10 — Actualización del plan y secuencia modular (1 de diciembre de 2026)

**Esta actualización prevalece sobre la secuencia anterior en lo relativo al orden de ejecución y al alcance inmediato.** El trabajo operativo actual permanece en **M1: extracción y corrección de fuentes/artefactos de extracción**. M2 y los módulos posteriores no se consideran iniciados ni aprobados por el solo hecho de estar descritos aquí.

### Organización modular del pipeline documental

La modularización se hará sobre el procesador existente, no mediante la creación de un segundo pipeline paralelo. Antes de dividir código, Cline debe identificar las funciones actuales, sus entradas/salidas y dependencias; proponer límites de módulos y pruebas de caracterización. No reorganizar carpetas ni refactorizar de manera amplia durante la corrección de M1.

| Módulo | Responsabilidad | Entrada | Salida / criterio de aceptación | Estado |
|---|---|---|---|---|
| **M1. Extracción** | Leer PDF; extraer texto digital; aplicar OCR solo donde el texto no sea utilizable; conservar páginas y procedencia; extraer tablas/cuadros a JSON con estructura; convertir gráficos/figuras relevantes en fichas descriptivas vinculadas a página y figura. Corregir las fuentes y artefactos de extracción identificados en el ODS. | PDF oficial/versionado y configuración del documento | Texto/JSON/fichas con referencias de página, IDs estables y sin pérdida silenciosa; cambios comparables con los artefactos existentes. No genera embeddings ni carga Aurora. | **En curso; único módulo activo** |
| **M2. Calidad de extracción** | Pruebas de integridad y cotejo contra fuente: cobertura de índice, encabezados, artículos/apartados, tablas, notas, transitorios, OCR, páginas, continuidad y ausencia de truncamientos/duplicados. | Salidas de M1 + PDF fuente | Reporte por instrumento y elemento: aprobado, discrepancia o bloqueo, con ubicación exacta y evidencia. M1 no se cierra si quedan discrepancias sin resolver o bloqueadas explícitamente. | Pendiente de habilitación tras M1 |
| **M3. Chunking, metadatos y configuración de búsqueda/vectorización** | Aplicar el procesador productivo para segmentar por unidad normativa/documental; definir metadatos, estrategia de chunking y parámetros de búsqueda/vectorización; preservar jerarquía, notas, tablas y citas. | Fuentes y extracción aprobadas por M1/M2 | Chunks trazables, metadatos validados y configuración versionada. No duplicar el chunker ni inferir contenido. | No iniciado |
| **M4. Calidad de vectorización** | Validar correspondencia chunk-segmento, modelo/dimensión, IDs, texto fuente, conteos, duplicados, segmentos huérfanos y reproducibilidad. | Chunks/metadatos/configuración aprobados | Reporte reproducible por instrumento; cualquier diferencia explicada. | No iniciado |
| **M5. Recuperación** | Evaluar recuperación semántica y estructurada, cobertura por instrumento y recuperación de tablas/celdas/notas. | Artefactos M4 + conjunto de consultas versionado | Resultados y métricas separadas por tipo de recuperación; sin afirmar calidad jurídica por score técnico. | No iniciado |
| **M6. Generación y citas** | Revisar prompt, suficiencia de evidencia, fidelidad y citas. | Contexto recuperado validado | Pruebas de respuestas y citas; revisión jurídica humana separada. | No iniciado |
| **M7. Integración, API y frontend** | Verificar contrato y experiencia de usuario después de estabilizar datos y recuperación. | Módulos anteriores aprobados | Pruebas de integración/E2E y manejo de evidencia insuficiente/errores. | No iniciado |
| **M8. Evaluación, operación y entrega** | Evaluación reproducible, seguridad, documentación, demo y cierre controlado de DEV. | Evidencia de módulos anteriores | Informe de cierre, artefactos respaldados y decisiones pendientes explícitas. | No iniciado |

### M1 — Alcance de ejecución actual

#### M1.0 Control previo
1. Confirmar rama `mvp-estancia`, estado local y diff antes de editar.
2. Identificar el procesador productivo y los scripts ya existentes; no crear otro extractor/chunker.
3. Registrar para cada archivo la versión, fuente oficial, URL, fecha de consulta y hash cuando estén disponibles.
4. Conservar copia y comparación de los artefactos previos; no sobrescribir silenciosamente.
5. Separar corrección de extracción de actualización de vigencia jurídica.

#### M1.1 Leyes: versiones y correcciones identificadas en `Cambios en leyes.ods`
- **Establecimientos Mercantiles:** cotejar PDF 5.7 con fuente oficial (reforma indicada al 21-ago-2026); actualizar texto y chunks derivados de 5.4 solo después de verificar la fuente. Revisar las diferencias del ODS, incluidas las adiciones/cambios de los arts. 2 y 10. Dividir el chunk `1f3c7123aebb`: Transitorios Primero–Décimo Primero por separado del bloque “Transitorios del Decreto”, con un chunk independiente por transitorio de decreto. Revisar art. 4 fr. XIII bis y el efecto de la controversia constitucional 252/2023 mediante fuente SCJN; dejar la conclusión jurídica a revisión humana.
- **Desarrollo Urbano del DF:** cotejar versión 5.2 (reforma indicada al 22-jul-2026) con fuente oficial. Corregir los encabezados OCR de arts. 18, 60 y 90 y revisar chunks `d74b1b280a0e`, `7f1faf1d2444` y `cb2bfbaa50ce`. Incorporar los transitorios ausentes del texto/chunks con referencias de página.
- **Cultura Cívica:** cotejar versión 3.1 (reforma indicada al 21-ago-2026) con fuente oficial. Revisar art. 29, art. 31 (tipo C, rango 21–50 UMA reportado en el ODS) y art. 32 como tabla estructurada; verificar transitorios. No tratar el resumen de diferencias como sustituto del PDF oficial.

#### M1.2 PDDU Cuauhtémoc
1. Verificar el JSON de Cuadro 15 reportado como 118 actividades/826 celdas; comprobar esquema, valores, procedencia y `nota_celda`.
2. Verificar que zonificación `CB` sea admitida por el esquema y no se descarte.
3. Mantener Cuadro 16 fila 3 cotejada según el ODS; procesar página 106 como parte de tabla, no inferir desde texto lineal.
4. Eliminar la referencia errónea a “Cuadro 17-B”: el ODS indica que no existe con ese nombre en el PDF. Identificar el cuadro real por título/página antes de validar las filas/continuaciones.
5. Mantener el inventario general de cuadros abierto; el avance de Cuadro 15 no cierra J-19 completo.

#### M1.3 PPCU Hipódromo
1. Definir criterios concretos para el JSON de Tabla 20, que abarca páginas 60–61: reglas, campos, notas y referencias a fuente.
2. Conservar Tabla 22 como estructura separada; el ODS reporta 357 celdas y revisión de actividades/estados. J-25 permanece abierto por el significado de `permitido (*)` en el registro 29.
3. Regenerar `PPCU_Hipodromo_reviewed_chunks.json` desde el procesador productivo solo después de validar la fuente y estructura; no regenerar embeddings ni cargar Aurora en M1.
4. No concluir que Tabla 23 existe o no existe hasta terminar cotejo visual de numeración, títulos y continuidad del PDF.

#### M1.4 Criterios de calidad para cada salida de extracción
- JSON parseable y conforme al esquema vigente.
- IDs únicos y no vacíos; relación explícita con documento, página y artículo/apartado/tabla/figura.
- Valores y estados literales conservados, sin desplazamientos entre filas/columnas, truncamientos ni pérdida de notas.
- OCR identificado como tal y cotejado donde afecte contenido normativo.
- Gráficos/fichas descriptivas vinculados a la figura y página fuente; no inventar texto ilegible.
- `needs_review` se conserva hasta revisión que autorice su cambio.
- Reporte de discrepancias con archivo, ID, página, fragmento, comando y resultado.

**Gate de M1:** detenerse y reportar si la fuente oficial/versionado no puede confirmarse, existe discrepancia normativa, el esquema no admite un valor literal, o una tabla/figura no puede reconstruirse sin inferencia. No avanzar a M2 hasta entregar matriz de M1 con evidencias y bloqueos; no avanzar a M3/M4 hasta aprobar M2.

### Estado de asuntos vinculados
- J-22 se registra como cerrado técnicamente por la integración híbrida probada en Semana 9; no cierra validación jurídica ni captura de parámetros en frontend.
- J-19 queda parcial: Cuadro 15 estructurado/revisado; inventario total de cuadros sigue abierto.
- J-25 permanece abierto.
- Las reformas/versiones de las tres leyes son tareas de cotejo y actualización de extracción, no confirmación automática de vigencia jurídica.

### Restricciones que siguen vigentes
Durante M1: no invocar Bedrock, no cargar ni modificar Aurora, no desplegar, no cambiar IAM/Terraform, no modificar API/frontend, no regenerar embeddings, no hacer commit/push de código ni destruir/reconstruir DEV sin autorización específica. Esta actualización documental no autoriza esas acciones.



---

## Actualización de avances de Semana 10 — 6 de diciembre de 2026

**Rama:** `mvp-estancia`  
**Fuente principal de control:** GitHub, archivos `Bitacora.md` y `ajustes_pendientes.md` en la raíz de esta rama.  
**Alcance:** consolidación de los avances de auditoría documental M1, correcciones del procesador y revisión humana de la tabla de Acciones Prioritarias del PPCU. Esta entrada no declara cerrado M1 ni la Semana 10.

### 1. Criterio de control documental

Se establece por decisión del usuario que la versión de los documentos de control alojada en GitHub, rama `mvp-estancia`, será la referencia principal para continuar el proyecto. Las copias locales deberán mantenerse alineadas con esta versión; no se deben sobrescribir cambios locales sin compararlos previamente.

En esta actualización se sincronizan los dos documentos expresamente indicados:
- `Bitacora.md`
- `ajustes_pendientes.md`

No se modifican `AGENTS.md`, `Instructivo_operacion.md`, código, infraestructura, datos de Aurora, embeddings ni archivos del corpus.

### 2. Auditoría M1 de los cinco instrumentos

Durante la revisión documental del 1 de diciembre se identificaron y cotejaron los cinco PDF fuente del corpus MVP:

| Instrumento | Páginas PDF | Resultado de la auditoría documental |
|---|---:|---|
| PPCU Hipódromo | 122 | Índice, apartados, tablas y elementos de instrumentación revisados. Se identificaron 33 elementos; 21 cotejados, 10 parciales y 2 pendientes. |
| PDDU Cuauhtémoc | 316 | Cuadros 1–17 inventariados; Cuadro 15 y Cuadro 16 revisados. Se confirmó que no existe un «Cuadro 17-B» con ese nombre. |
| Ley de Establecimientos Mercantiles CDMX | 62 | Cobertura de los artículos 1–81 y transitorios cotejada; cobertura documental 62/62 páginas. |
| Ley de Desarrollo Urbano del DF | 69 | Artículos 1–110, artículos 18, 60 y 90 y transitorios cotejados; cobertura documental 69/69 páginas. |
| Ley de Cultura Cívica CDMX | 59 | Artículos 1–142, artículo 28 BIS, tabla del artículo 32 y transitorios cotejados; cobertura documental 59/59 páginas. |

La auditoría de las leyes se realizó sobre los PDF incorporados al corpus. No implica actualización normativa ni dictamen de vigencia jurídica.

### 3. PPCU Hipódromo: extracción, tablas y revisión humana

- Se cotejaron los 122 folios del PDF y se corrigieron las nueve omisiones y fusiones de secciones previamente identificadas en los artefactos de extracción.
- Se confirmó que la Tabla 23 no aparece en el documento: la numeración pasa de la Tabla 22 (página 80) a la Tabla 24 (página 89), y se realizó un barrido del documento completo.
- La Tabla 20 fue cotejada en sus diez filas.
- El inventario de elementos del PPCU conserva el estado diferenciado: 21 cotejados, 10 parciales y 2 pendientes. El inventario excluye gráficas y mapas.
- Permanece pendiente resolver la calidad de la imagen de la matriz de intervención/catalogación de la página 119, cuya resolución impide un cotejo completo. No se deben completar valores por inferencia.

### 4. PDDU Cuauhtémoc

- Cuadro 15: 118 actividades y 826 celdas; revisión puntual de consistencia geométrica 84/84.
- Cuadro 16: revisión de cinco elementos, 5/5.
- Se verificaron las páginas 105–106 y la referencia a CB.
- Se corrigió documentalmente la referencia a «Cuadro 17-B»: no existe como cuadro independiente en el PDF; el elemento localizado es el Cuadro 17 de la página 97.

Estos resultados acreditan revisión de extracción y estructura, no validación jurídica de cada uso o condición.

### 5. Corrección del procesador — J-28

El 1 de diciembre se corrigió `legal_document_processor.py` para atender fechas de portada, encabezados OCR malformados, dígitos partidos, transitorios como unidades propias y conservación de preámbulos de fracciones.

Se regeneraron localmente únicamente los derivados de las tres leyes:
- Ley de Establecimientos Mercantiles: 321 a 343 chunks.
- Ley de Desarrollo Urbano del DF: 397 a 418 chunks.
- Ley de Cultura Cívica: 452 a 489 chunks.

Se registraron metadatos propios para los artículos 18, 60 y 90 de la LDU y separación de los artículos 46 y 47 de la LCC. J-28 queda documentado como corregido. No se regeneraron embeddings ni se cargó Aurora como parte de esta corrección.

### 6. Tabla de Acciones Prioritarias PPCU — revisión humana

Se construyó y revisó el archivo:

`leyes_cdmx/tablas_estructuradas/PPCU_Hipodromo_acciones_prioritarias.json`

La estructura conserva:
- 10 bloques jerárquicos;
- 31 acciones prioritarias;
- 32 contenidos de la columna «Acción relacionada»;
- celdas combinadas en el nivel de bloque y su referencia desde las acciones;
- anomalías, observaciones y trazabilidad de las decisiones humanas.

La revisión humana de PR-01 a PR-09 quedó resuelta. En particular, PR-08 conserva AP-B09-01 como una sola acción y registra dos grupos de plazo, ubicación y cuanto. El segundo grupo incorpora literalmente «M», «Sector III» y «Reubicar x no. de ambulantes»; el primer grupo se asocia por alineación geométrica documentada.

Cline reportó 13 comprobaciones aprobadas y conteos consistentes. Sin embargo, el JSON mantiene deliberadamente `needs_review: true` y `estado_revision: por_validar`, a la espera de aceptación formal del usuario. La resolución de PR-01 a PR-09 no equivale a validación jurídica ni autoriza por sí misma integrar esta tabla al RAG.

### 7. Ajustes documentales pendientes — J-29 y J-30

- **J-29 — Tabla 09 de Educación, PPCU, páginas 36–37:** diseñar un enriquecimiento semántico separado para los campos `Establecimiento` vacíos. Conservar el dato fuente vacío y, si procede, añadir por separado el tipo inferido, su fundamento y la marca de revisión. No rellenar el texto literal como si apareciera en el PDF.
- **J-30 — Instrumentación de imagen urbana y espacio público, página 113:** conservar literalmente la errata fuente «Baquetas» y proponer, en un campo separado, la normalización «Banquetas». No alterar el texto fuente.
- La errata «Sinaloa s/Nuevo» de la Tabla 08 se conserva literalmente por corresponder al PDF.
- El fragmento de instrumentación de las páginas 111–112 se mantiene asociado al subprograma identificado durante la revisión humana, sin reescribir la fuente.

### 8. Actualización normativa postergada — J-26

La actualización de versiones normativas posteriores a los PDF incorporados al corpus queda postergada por decisión del usuario. No descargar reformas, sustituir PDF, cambiar configuraciones ni regenerar derivados para reflejar versiones posteriores dentro de esta etapa.

### 9. Estado de M1 y puertas de avance

La auditoría y revisión humana descritas representan avances sustanciales de M1, pero **M1 no se declara cerrado**. Permanecen, entre otros, el cotejo pendiente de la matriz de la página 119 del PPCU, los ajustes J-29/J-30 y la aceptación formal del JSON de Acciones Prioritarias. Los elementos parciales del inventario PPCU deben conservar su estado.

M2 no se inicia hasta que M1 tenga un reporte de cierre aceptado o cada bloqueo residual esté expresamente documentado y aceptado. No se regeneran embeddings, no se cargan datos en Aurora y no se modifica el retriever por el solo hecho de completar esta auditoría documental.

### 10. Secuencia acordada para el cierre de Semana 10

Se organiza el cierre en cuatro fases de control:

1. **Control del estado actual:** reconciliar documentos de control, inventariar entregables y hallazgos, y determinar qué actividades de Semana 9 cuentan con evidencia de cierre.
2. **Aceptación de artefactos jurídicos:** formalizar la aceptación de las estructuras revisadas, decidir su tratamiento documental o RAG y conservar las marcas de revisión cuando corresponda.
3. **Cierre técnico:** atender únicamente hallazgos aprobados, resolver la autenticación de API conforme al alcance acordado, ejecutar pruebas locales y E2E autorizadas, documentar arquitectura y preparar demostración.
4. **Entrega y control de versiones:** verificar los diez reportes, consolidar documentación, revisar y publicar cambios aceptados en GitHub y comprobar respaldos antes de apagar DEV.

Esta secuencia no marca como completadas las actividades S10-01 a S10-10. Cada una conserva su estado hasta que exista evidencia verificable. La prueba de reconstrucción y el apagado de DEV requieren autorización expresa. La actualización de documentación tampoco autoriza cambios de código, AWS, IAM, Terraform o datos.

### 11. Control de versiones

La actualización de esta Bitácora se realiza en la rama `mvp-estancia` de GitHub como fuente principal de control. Se conserva el historial previo y se registran los avances sin reemplazar entradas históricas. La copia local deberá alinearse después de revisar sus diferencias; no se presume que el entorno local haya quedado sincronizado automáticamente.
