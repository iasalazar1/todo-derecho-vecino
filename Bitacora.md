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

## Antecedentes locales conservados — bloques íntegros de la copia local
Los bloques siguientes no sustituyen la actualización remota. Se conservan con su texto, fechas y procedencia local; los cortes históricos no se presentan como estados actuales. Los bloques compartidos ya permanecen en la estructura remota.

<!-- Fuente local original: bloque L1062, líneas 1941-1941; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > Registro de correcciones M1 y cierre de J-17 — 26 de noviembre de 2026 -->
### Registro de correcciones M1 y cierre de J-17 — 26 de noviembre de 2026
<!-- Fuente local original: bloque L1063, líneas 1943-1943; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > Registro de correcciones M1 y cierre de J-17 — 26 de noviembre de 2026 -->
**Configuración activa del MVP:**
<!-- Fuente local original: bloque L1064, líneas 1944-1944; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > Registro de correcciones M1 y cierre de J-17 — 26 de noviembre de 2026 -->
- La configuración activa del MVP es `documentos_config_mvp.json`.
<!-- Fuente local original: bloque L1065, líneas 1945-1945; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > Registro de correcciones M1 y cierre de J-17 — 26 de noviembre de 2026 -->
- `documentos_config.json` corresponde a la configuración general del corpus y no debe confundirse con la configuración activa del MVP.
<!-- Fuente local original: bloque L1066, líneas 1947-1947; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > Registro de correcciones M1 y cierre de J-17 — 26 de noviembre de 2026 -->
**URL del PPCU Hipódromo:**
<!-- Fuente local original: bloque L1067, líneas 1948-1948; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > Registro de correcciones M1 y cierre de J-17 — 26 de noviembre de 2026 -->
- La URL del PPCU Hipódromo está actualizada en la configuración general (`documentos_config.json`) y debe estar replicada en la configuración MVP (`documentos_config_mvp.json`).
<!-- Fuente local original: bloque L1068, líneas 1950-1950; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > Registro de correcciones M1 y cierre de J-17 — 26 de noviembre de 2026 -->
**Cultura Cívica:**
<!-- Fuente local original: bloque L1069, líneas 1951-1951; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > Registro de correcciones M1 y cierre de J-17 — 26 de noviembre de 2026 -->
- Versión correcta: 2.9 (`LEY_DE_CULTURA_CIVICA_DE_LA_CIUDAD_DE_MEXICO_2.9_reviewed.txt`).
<!-- Fuente local original: bloque L1070, líneas 1952-1952; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > Registro de correcciones M1 y cierre de J-17 — 26 de noviembre de 2026 -->
- URL: `https://data.consejeria.cdmx.gob.mx//images/leyes/2025/2026/190126/LEY_DE_CULTURA_CIVICA_DE_LA_CIUDAD_DE_MEXICO_2.9.pdf`.
<!-- Fuente local original: bloque L1071, líneas 1954-1954; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > Registro de correcciones M1 y cierre de J-17 — 26 de noviembre de 2026 -->
**Tabla 22 — PPCU Hipódromo:**
<!-- Fuente local original: bloque L1072, líneas 1955-1955; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > Registro de correcciones M1 y cierre de J-17 — 26 de noviembre de 2026 -->
- 78 actividades distintas.
<!-- Fuente local original: bloque L1073, líneas 1956-1956; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > Registro de correcciones M1 y cierre de J-17 — 26 de noviembre de 2026 -->
- 7 zonificaciones: H, HC, HO, HM, HCS, E y EA.
<!-- Fuente local original: bloque L1074, líneas 1957-1957; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > Registro de correcciones M1 y cierre de J-17 — 26 de noviembre de 2026 -->
- 546 celdas (136 `permitido`, 13 `permitido (*)`, 2 `permitido (**)`, 1 `por validar`, 394 `prohibido`).
<!-- Fuente local original: bloque L1075, líneas 1958-1958; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > Registro de correcciones M1 y cierre de J-17 — 26 de noviembre de 2026 -->
- La cifra 51/357 corresponde a una carga anterior de Aurora y ya no representa el artefacto vigente.
<!-- Fuente local original: bloque L1076, líneas 1960-1960; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > Registro de correcciones M1 y cierre de J-17 — 26 de noviembre de 2026 -->
**J-17 — Sincronización de Aurora:**
<!-- Fuente local original: bloque L1078, líneas 1962-1962; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > Registro de correcciones M1 y cierre de J-17 — 26 de noviembre de 2026 -->
- La actualización de datos de Aurora está autorizada, pero debe limitarse a la Tabla 22 del PPCU Hipódromo.
<!-- Fuente local original: bloque L1079, líneas 1963-1963; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > Registro de correcciones M1 y cierre de J-17 — 26 de noviembre de 2026 -->
- Antes de la carga, se validó el JSON estructurado: 78 actividades, 7 zonificaciones, 546 celdas, estados literales conservados (`permitido`, `permitido (*)`, `permitido (**)`, `por validar`, `prohibido`), sin duplicados de actividad-zonificación, `needs_review` conservado conforme al artefacto fuente.
<!-- Fuente local original: bloque L1081, líneas 1966-1966; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > Registro de correcciones M1 y cierre de J-17 — 26 de noviembre de 2026 -->
**Estado de 51/357:**
<!-- Fuente local original: bloque L1082, líneas 1967-1967; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > Registro de correcciones M1 y cierre de J-17 — 26 de noviembre de 2026 -->
- Conservada únicamente como antecedente de la carga histórica, no como estado vigente.
<!-- Fuente local original: bloque L1083, líneas 1969-1969; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > Recuperación de cuadros del PDDU Cuauhtémoc (J-19) — 26 de noviembre de 2026 -->
### Recuperación de cuadros del PDDU Cuauhtémoc (J-19) — 26 de noviembre de 2026
<!-- Fuente local original: bloque L1084, líneas 1971-1971; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > Recuperación de cuadros del PDDU Cuauhtémoc (J-19) — 26 de noviembre de 2026 -->
**Alcance ejecutado (con las restricciones vigentes: sin tocar AWS, Aurora, embeddings, chunks, `extracted.txt` ni `reviewed.txt`; sin commits):**
<!-- Fuente local original: bloque L1085, líneas 1973-1973; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > Recuperación de cuadros del PDDU Cuauhtémoc (J-19) — 26 de noviembre de 2026 -->
- Fuente definitiva: `leyes_cdmx/PDDU-CUAUHTÉMOC.pdf` (SHA256 `ab2966c6bdab395075a77601d1a81034ecbcd53afe22c1fcc32978af6f03cc66`, 316 páginas). No se corrigió ni reconstruyó `extracted.txt` por decisión de alcance; un contenido ausente del extracted no se declara ajeno al documento por ese hecho.
<!-- Fuente local original: bloque L1086, líneas 1974-1974; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > Recuperación de cuadros del PDDU Cuauhtémoc (J-19) — 26 de noviembre de 2026 -->
- **Cuadro 15** (Tabla de Usos del Suelo en Suelo Urbano, pp. 64–74): 118 filas, 826 celdas (543 `prohibido`, 283 `permitido`, 0 `por validar`), 7 zonificaciones (H, HO, HC, HM, CB, E, EA), notas 1 y 2 conservadas, `needs_review: true`. Validación visual celda por celda en las 11 páginas: todas coinciden.
<!-- Fuente local original: bloque L1087, líneas 1975-1975; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > Recuperación de cuadros del PDDU Cuauhtémoc (J-19) — 26 de noviembre de 2026 -->
- **Inmuebles con uso autorizado** (pp. 89–93): 63 filas, numeración 1..63 completa → `PDDU-CUAUHTÉMOC_inmuebles_uso_autorizado.json`.
<!-- Fuente local original: bloque L1088, líneas 1976-1976; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > Recuperación de cuadros del PDDU Cuauhtémoc (J-19) — 26 de noviembre de 2026 -->
- **Cuadro 16** (Normas de Ordenación sobre Vialidad, pp. 93–94): 5 filas; encabezado literal "Usos Permitido" conservado (sic) → `PDDU-CUAUHTÉMOC_cuadro_16.json`.
<!-- Fuente local original: bloque L1089, líneas 1977-1977; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > Recuperación de cuadros del PDDU Cuauhtémoc (J-19) — 26 de noviembre de 2026 -->
- **Cuadro 17** (Plazos de ejecución de acciones, pp. 97–107): parte A (3 filas), parte B (64 bandas de fila en 9 páginas, con filas de continuación por celdas fusionadas marcadas con nota), narrativas por página y lista de p. 105 (35 acciones) documentadas por separado → `PDDU-CUAUHTÉMOC_cuadro_17.json`.
<!-- Fuente local original: bloque L1090, líneas 1978-1978; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > Recuperación de cuadros del PDDU Cuauhtémoc (J-19) — 26 de noviembre de 2026 -->
- **Inventario completo** de cuadros, gráficos, mapas y anexo → `inventario_cuadros_PDDU.md` (Cuadros 1–14 estadísticos pp. 18–43; Gráficos 1–6; sección VIII mapas pp. 112–123 sin texto extraíble; Anexo Patrimonio Cultural pp. 124–315, ≈9,000 registros).
<!-- Fuente local original: bloque L1091, líneas 1979-1979; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > Recuperación de cuadros del PDDU Cuauhtémoc (J-19) — 26 de noviembre de 2026 -->
- **Informe de validación** → `auditoria_PDDU_cuadros.md`.
<!-- Fuente local original: bloque L1092, líneas 1981-1981; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > Recuperación de cuadros del PDDU Cuauhtémoc (J-19) — 26 de noviembre de 2026 -->
**Método:** `tests/pddu_cuadros_texto_parser.py` (PyMuPDF), adaptando el procedimiento de la Tabla 22 del PPCU. Hallazgo técnico clave: con umbrales finos (`vrules(min_height=8)`, `hrules(min_width=100)`) la parte B del Cuadro 17 sí trae rejilla completa en el PDF (contrario al supuesto previo de tablas sin reglas); filas = bandas entre reglas horizontales, columnas por reglas verticales reales por página, encabezados descartados y bandas narrativas separadas.
<!-- Fuente local original: bloque L1093, líneas 1983-1983; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > Recuperación de cuadros del PDDU Cuauhtémoc (J-19) — 26 de noviembre de 2026 -->
**Validación:** `tests/validacion_cuadros_texto.py` — 6,213 tokens verificados contra sus páginas de fuente, sin discrepancias; numeración completa en inmuebles y Cuadro 16; overlays de verificación visual de pp. 98 y 104 en `tests/evidencia_pddu/`.
<!-- Fuente local original: bloque L1094, líneas 1985-1985; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > Recuperación de cuadros del PDDU Cuauhtémoc (J-19) — 26 de noviembre de 2026 -->
**Pendiente de revisión humana:** filas de continuación del Cuadro 17-B (celdas fusionadas divididas por bandas); fila 3 del Cuadro 16 (tramo que traspasa columnas en el original); duplicación parcial p. 105/p. 106; formato de las filas 1–9 de inmuebles (p. 89). Cuadros 1–14 y Anexo quedan sin recuperar (ver inventario).
<!-- Fuente local original: bloque L1095, líneas 1987-1987; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > Recuperación de cuadros del PDDU Cuauhtémoc (J-19) — 26 de noviembre de 2026 -->
**Integración al recuperador:** recomendación registrada en `auditoria_PDDU_cuadros.md` — no integrar aún; tarea J-22; una colección por función jurídica; cada fila como chunk con `cita_legal`; propagar `needs_review`/`nota`; solo el Cuadro 15 está listo para consulta de compatibilidad sin pasos adicionales.
<!-- Fuente local original: bloque L1096, líneas 1989-1989; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > J-19 — Recuperación tabular del PDDU-Cuauhtémoc — 26 de noviembre de 2026 -->
### J-19 — Recuperación tabular del PDDU-Cuauhtémoc — 26 de noviembre de 2026
<!-- Fuente local original: bloque L1097, líneas 1991-1991; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > J-19 — Recuperación tabular del PDDU-Cuauhtémoc — 26 de noviembre de 2026 > Resultado -->
#### Resultado
<!-- Fuente local original: bloque L1098, líneas 1993-1993; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > J-19 — Recuperación tabular del PDDU-Cuauhtémoc — 26 de noviembre de 2026 > Resultado -->
Se recuperaron y validaron contra el PDF fuente los siguientes cuadros y tablas, sin modificar `PDDU-CUAUHTÉMOC_extracted.txt` ni `PDDU-CUAUHTÉMOC_reviewed.txt`:
<!-- Fuente local original: bloque L1099, líneas 1995-1995; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > J-19 — Recuperación tabular del PDDU-Cuauhtémoc — 26 de noviembre de 2026 > Resultado -->
| Tabla o cuadro | Resultado |
<!-- Fuente local original: bloque L1101, líneas 1997-1997; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > J-19 — Recuperación tabular del PDDU-Cuauhtémoc — 26 de noviembre de 2026 > Resultado -->
| Cuadro 15, pp. 64–74 | 118 filas, 826 celdas; validación visual celda por celda completa |
<!-- Fuente local original: bloque L1102, líneas 1998-1998; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > J-19 — Recuperación tabular del PDDU-Cuauhtémoc — 26 de noviembre de 2026 > Resultado -->
| Inmuebles con uso autorizado, pp. 89–93 | 63 filas; numeración completa 1–63 |
<!-- Fuente local original: bloque L1103, líneas 1999-1999; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > J-19 — Recuperación tabular del PDDU-Cuauhtémoc — 26 de noviembre de 2026 > Resultado -->
| Cuadro 16, pp. 93–94 | 5 filas; se conservó literalmente el encabezado "Usos Permitido" (sic) |
<!-- Fuente local original: bloque L1104, líneas 2000-2000; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > J-19 — Recuperación tabular del PDDU-Cuauhtémoc — 26 de noviembre de 2026 > Resultado -->
| Cuadro 17-A, pp. 97–107 | 3 filas |
<!-- Fuente local original: bloque L1105, líneas 2001-2001; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > J-19 — Recuperación tabular del PDDU-Cuauhtémoc — 26 de noviembre de 2026 > Resultado -->
| Cuadro 17-B, pp. 97–107 | 64 bandas |
<!-- Fuente local original: bloque L1106, líneas 2002-2002; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > J-19 — Recuperación tabular del PDDU-Cuauhtémoc — 26 de noviembre de 2026 > Resultado -->
| Lista de acciones de la página 105 | 35 acciones |
<!-- Fuente local original: bloque L1107, líneas 2004-2004; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > J-19 — Recuperación tabular del PDDU-Cuauhtémoc — 26 de noviembre de 2026 > Hallazgo técnico: recuperación mediante geometría real de la tabla -->
#### Hallazgo técnico: recuperación mediante geometría real de la tabla
<!-- Fuente local original: bloque L1108, líneas 2006-2006; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > J-19 — Recuperación tabular del PDDU-Cuauhtémoc — 26 de noviembre de 2026 > Hallazgo técnico: recuperación mediante geometría real de la tabla -->
Durante la recuperación del Cuadro 17-B se identificó que el PDF fuente sí contiene una rejilla completa. El parser anterior descartaba esa geometría porque utilizaba umbrales demasiado altos (`min_height=50`, `min_width=200`).
<!-- Fuente local original: bloque L1109, líneas 2008-2008; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > J-19 — Recuperación tabular del PDDU-Cuauhtémoc — 26 de noviembre de 2026 > Hallazgo técnico: recuperación mediante geometría real de la tabla -->
Se corrigió `parse_cuadro17_programas` para trabajar con umbrales finos y recuperar la estructura mediante:
<!-- Fuente local original: bloque L1110, líneas 2010-2010; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > J-19 — Recuperación tabular del PDDU-Cuauhtémoc — 26 de noviembre de 2026 > Hallazgo técnico: recuperación mediante geometría real de la tabla -->
- bandas delimitadas por reglas horizontales;
<!-- Fuente local original: bloque L1111, líneas 2011-2011; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > J-19 — Recuperación tabular del PDDU-Cuauhtémoc — 26 de noviembre de 2026 > Hallazgo técnico: recuperación mediante geometría real de la tabla -->
- las cinco reglas verticales reales identificadas por página;
<!-- Fuente local original: bloque L1112, líneas 2012-2012; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > J-19 — Recuperación tabular del PDDU-Cuauhtémoc — 26 de noviembre de 2026 > Hallazgo técnico: recuperación mediante geometría real de la tabla -->
- límites de celdas basados en la geometría dibujada en el PDF.
<!-- Fuente local original: bloque L1113, líneas 2014-2014; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > J-19 — Recuperación tabular del PDDU-Cuauhtémoc — 26 de noviembre de 2026 > Hallazgo técnico: recuperación mediante geometría real de la tabla -->
Este procedimiento sustituyó la segmentación heurística anterior. Los overlays de las páginas 98 y 104 confirmaron que las bandas y columnas recuperadas coinciden con los bordes reales de la tabla.
<!-- Fuente local original: bloque L1114, líneas 2016-2016; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > J-19 — Recuperación tabular del PDDU-Cuauhtémoc — 26 de noviembre de 2026 > Hallazgo técnico: recuperación mediante geometría real de la tabla -->
**Conclusión técnica:** cuando un cuadro del PDF contiene una rejilla geométrica, se debe inspeccionar y utilizar primero esa geometría real —reglas horizontales y verticales— antes de recurrir a segmentación heurística por texto o tamaño de bloques. El método queda registrado como procedimiento exitoso y reutilizable para la recuperación de tablas y cuadros del corpus.
<!-- Fuente local original: bloque L1115, líneas 2018-2018; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > J-19 — Recuperación tabular del PDDU-Cuauhtémoc — 26 de noviembre de 2026 > Validación y pendientes -->
#### Validación y pendientes
<!-- Fuente local original: bloque L1116, líneas 2020-2020; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > J-19 — Recuperación tabular del PDDU-Cuauhtémoc — 26 de noviembre de 2026 > Validación y pendientes -->
La prueba `tests/validacion_cuadros_texto.py` verificó 6,213 tokens contra sus páginas fuente sin discrepancias, además de numeración y rangos de página.
<!-- Fuente local original: bloque L1117, líneas 2022-2022; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > J-19 — Recuperación tabular del PDDU-Cuauhtémoc — 26 de noviembre de 2026 > Validación y pendientes -->
Se generaron los informes:
<!-- Fuente local original: bloque L1118, líneas 2023-2023; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > J-19 — Recuperación tabular del PDDU-Cuauhtémoc — 26 de noviembre de 2026 > Validación y pendientes -->
- `auditoria_PDDU_cuadros.md`
<!-- Fuente local original: bloque L1119, líneas 2024-2024; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > J-19 — Recuperación tabular del PDDU-Cuauhtémoc — 26 de noviembre de 2026 > Validación y pendientes -->
- `inventario_cuadros_PDDU.md`
<!-- Fuente local original: bloque L1120, líneas 2026-2026; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > J-19 — Recuperación tabular del PDDU-Cuauhtémoc — 26 de noviembre de 2026 > Validación y pendientes -->
Se conservaron las evidencias visuales citadas en `tests/evidencia_pddu/`.
<!-- Fuente local original: bloque L1121, líneas 2028-2028; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > J-19 — Recuperación tabular del PDDU-Cuauhtémoc — 26 de noviembre de 2026 > Validación y pendientes -->
J-19 permanece en estado **🟡 Parcial**, porque requieren revisión humana:
<!-- Fuente local original: bloque L1122, líneas 2029-2029; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > J-19 — Recuperación tabular del PDDU-Cuauhtémoc — 26 de noviembre de 2026 > Validación y pendientes -->
- filas de continuación del Cuadro 17-B por celdas fusionadas (12 marcadas con `nota`);
<!-- Fuente local original: bloque L1123, líneas 2030-2030; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > J-19 — Recuperación tabular del PDDU-Cuauhtémoc — 26 de noviembre de 2026 > Validación y pendientes -->
- fila 3 del Cuadro 16, cuyo contenido atraviesa columnas en el original;
<!-- Fuente local original: bloque L1124, líneas 2031-2031; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > J-19 — Recuperación tabular del PDDU-Cuauhtémoc — 26 de noviembre de 2026 > Validación y pendientes -->
- duplicación parcial entre las páginas 105 y 106;
<!-- Fuente local original: bloque L1125, líneas 2032-2032; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > J-19 — Recuperación tabular del PDDU-Cuauhtémoc — 26 de noviembre de 2026 > Validación y pendientes -->
- formato de las filas 1–9 de inmuebles con uso autorizado.
<!-- Fuente local original: bloque L1126, líneas 2034-2034; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > J-19 — Recuperación tabular del PDDU-Cuauhtémoc — 26 de noviembre de 2026 > Validación y pendientes -->
El Cuadro 15 es el único conjunto del PDDU identificado como candidato inmediato a consulta estructurada de compatibilidad de uso de suelo. Esto no equivale a validación jurídica definitiva ni a confirmación de vigencia normativa.
<!-- Fuente local original: bloque L1128, líneas 2038-2038; sección: 12. Estado de cierre de esta segunda parte > J-22 — Integración de recuperación estructurada — 27 de noviembre de 2026 -->
## J-22 — Integración de recuperación estructurada — 27 de noviembre de 2026
<!-- Fuente local original: bloque L1130, líneas 2042-2042; sección: 12. Estado de cierre de esta segunda parte > J-22 — Integración de recuperación estructurada — 27 de noviembre de 2026 > Resultado -->
Se integró la recuperación estructurada de tablas al flujo de consulta de forma local, sin tocar Aurora, Terraform, Lambda desplegada ni frontend, y sin ejecutar cargas de datos ni commits.
<!-- Fuente local original: bloque L1131, líneas 2044-2044; sección: 12. Estado de cierre de esta segunda parte > J-22 — Integración de recuperación estructurada — 27 de noviembre de 2026 > Resultado -->
Cambios principales:
<!-- Fuente local original: bloque L1132, líneas 2046-2046; sección: 12. Estado de cierre de esta segunda parte > J-22 — Integración de recuperación estructurada — 27 de noviembre de 2026 > Resultado -->
- `retriever.py`: registro `INSTRUMENTOS_ESTRUCTURADOS` con PPCU Hipódromo (Tabla 22, zonas H/HCS) y PDDU Cuauhtémoc (Cuadro 15, zonas con CB en lugar de HCS); `resolve_instrumento()` resuelve el instrumento por zona exclusiva (CB→PDDU, HCS→PPCU) o por instrumento explícito, con PPCU como defecto para preservar el comportamiento previo; el SQL de `land_use_compatibility` quedó parametrizado por `documento_id`/`tabla_id`, de modo que una consulta nunca mezcla registros de instrumentos distintos; `retrieve_hybrid()` acepta `instrumento` y etiqueta cada fila estructurada con su documento, tabla, cita e instrumento.
<!-- Fuente local original: bloque L1133, líneas 2047-2047; sección: 12. Estado de cierre de esta segunda parte > J-22 — Integración de recuperación estructurada — 27 de noviembre de 2026 > Resultado -->
- `generar_respuesta.py`: la cita y el nombre de tabla de la evidencia estructurada se derivan del instrumento etiquetado en la fila (p. ej. "PDDU Cuauhtémoc, Cuadro 15"); las filas sin etiqueta previa conservan la cita "PPCU Hipódromo, Tabla 22" (regresión cubierta).
<!-- Fuente local original: bloque L1134, líneas 2048-2048; sección: 12. Estado de cierre de esta segunda parte > J-22 — Integración de recuperación estructurada — 27 de noviembre de 2026 > Resultado -->
- `lambda_function.py`: el cuerpo de la petición acepta el campo opcional `instrumento`; los parámetros estructurados siguen sin inferirse del texto.
<!-- Fuente local original: bloque L1135, líneas 2049-2049; sección: 12. Estado de cierre de esta segunda parte > J-22 — Integración de recuperación estructurada — 27 de noviembre de 2026 > Resultado -->
- `scripts/load_land_use_compatibility.py`: nueva validación local del Cuadro 15 (`--cuadro-15`), que verifica 118 filas, 826 celdas (283 permitido, 543 prohibido), las 7 zonificaciones del Cuadro 15 y las 10 notas de celda. La carga en Aurora está rechazada por diseño en este modo: la tabla actual no admite la zona CB ni conserva `notas_celda`, y el Cuadro 15 requiere su propia estrategia de `alias_busqueda`.
<!-- Fuente local original: bloque L1137, líneas 2053-2053; sección: 12. Estado de cierre de esta segunda parte > J-22 — Integración de recuperación estructurada — 27 de noviembre de 2026 > Pruebas -->
- `tests/test_retriever_multi_instrumento.py` (20 pruebas): enrutamiento CB/HCS, instrumento explícito, zonas no válidas por instrumento, conservación de estado literal y notas, etiquetado de procedencia, ausencia de coincidencias (`Table22NoRecords`), no mezcla de instrumentos, citas por instrumento y regresión del fallback.
<!-- Fuente local original: bloque L1138, líneas 2054-2054; sección: 12. Estado de cierre de esta segunda parte > J-22 — Integración de recuperación estructurada — 27 de noviembre de 2026 > Pruebas -->
- `tests/test_load_land_use_compatibility_cuadro15.py` (4 pruebas): validación del Cuadro 15 y rechazo de carga sin autorización.
<!-- Fuente local original: bloque L1139, líneas 2055-2055; sección: 12. Estado de cierre de esta segunda parte > J-22 — Integración de recuperación estructurada — 27 de noviembre de 2026 > Pruebas -->
- Regresión completa en verde: 136 pruebas unittest + 8 pytest del cargador + las pruebas pesadas de parser (265 s, lentitud preexistente del reprocesado del corpus).
<!-- Fuente local original: bloque L1140, líneas 2057-2057; sección: 12. Estado de cierre de esta segunda parte > J-22 — Integración de recuperación estructurada — 27 de noviembre de 2026 > Estado y pendientes -->
### Estado y pendientes
<!-- Fuente local original: bloque L1143, líneas 2063-2063; sección: 12. Estado de cierre de esta segunda parte > Continuación J-22 + Validación integral de las tres leyes — 27 de noviembre de 2026 -->
## Continuación J-22 + Validación integral de las tres leyes — 27 de noviembre de 2026
<!-- Fuente local original: bloque L1144, líneas 2065-2065; sección: 12. Estado de cierre de esta segunda parte > Continuación J-22 + Validación integral de las tres leyes — 27 de noviembre de 2026 > Frente A — Lógica de recuperación del Cuadro 15 (continuación J-22) -->
### Frente A — Lógica de recuperación del Cuadro 15 (continuación J-22)
<!-- Fuente local original: bloque L1145, líneas 2067-2069; sección: 12. Estado de cierre de esta segunda parte > Continuación J-22 + Validación integral de las tres leyes — 27 de noviembre de 2026 > Frente A — Lógica de recuperación del Cuadro 15 (continuación J-22) -->
Estado real de J-22 verificado: el enrutamiento por instrumento, el SQL
parametrizado, el etiquetado de procedencia y las citas por instrumento ya
estaban implementados y probados. Se completaron dos carencias reales:
<!-- Fuente local original: bloque L1146, líneas 2071-2074; sección: 12. Estado de cierre de esta segunda parte > Continuación J-22 + Validación integral de las tres leyes — 27 de noviembre de 2026 > Frente A — Lógica de recuperación del Cuadro 15 (continuación J-22) -->
- `generar_respuesta.py`: `_get_nota()` ahora acepta el formato del Cuadro 15
  (`notas_celda` dict por zonificación, p. ej. `{"H": [1]}`) además del formato
  plano de la Tabla 22; el fragmento y la cita transmiten la nota de la celda
  consultada sin reinterpretarla.
<!-- Fuente local original: bloque L1147, líneas 2075-2077; sección: 12. Estado de cierre de esta segunda parte > Continuación J-22 + Validación integral de las tres leyes — 27 de noviembre de 2026 > Frente A — Lógica de recuperación del Cuadro 15 (continuación J-22) -->
- `retriever.py`: `retrieve_hybrid()` rechaza de forma controlada (antes de
  consultar la base) las combinaciones instrumento/zonificación incompatibles
  (p. ej. HCS con el Cuadro 15), con mensaje que no infiere estados.
<!-- Fuente local original: bloque L1148, líneas 2079-2081; sección: 12. Estado de cierre de esta segunda parte > Continuación J-22 + Validación integral de las tres leyes — 27 de noviembre de 2026 > Frente A — Lógica de recuperación del Cuadro 15 (continuación J-22) -->
Pruebas: `tests/test_retriever_multi_instrumento.py` ampliado a 25 pruebas
(notas por celda, fragmento, rechazo controlado sin consultar la base);
regresión completa en verde (136 unittest + 8 pytest).
<!-- Fuente local original: bloque L1149, líneas 2083-2086; sección: 12. Estado de cierre de esta segunda parte > Continuación J-22 + Validación integral de las tres leyes — 27 de noviembre de 2026 > Frente A — Lógica de recuperación del Cuadro 15 (continuación J-22) -->
Propuesta técnica documentada en `propuesta_carga_cuadro15.md`: DDL
propuesto (CHECK de zonificación con CB, columna `nota_celda JSONB`, índice
por instrumento), estrategia de `alias_busqueda` y plan de carga con
rollback. NO se ejecutó ningún DDL ni carga; requiere autorización.
<!-- Fuente local original: bloque L1150, líneas 2088-2088; sección: 12. Estado de cierre de esta segunda parte > Continuación J-22 + Validación integral de las tres leyes — 27 de noviembre de 2026 > Frente B — Validación integral de las tres leyes -->
### Frente B — Validación integral de las tres leyes
<!-- Fuente local original: bloque L1151, líneas 2090-2092; sección: 12. Estado de cierre de esta segunda parte > Continuación J-22 + Validación integral de las tres leyes — 27 de noviembre de 2026 > Frente B — Validación integral de las tres leyes -->
Comprobaciones automáticas (scripts en scratchpad de sesión, PDF vía
pymupdf vs extracted/reviewed/chunks): páginas, encabezados de artículos,
secuencia y duplicados, cobertura de chunks, citas y marcas de revisión.
<!-- Fuente local original: bloque L1152, líneas 2094-2094; sección: 12. Estado de cierre de esta segunda parte > Continuación J-22 + Validación integral de las tres leyes — 27 de noviembre de 2026 > Frente B — Validación integral de las tres leyes -->
**Ley de Establecimientos Mercantiles (5.4)**
<!-- Fuente local original: bloque L1153, líneas 2095-2096; sección: 12. Estado de cierre de esta segunda parte > Continuación J-22 + Validación integral de las tres leyes — 27 de noviembre de 2026 > Frente B — Validación integral de las tres leyes -->
- Fuentes completas: PDF (62 pp., SHA-256 93b451f31ba0bfba…), extracted,
  reviewed, 321 chunks. Páginas 62/62/62 sin páginas vacías.
<!-- Fuente local original: bloque L1154, líneas 2097-2098; sección: 12. Estado de cierre de esta segunda parte > Continuación J-22 + Validación integral de las tres leyes — 27 de noviembre de 2026 > Frente B — Validación integral de las tres leyes -->
- Artículos 1–81 completos en PDF, reviewed y chunks (81/81); 321/321 chunks
  con cita_legal; needs_review=true en 321/321.
<!-- Fuente local original: bloque L1155, líneas 2099-2100; sección: 12. Estado de cierre de esta segunda parte > Continuación J-22 + Validación integral de las tres leyes — 27 de noviembre de 2026 > Frente B — Validación integral de las tres leyes -->
- Hallazgo menor: extracted trae "Artícu lo 55" partido; el contenido está
  completo y el reviewed lo corrige. No bloquea.
<!-- Fuente local original: bloque L1156, líneas 2101-2104; sección: 12. Estado de cierre de esta segunda parte > Continuación J-22 + Validación integral de las tres leyes — 27 de noviembre de 2026 > Frente B — Validación integral de las tres leyes -->
- Vigencia: publicada 20-ene-2011; última reforma 24-dic-2025 corroborada con
  la Gaceta Oficial del 24-dic-2025 (PDF espejo PAOT:
  https://paot.org.mx/centro/leyes/df/pdf/2025/GOCDMX%2024122025%20ESTABLE%20MERCA.pdf,
  consultado 27-nov-2026).
<!-- Fuente local original: bloque L1157, líneas 2105-2106; sección: 12. Estado de cierre de esta segunda parte > Continuación J-22 + Validación integral de las tres leyes — 27 de noviembre de 2026 > Frente B — Validación integral de las tres leyes -->
- Pendiente: el corpus no registra la invalidez del art. 4, fracción XIII bis
  (Controversias Constitucionales 252–256/2023, G.O. CDMX 19-ene-2023).
<!-- Fuente local original: bloque L1158, líneas 2107-2108; sección: 12. Estado de cierre de esta segunda parte > Continuación J-22 + Validación integral de las tres leyes — 27 de noviembre de 2026 > Frente B — Validación integral de las tres leyes -->
- Existencia de compilaciones oficiales posteriores (jul-2026) sugiere
  confirmar que no haya reformas de 2026 aún no incorporadas.
<!-- Fuente local original: bloque L1159, líneas 2110-2110; sección: 12. Estado de cierre de esta segunda parte > Continuación J-22 + Validación integral de las tres leyes — 27 de noviembre de 2026 > Frente B — Validación integral de las tres leyes -->
**Ley de Desarrollo Urbano del DF (5.1)**
<!-- Fuente local original: bloque L1160, líneas 2111-2112; sección: 12. Estado de cierre de esta segunda parte > Continuación J-22 + Validación integral de las tres leyes — 27 de noviembre de 2026 > Frente B — Validación integral de las tres leyes -->
- Fuentes completas: PDF (69 pp., SHA-256 6309bb77b873f350…), extracted (69),
  reviewed (60), 397 chunks.
<!-- Fuente local original: bloque L1161, líneas 2113-2115; sección: 12. Estado de cierre de esta segunda parte > Continuación J-22 + Validación integral de las tres leyes — 27 de noviembre de 2026 > Frente B — Validación integral de las tres leyes -->
- Hallazgo 1: el reviewed omite las pp. 61–69 del PDF (transitorios y firmas
  de los decretos de reforma; contenido normativo de transición, no artículos
  de la ley).
<!-- Fuente local original: bloque L1162, líneas 2116-2120; sección: 12. Estado de cierre de esta segunda parte > Continuación J-22 + Validación integral de las tres leyes — 27 de noviembre de 2026 > Frente B — Validación integral de las tres leyes -->
- Hallazgo 2 (corregible): los encabezados de los artículos 18, 60 y 90 traen
  los dígitos partidos por OCR en reviewed/extracted ("1 8", "6 0", "9 0");
  el contenido de esos artículos SÍ está en los chunks, pero dentro del chunk
  del artículo previo y con el metadato `articulo` del anterior, por lo que
  una cita "Artículo 18/60/90" no puede generarse desde el esquema actual.
<!-- Fuente local original: bloque L1163, líneas 2121-2124; sección: 12. Estado de cierre de esta segunda parte > Continuación J-22 + Validación integral de las tres leyes — 27 de noviembre de 2026 > Frente B — Validación integral de las tres leyes -->
- Vigencia: publicada 15-jul-2010; última reforma 24-oct-2025 corroborada con
  la Gaceta Oficial del 24-oct-2025 (PDF espejo PAOT:
  https://paot.org.mx/centro/leyes/df/pdf/2025/GOCDMX%2024102025%20LDU.pdf y
  síntesis SCJN, consultados 27-nov-2026).
<!-- Fuente local original: bloque L1164, líneas 2126-2126; sección: 12. Estado de cierre de esta segunda parte > Continuación J-22 + Validación integral de las tres leyes — 27 de noviembre de 2026 > Frente B — Validación integral de las tres leyes -->
**Ley de Cultura Cívica (2.9)**
<!-- Fuente local original: bloque L1165, líneas 2127-2128; sección: 12. Estado de cierre de esta segunda parte > Continuación J-22 + Validación integral de las tres leyes — 27 de noviembre de 2026 > Frente B — Validación integral de las tres leyes -->
- Fuentes completas: PDF (59 pp., SHA-256 f67b7b592b53eacf…), extracted,
  reviewed, 452 chunks. Páginas 59/59/59.
<!-- Fuente local original: bloque L1166, líneas 2129-2131; sección: 12. Estado de cierre de esta segunda parte > Continuación J-22 + Validación integral de las tres leyes — 27 de noviembre de 2026 > Frente B — Validación integral de las tres leyes -->
- Artículos: 137 encabezados numéricos (1–142) más "28 BIS". Los huecos
  29, 30, 34, 47 y 73 existen en el propio texto publicado (TEXTO VIGENTE);
  no son omisiones de extracción. Chunks cubren 137/137.
<!-- Fuente local original: bloque L1167, líneas 2132-2138; sección: 12. Estado de cierre de esta segunda parte > Continuación J-22 + Validación integral de las tres leyes — 27 de noviembre de 2026 > Frente B — Validación integral de las tres leyes -->
- Vigencia: publicada 07-jun-2019 (verificada). El corpus declara última
  reforma 10-abr-2026, pero existe al menos un decreto posterior publicado en
  la G.O. CDMX el 21-ago-2026 que reforma el art. 31, el cuadro del art. 32 y
  disposiciones relativas al art. 29, fracc. III y IV
  (http://centro.paot.org.mx/centro/leyes/df/pdf/2026/GOCDMX_210826_CIVICA.pdf,
  consultado 27-nov-2026). La versión del corpus quedó atrás de esa reforma:
  vigencia PENDIENTE de actualización.
<!-- Fuente local original: bloque L1168, líneas 2140-2140; sección: 12. Estado de cierre de esta segunda parte > Continuación J-22 + Validación integral de las tres leyes — 27 de noviembre de 2026 > Distinción registrada -->
### Distinción registrada
<!-- Fuente local original: bloque L1169, líneas 2142-2142; sección: 12. Estado de cierre de esta segunda parte > Continuación J-22 + Validación integral de las tres leyes — 27 de noviembre de 2026 > Distinción registrada -->
- Integridad técnica (archivo = fuente): validada para las tres leyes.
<!-- Fuente local original: bloque L1170, líneas 2143-2144; sección: 12. Estado de cierre de esta segunda parte > Continuación J-22 + Validación integral de las tres leyes — 27 de noviembre de 2026 > Distinción registrada -->
- Integridad de extracción: validada LEM y LCC; PARCIAL para LDU (páginas de
  transitorios omitidas y metadato de artículo incorrecto en 18/60/90).
<!-- Fuente local original: bloque L1171, líneas 2145-2147; sección: 12. Estado de cierre de esta segunda parte > Continuación J-22 + Validación integral de las tres leyes — 27 de noviembre de 2026 > Distinción registrada -->
- Vigencia normativa: LEM verificada al corte 24-dic-2025 (pendiente
  confirmar reformas 2026); LDU verificada al corte 24-oct-2025; LCC
  PENDIENTE (reforma 21-ago-2026 no incorporada).
<!-- Fuente local original: bloque L1172, líneas 2148-2149; sección: 12. Estado de cierre de esta segunda parte > Continuación J-22 + Validación integral de las tres leyes — 27 de noviembre de 2026 > Distinción registrada -->
- Revisión jurídica humana: PENDIENTE en las tres (todos los chunks traen
  needs_review=true; ninguna validación técnica la sustituye).
<!-- Fuente local original: bloque L1176, líneas 2162-2162; sección: 12. Estado de cierre de esta segunda parte > Revisión integral M1 de los cinco instrumentos del corpus — 1 de diciembre de 2026 -->
## Revisión integral M1 de los cinco instrumentos del corpus — 1 de diciembre de 2026
<!-- Fuente local original: bloque L1177, líneas 2164-2168; sección: 12. Estado de cierre de esta segunda parte > Revisión integral M1 de los cinco instrumentos del corpus — 1 de diciembre de 2026 -->
**Alcance:** verificación final de M1 contra las fuentes primarias (PDF con pymupdf), en modo
solo lectura: sin comandos git, sin Aurora, sin embeddings, sin retriever/Lambda/frontend.
Tres auditorías paralelas (PPCU, PDDU, tres leyes) ejecutadas por agentes de solo lectura;
los informes completos se conservan en los scratchpad de sesión y sus hallazgos quedan
registrados en `ajustes_pendientes.md` (J-26 actualizado, J-27 y J-28 nuevos).
<!-- Fuente local original: bloque L1178, líneas 2170-2170; sección: 12. Estado de cierre de esta segunda parte > Revisión integral M1 de los cinco instrumentos del corpus — 1 de diciembre de 2026 > PPCU Hipódromo -->
### PPCU Hipódromo
<!-- Fuente local original: bloque L1179, líneas 2172-2177; sección: 12. Estado de cierre de esta segunda parte > Revisión integral M1 de los cinco instrumentos del corpus — 1 de diciembre de 2026 > PPCU Hipódromo -->
- PDF sin cambios (SHA `aec2baafa3dcd3fcdcccccf60ea78128c3621c39554bc9e048ce3e47a86309d5`, 122 pp);
  `extracted.txt` sin cambios. `reviewed.txt` y `reviewed_chunks.json` actuales difieren de los SHAs
  registrados en `auditoria_PPCU_indice.md` (12-nov-2026): corresponden a una regeneración local
  posterior (76 chunks vs 52) que CORRIGIÓ las 9 omisiones (1.8, 1.14, 3.4.1, 3.6, 3.10, 4.2, 4.4,
  V, VI) y las fusiones (II/III/IV, 1.24.4, 3.14, 4.4). Los SHAs del informe del índice quedaron
  desactualizados (hallazgo de registro, no de contenido).
<!-- Fuente local original: bloque L1180, líneas 2178-2180; sección: 12. Estado de cierre de esta segunda parte > Revisión integral M1 de los cinco instrumentos del corpus — 1 de diciembre de 2026 > PPCU Hipódromo -->
- Tabla 23: NO existe en el PDF (barrido exhaustivo de las 122 páginas: 0 rótulos "Tabla 23";
  la numeración salta de la Tabla 22 en p. 80 a la Tabla 24 en p. 89). La ausencia de
  `tabla_23.json` es correcta.
<!-- Fuente local original: bloque L1181, líneas 2181-2182; sección: 12. Estado de cierre de esta segunda parte > Revisión integral M1 de los cinco instrumentos del corpus — 1 de diciembre de 2026 > PPCU Hipódromo -->
- Tabla 20 "Normatividad por vialidad" (pp. 60–61): 10 filas idénticas celda a celda en
  `tablas_estructuradas/PPCU_Hipodromo_tabla_20.json`, reviewed y chunks.
<!-- Fuente local original: bloque L1184, líneas 2197-2197; sección: 12. Estado de cierre de esta segunda parte > Revisión integral M1 de los cinco instrumentos del corpus — 1 de diciembre de 2026 > PDDU Cuauhtémoc -->
### PDDU Cuauhtémoc
<!-- Fuente local original: bloque L1185, líneas 2199-2200; sección: 12. Estado de cierre de esta segunda parte > Revisión integral M1 de los cinco instrumentos del corpus — 1 de diciembre de 2026 > PDDU Cuauhtémoc -->
- PDF sin cambios (SHA `ab2966c6bdab395075a77601d1a81034ecbcd53afe22c1fcc32978af6f03cc66`, 316 pp).
  reviewed 314/316 marcadores (faltan pp. 2–3); chunks 13, cobertura 98.59%.
<!-- Fuente local original: bloque L1186, líneas 2201-2203; sección: 12. Estado de cierre de esta segunda parte > Revisión integral M1 de los cinco instrumentos del corpus — 1 de diciembre de 2026 > PDDU Cuauhtémoc -->
- Cuadro 15 (pp. 64–74): 118 filas, 826 celdas, 7 zonas (H, HO, HC, HM, CB, E, EA), 283
  permitido / 543 prohibido / 0 por validar, notas literales; spot-check geométrico 84/84 celdas
  coinciden; primera y última actividad coinciden con el orden del PDF.
<!-- Fuente local original: bloque L1187, líneas 2204-2204; sección: 12. Estado de cierre de esta segunda parte > Revisión integral M1 de los cinco instrumentos del corpus — 1 de diciembre de 2026 > PDDU Cuauhtémoc -->
- Cuadro 16 (pp. 93–94): 5/5 filas; encabezado literal "Usos Permitido" (sic) conservado.
<!-- Fuente local original: bloque L1188, líneas 2205-2205; sección: 12. Estado de cierre de esta segunda parte > Revisión integral M1 de los cinco instrumentos del corpus — 1 de diciembre de 2026 > PDDU Cuauhtémoc -->
- Inmuebles uso autorizado (pp. 89–93): 63 filas, numeración 1–63 completa; 5/5 spot-checks.
<!-- Fuente local original: bloque L1189, líneas 2206-2210; sección: 12. Estado de cierre de esta segunda parte > Revisión integral M1 de los cinco instrumentos del corpus — 1 de diciembre de 2026 > PDDU Cuauhtémoc -->
- Cuadro 17 (pp. 97–107): parte A 3 filas, parte B 64 bandas (p. 105 correctamente sin bandas),
  lista de p. 105 con 35 entradas. CONFIRMADO: el PDF no contiene los rótulos "17-A" ni "17-B"
  (0 ocurrencias en 316 pp.; "Cuadro 17" aparece 1 vez, p. 97): son denominaciones de los
  derivados, no de la fuente. Duplicación parcial pp. 105–106 documentada (2 entradas casi
  literales + 1 parafraseada).
<!-- Fuente local original: bloque L1190, líneas 2211-2213; sección: 12. Estado de cierre de esta segunda parte > Revisión integral M1 de los cinco instrumentos del corpus — 1 de diciembre de 2026 > PDDU Cuauhtémoc -->
- Zonificación CB: representada en cuadro_15.json (118 celdas), en reviewed.txt (definición
  "Centro de Barrio (CB)" p. 63 y 16 tokens) y en el chunk `15f8544676bd`. Ningún índice
  de sección (I–IX) ausente del reviewed.
<!-- Fuente local original: bloque L1191, líneas 2214-2214; sección: 12. Estado de cierre de esta segunda parte > Revisión integral M1 de los cinco instrumentos del corpus — 1 de diciembre de 2026 > PDDU Cuauhtémoc -->
- Contenido celda a celda: 0 discrepancias en los spot-checks (84+5+5+parte A).
<!-- Fuente local original: bloque L1192, líneas 2216-2216; sección: 12. Estado de cierre de esta segunda parte > Revisión integral M1 de los cinco instrumentos del corpus — 1 de diciembre de 2026 > Ley de Establecimientos Mercantiles (5.4) -->
### Ley de Establecimientos Mercantiles (5.4)
<!-- Fuente local original: bloque L1193, líneas 2218-2221; sección: 12. Estado de cierre de esta segunda parte > Revisión integral M1 de los cinco instrumentos del corpus — 1 de diciembre de 2026 > Ley de Establecimientos Mercantiles (5.4) -->
- PDF 62 pp (SHA `93b451f31ba0bfbafc1c5e679271e79a46ef192ff15b9a3bc9219e2e5f3750e1`);
  extracted y reviewed 62/62. Artículos 1–81 completos y en orden en PDF, extracted, reviewed
  y chunks. "Artícu lo 55" (extracted) reparado en reviewed y con metadato `articulo='55'`
  correcto en chunks.
<!-- Fuente local original: bloque L1194, líneas 2222-2223; sección: 12. Estado de cierre de esta segunda parte > Revisión integral M1 de los cinco instrumentos del corpus — 1 de diciembre de 2026 > Ley de Establecimientos Mercantiles (5.4) -->
- HALLAZGO (J-28): los transitorios de la Ley y de 8 decretos de reforma (PDF pp. 47–62) no
  tienen ningún chunk. Portada: publicada 20-ene-2011; última reforma 24-dic-2025 (literal).
<!-- Fuente local original: bloque L1195, líneas 2224-2225; sección: 12. Estado de cierre de esta segunda parte > Revisión integral M1 de los cinco instrumentos del corpus — 1 de diciembre de 2026 > Ley de Establecimientos Mercantiles (5.4) -->
- Vigencia: confirmado que existen reformas de 2026 no incorporadas al corte del corpus
  (J-26): adición publicada en la G.O. CDMX el 23-jul-2026 (compilación PAOT del 23-07-2026).
<!-- Fuente local original: bloque L1196, líneas 2227-2227; sección: 12. Estado de cierre de esta segunda parte > Revisión integral M1 de los cinco instrumentos del corpus — 1 de diciembre de 2026 > Ley de Desarrollo Urbano del DF (5.1) -->
### Ley de Desarrollo Urbano del DF (5.1)
<!-- Fuente local original: bloque L1197, líneas 2229-2232; sección: 12. Estado de cierre de esta segunda parte > Revisión integral M1 de los cinco instrumentos del corpus — 1 de diciembre de 2026 > Ley de Desarrollo Urbano del DF (5.1) -->
- PDF 69 pp (SHA `6309bb77b873f350833c83e7061514918c6c63bae80a313b4be0005c67594321`);
  extracted 69/69 y reviewed 69/69: el registro previo de que el reviewed omitía pp. 61–69
  NO corresponde al archivo actual (regenerado localmente; transitorios y firmas verificados
  contra el PDF, idénticos salvo 1 acento). HALLAZGO (J-28): esos transitorios siguen sin chunks.
<!-- Fuente local original: bloque L1198, líneas 2233-2236; sección: 12. Estado de cierre de esta segunda parte > Revisión integral M1 de los cinco instrumentos del corpus — 1 de diciembre de 2026 > Ley de Desarrollo Urbano del DF (5.1) -->
- Arts. 18/60/90: encabezados partidos por OCR en extracted ("Artículo 1 8.", "6 0", "9 0");
  reviewed reparó 18 y 60, "Artículo 9 0" sigue partido; los tres artículos NO tienen chunk ni
  metadato propio (contenido en chunks con `articulo` '17', '59' y '89'). Portada: publicado
  15-jul-2010; última reforma 24-oct-2025 (literal).
<!-- Fuente local original: bloque L1199, líneas 2237-2238; sección: 12. Estado de cierre de esta segunda parte > Revisión integral M1 de los cinco instrumentos del corpus — 1 de diciembre de 2026 > Ley de Desarrollo Urbano del DF (5.1) -->
- Vigencia: decreto que reforma el art. 59 publicado en la G.O. CDMX el 22-jul-2026,
  posterior al corte del corpus (J-26).
<!-- Fuente local original: bloque L1200, líneas 2240-2240; sección: 12. Estado de cierre de esta segunda parte > Revisión integral M1 de los cinco instrumentos del corpus — 1 de diciembre de 2026 > Ley de Cultura Cívica (2.9) -->
### Ley de Cultura Cívica (2.9)
<!-- Fuente local original: bloque L1201, líneas 2242-2246; sección: 12. Estado de cierre de esta segunda parte > Revisión integral M1 de los cinco instrumentos del corpus — 1 de diciembre de 2026 > Ley de Cultura Cívica (2.9) -->
- PDF 59 pp (SHA `f67b7b592b53eacfaa99b5b49646aa054f784ee67029ce94a9673f846b229a87`);
  extracted y reviewed 59/59. El PDF contiene los artículos 1–142 + 28 BIS SIN huecos: los
  "huecos" 29/30/34/47/73 de la revisión previa existen en la fuente con encabezados
  malformados ("Artículo. 29.-", "Articulo. 30.-", "Artículo. 34.-", "Artículo.47.-",
  "Artículo73.-") que rompían la extracción; solo el 29 quedó normalizado en reviewed.
<!-- Fuente local original: bloque L1202, líneas 2247-2248; sección: 12. Estado de cierre de esta segunda parte > Revisión integral M1 de los cinco instrumentos del corpus — 1 de diciembre de 2026 > Ley de Cultura Cívica (2.9) -->
- Arts. 29 y 31: idénticos al PDF en reviewed; el 31 tiene chunk propio con metadato correcto;
  el 29 está absorbido en el chunk del art. 28 (J-28).
<!-- Fuente local original: bloque L1203, líneas 2249-2251; sección: 12. Estado de cierre de esta segunda parte > Revisión integral M1 de los cinco instrumentos del corpus — 1 de diciembre de 2026 > Ley de Cultura Cívica (2.9) -->
- Tabla del art. 32 (pp. 20–21): reconstruida con coordenadas del PDF; texto corrido en
  reviewed/chunks conserva TODOS los tokens (ninguna fila perdida); chunk `53a375f01978` con
  metadato '32' correcto. No existe archivo estructurado de esta tabla.
<!-- Fuente local original: bloque L1204, líneas 2252-2254; sección: 12. Estado de cierre de esta segunda parte > Revisión integral M1 de los cinco instrumentos del corpus — 1 de diciembre de 2026 > Ley de Cultura Cívica (2.9) -->
- HALLAZGO (J-28): 13 chunks del art. 47 llevan `articulo='46'` y el contenido real del
  art. 46 está ausente de los chunks. HALLAZGO (J-28): `fecha_publicacion='2017-12-29'` en los
  452 chunks no coincide con la portada ("EL 07 DE JUNIO DE 2019").
<!-- Fuente local original: bloque L1205, líneas 2255-2256; sección: 12. Estado de cierre de esta segunda parte > Revisión integral M1 de los cinco instrumentos del corpus — 1 de diciembre de 2026 > Ley de Cultura Cívica (2.9) -->
- Vigencia: el decreto del 21-ago-2026 (arts. 31, cuadro del 32, relativo del 29 fracc. III/IV)
  sigue sin incorporarse (J-26). Portada: publicada 07-jun-2019; última reforma 10-abr-2026 (literal).
<!-- Fuente local original: bloque L1206, líneas 2258-2258; sección: 12. Estado de cierre de esta segunda parte > Revisión integral M1 de los cinco instrumentos del corpus — 1 de diciembre de 2026 > Estado M1 -->
### Estado M1
<!-- Fuente local original: bloque L1207, líneas 2260-2263; sección: 12. Estado de cierre de esta segunda parte > Revisión integral M1 de los cinco instrumentos del corpus — 1 de diciembre de 2026 > Estado M1 -->
- Los cinco instrumentos fueron revisados y sus tablas/cuadros cotejados contra fuente, con
  evidencia rastreable (SHAs, páginas, conteos, spot-checks). Inventario completo: PPCU 23
  rótulos de tabla (1–22 y 24, sin Tabla 23) + tabla de acciones prioritarias + 24 gráficos;
  PDDU Cuadros 1–17 + Gráficos 1–6 + mapas (pp. 112–123) + Anexo (pp. 124–315).
<!-- Fuente local original: bloque L1208, líneas 2264-2268; sección: 12. Estado de cierre de esta segunda parte > Revisión integral M1 de los cinco instrumentos del corpus — 1 de diciembre de 2026 > Estado M1 -->
- No se modificó ningún archivo del repositorio en esta revisión (solo este registro documental).
  Las correcciones identificadas quedaron registradas como bloqueos explícitos (J-27, J-28)
  porque requieren decisión de canon, regeneración vía procesador o acceso a Aurora (prohibido
  en M1). Revisión jurídica humana: pendiente en los cinco instrumentos. Ninguna versión se
  declara jurídicamente vigente más allá de lo literal de las portadas y las fuentes oficiales citadas.
<!-- Fuente local original: bloque L1209, líneas 2270-2270; sección: 12. Estado de cierre de esta segunda parte > 1-dic-2026 — J-28: corrección del procesador y regeneración de chunks (LEM 5.4, LDU 5.1, LCC 2.9) -->
## 1-dic-2026 — J-28: corrección del procesador y regeneración de chunks (LEM 5.4, LDU 5.1, LCC 2.9)
<!-- Fuente local original: bloque L1210, líneas 2272-2272; sección: 12. Estado de cierre de esta segunda parte > 1-dic-2026 — J-28: corrección del procesador y regeneración de chunks (LEM 5.4, LDU 5.1, LCC 2.9) > Decisiones previas del usuario -->
### Decisiones previas del usuario
<!-- Fuente local original: bloque L1211, líneas 2274-2278; sección: 12. Estado de cierre de esta segunda parte > 1-dic-2026 — J-28: corrección del procesador y regeneración de chunks (LEM 5.4, LDU 5.1, LCC 2.9) > Decisiones previas del usuario -->
- J-27 (Tabla 22 PPCU): resuelto por corrección manual del usuario (JSON raíz con 79
  actividades / 553 celdas / 401 prohibido). No se tocó la Tabla 22 ni sus JSON; no se
  sincronizó Aurora. Los tests de `test_load_land_use_compatibility.py` se alinearon a los
  valores corregidos como consecuencia documentada (78→79, 546→553, 394→401,
  actividad_064→065 en las filas `permitido (**)`).
<!-- Fuente local original: bloque L1212, líneas 2279-2281; sección: 12. Estado de cierre de esta segunda parte > 1-dic-2026 — J-28: corrección del procesador y regeneración de chunks (LEM 5.4, LDU 5.1, LCC 2.9) > Decisiones previas del usuario -->
- J-26 (actualización de versiones normativas): postergado por decisión del usuario. Se
  trabaja con las versiones de los PDF ya presentes en el corpus; no se incorporan reformas
  posteriores ni se alteran fechas/metadatos para simular vigencia.
<!-- Fuente local original: bloque L1213, líneas 2283-2283; sección: 12. Estado de cierre de esta segunda parte > 1-dic-2026 — J-28: corrección del procesador y regeneración de chunks (LEM 5.4, LDU 5.1, LCC 2.9) > Cambios en el procesador (`legal_document_processor.py`, marca J-28) -->
### Cambios en el procesador (`legal_document_processor.py`, marca J-28)
<!-- Fuente local original: bloque L1214, líneas 2285-2288; sección: 12. Estado de cierre de esta segunda parte > 1-dic-2026 — J-28: corrección del procesador y regeneración de chunks (LEM 5.4, LDU 5.1, LCC 2.9) > Cambios en el procesador (`legal_document_processor.py`, marca J-28) -->
1. `PUBLICACION_RE`: acepta `PUBLICADA`/`PUBLICADO` (la portada de LDU dice "PUBLICADO") y
   días con dígito partido ("EL 0 7"); `extract_document_dates` ahora busca solo en los
   primeros 2000 caracteres (portada), para no caer en fechas de leyes abrogadas citadas en
   transitorios (LCC 2017-12-29; LDU 29-ene-1996).
<!-- Fuente local original: bloque L1215, líneas 2289-2290; sección: 12. Estado de cierre de esta segunda parte > 1-dic-2026 — J-28: corrección del procesador y regeneración de chunks (LEM 5.4, LDU 5.1, LCC 2.9) > Cambios en el procesador (`legal_document_processor.py`, marca J-28) -->
2. `ARTICULO_RE` tolera encabezados malformados del propio PDF de LCC ("Artículo.47.-",
   "Artículo73.-", "Articulo. 30.-").
<!-- Fuente local original: bloque L1216, líneas 2291-2293; sección: 12. Estado de cierre de esta segunda parte > 1-dic-2026 — J-28: corrección del procesador y regeneración de chunks (LEM 5.4, LDU 5.1, LCC 2.9) > Cambios en el procesador (`legal_document_processor.py`, marca J-28) -->
3. Nueva reparación de dígitos partidos en encabezados ("Artículo 9 0."→"Artículo 90.",
   "Artículo 2 4 Ter."→"Artículo 24 Ter.", "Artículo 4 3."→"Artículo 43."), verificada
   contra los PDF (la fuente trae los encabezados limpios).
<!-- Fuente local original: bloque L1217, líneas 2294-2294; sección: 12. Estado de cierre de esta segunda parte > 1-dic-2026 — J-28: corrección del procesador y regeneración de chunks (LEM 5.4, LDU 5.1, LCC 2.9) > Cambios en el procesador (`legal_document_processor.py`, marca J-28) -->
4. Nueva sección de transitorios: corte en el primer marcador `TRANSITORIOS( DEL DECRETO)?
<!-- Fuente local original: bloque L1218, líneas 2295-2297; sección: 12. Estado de cierre de esta segunda parte > 1-dic-2026 — J-28: corrección del procesador y regeneración de chunks (LEM 5.4, LDU 5.1, LCC 2.9) > Cambios en el procesador (`legal_document_processor.py`, marca J-28) -->
   + ordinal` posterior al primer artículo; cada bloque (ley + cada decreto de reforma) se
   emite como chunk con `articulo=None`, `contexto_superior='Transitorios'` y
   `needs_review=True`.
<!-- Fuente local original: bloque L1219, líneas 2298-2302; sección: 12. Estado de cierre de esta segunda parte > 1-dic-2026 — J-28: corrección del procesador y regeneración de chunks (LEM 5.4, LDU 5.1, LCC 2.9) > Cambios en el procesador (`legal_document_processor.py`, marca J-28) -->
5. `split_fracciones`: el preámbulo (texto entre el encabezado del artículo y su primera
   fracción) se conserva adjunto a la fracción I. Antes se descartaba: esto recuperó la
   fracción I "Gobierno;" del art. 71 de Alcaldías, las fracciones I ("Agua;") de los arts.
   35 y 113 del Reglamento de Auditorías, y el texto propio del art. 42 de la Ley Ambiental
   (cuyas fracciones I–IX estaban mis-atribuidas al 42 cuando son del 43).
<!-- Fuente local original: bloque L1220, líneas 2304-2304; sección: 12. Estado de cierre de esta segunda parte > 1-dic-2026 — J-28: corrección del procesador y regeneración de chunks (LEM 5.4, LDU 5.1, LCC 2.9) > Correcciones en archivos fuente (artefactos de extracción, respaldadas por PDF) -->
### Correcciones en archivos fuente (artefactos de extracción, respaldadas por PDF)
<!-- Fuente local original: bloque L1221, líneas 2306-2307; sección: 12. Estado de cierre de esta segunda parte > 1-dic-2026 — J-28: corrección del procesador y regeneración de chunks (LEM 5.4, LDU 5.1, LCC 2.9) > Correcciones en archivos fuente (artefactos de extracción, respaldadas por PDF) -->
- `LEY_DE_DESARROLLO_URBANO_DEL_DF_5.1_reviewed.txt`: "JU LIO"→"JULIO",
  "Artículo 9 0."→"Artículo 90.", "Artículo 2 4 Ter."→"Artículo 24 Ter.".
<!-- Fuente local original: bloque L1222, líneas 2308-2308; sección: 12. Estado de cierre de esta segunda parte > 1-dic-2026 — J-28: corrección del procesador y regeneración de chunks (LEM 5.4, LDU 5.1, LCC 2.9) > Correcciones en archivos fuente (artefactos de extracción, respaldadas por PDF) -->
- `LEY_DE_CULTURA_CIVICA_..._2.9_reviewed.txt`: "EL 0 7"→"EL 07".
<!-- Fuente local original: bloque L1223, líneas 2309-2311; sección: 12. Estado de cierre de esta segunda parte > 1-dic-2026 — J-28: corrección del procesador y regeneración de chunks (LEM 5.4, LDU 5.1, LCC 2.9) > Correcciones en archivos fuente (artefactos de extracción, respaldadas por PDF) -->
- `LEY_DE_ESTABLECIMIENTOS_MERCANTILES_..._5.4_extracted.txt`:
  "TRANSITOR IOS"→"TRANSITORIOS" (el PDF trae "TRANSITORIOS" limpio; el reviewed ya estaba
  limpio).
<!-- Fuente local original: bloque L1224, líneas 2313-2313; sección: 12. Estado de cierre de esta segunda parte > 1-dic-2026 — J-28: corrección del procesador y regeneración de chunks (LEM 5.4, LDU 5.1, LCC 2.9) > Archivos regenerados (solo los 3 afectados; respaldos `.backup-20261201-195542.j28`) -->
### Archivos regenerados (solo los 3 afectados; respaldos `.backup-20261201-195542.j28`)
<!-- Fuente local original: bloque L1225, líneas 2315-2317; sección: 12. Estado de cierre de esta segunda parte > 1-dic-2026 — J-28: corrección del procesador y regeneración de chunks (LEM 5.4, LDU 5.1, LCC 2.9) > Archivos regenerados (solo los 3 afectados; respaldos `.backup-20261201-195542.j28`) -->
- `LEY_DE_ESTABLECIMIENTOS_MERCANTILES_PARA_LA_CDMX_5.4_reviewed_chunks.json`: 321→343
  chunks; 22 bloques de transitorios (antes pegados al art. 81, ~50,530 chars; el art. 81
  ahora tiene 292); fecha_publicacion 2011-01-20, reforma 2025-12-24.
<!-- Fuente local original: bloque L1226, líneas 2318-2320; sección: 12. Estado de cierre de esta segunda parte > 1-dic-2026 — J-28: corrección del procesador y regeneración de chunks (LEM 5.4, LDU 5.1, LCC 2.9) > Archivos regenerados (solo los 3 afectados; respaldos `.backup-20261201-195542.j28`) -->
- `LEY_DE_DESARROLLO_URBANO_DEL_DF_5.1_reviewed_chunks.json`: 397→418; 18 bloques de
  transitorios; arts. 18/60/90 con chunk y metadato propios (antes en '17'/'59'/'89');
  fecha_publicacion 2010-07-15 (requirió aceptar "PUBLICADO"), reforma 2025-10-24.
<!-- Fuente local original: bloque L1227, líneas 2321-2324; sección: 12. Estado de cierre de esta segunda parte > 1-dic-2026 — J-28: corrección del procesador y regeneración de chunks (LEM 5.4, LDU 5.1, LCC 2.9) > Archivos regenerados (solo los 3 afectados; respaldos `.backup-20261201-195542.j28`) -->
- `LEY_DE_CULTURA_CIVICA_..._2.9_reviewed_chunks.json`: 452→489; 15 bloques de
  transitorios; arts. 46 (1 chunk, recuperado — antes ausente) y 47 (13 chunks, antes con
  `articulo='46'`) separados y con metadato correcto; fecha_publicacion 2019-06-07
  (portada del PDF: "EL 07 DE JUNIO DE 2019"), reforma 2026-04-10 (literal de portada).
<!-- Fuente local original: bloque L1228, líneas 2326-2326; sección: 12. Estado de cierre de esta segunda parte > 1-dic-2026 — J-28: corrección del procesador y regeneración de chunks (LEM 5.4, LDU 5.1, LCC 2.9) > Validaciones ejecutadas -->
### Validaciones ejecutadas
<!-- Fuente local original: bloque L1229, líneas 2328-2333; sección: 12. Estado de cierre de esta segunda parte > 1-dic-2026 — J-28: corrección del procesador y regeneración de chunks (LEM 5.4, LDU 5.1, LCC 2.9) > Validaciones ejecutadas -->
- Auditoría de los 17 documentos con `CONTEO_BASELINE`: en 12, delta == bloques de
  transitorios exactamente. En los 5 restantes cada chunk extra/faltante se verificó contra
  la fuente y resultó ser corrección (recuperos descritos arriba y en J-28 de
  `ajustes_pendientes.md`); en REGTO Verificación el único chunk eliminado era el phantom
  (93, None) que contenía el art. 93 ("Se deroga") + los transitorios pegados y mal
  etiquetados. `CONTEO_BASELINE` actualizado con los 17 conteos nuevos.
<!-- Fuente local original: bloque L1230, líneas 2334-2335; sección: 12. Estado de cierre de esta segunda parte > 1-dic-2026 — J-28: corrección del procesador y regeneración de chunks (LEM 5.4, LDU 5.1, LCC 2.9) > Validaciones ejecutadas -->
- Spot-checks contra PDF con pymupdf: LDU arts. 18/60/90 y TRANSITORIOS PRIMERO; LCC arts.
  46/47 y portada 07-jun-2019; LEM TRANSITORIOS PRIMERO — todos coinciden.
<!-- Fuente local original: bloque L1231, líneas 2336-2337; sección: 12. Estado de cierre de esta segunda parte > 1-dic-2026 — J-28: corrección del procesador y regeneración de chunks (LEM 5.4, LDU 5.1, LCC 2.9) > Validaciones ejecutadas -->
- Sin `chunk_id` duplicados en los 3 JSON regenerados. Cobertura de texto: LEM +6,820,
  LDU +43,927, LCC +5,301 caracteres respecto de los JSON anteriores.
<!-- Fuente local original: bloque L1232, líneas 2338-2341; sección: 12. Estado de cierre de esta segunda parte > 1-dic-2026 — J-28: corrección del procesador y regeneración de chunks (LEM 5.4, LDU 5.1, LCC 2.9) > Validaciones ejecutadas -->
- Verificación por mtime: solo los 3 chunks JSON de J-28 fueron modificados; los 17
  restantes conservan sus fechas originales. `PPCU_Hipodromo_tabla_22.json` (30-nov) y
  `documentos_config.json` (26-nov) intactos. La ruta PDDU/PPCU del procesador no usa
  ninguna función modificada.
<!-- Fuente local original: bloque L1233, líneas 2342-2347; sección: 12. Estado de cierre de esta segunda parte > 1-dic-2026 — J-28: corrección del procesador y regeneración de chunks (LEM 5.4, LDU 5.1, LCC 2.9) > Validaciones ejecutadas -->
- Tests: `test_load_land_use_compatibility.py` 3/3; `test_parser_ppcu_correccion.py` 20/22
  (los 2 fallos — secciones 76 vs 78 y 7.3.x vs 8.3.x del PPCU — son PREEXISTENTES frente
  al reviewed regenerado en la revisión M1, la ruta PPCU no fue tocada por J-28);
  `test_conteos_baseline` no es ejecutable dentro del límite de tiempo de esta sesión
  (procesa 17 documentos con NER), pero sus 17 aserciones se verificaron con la auditoría
  independiente antes descrita.
<!-- Fuente local original: bloque L1234, líneas 2349-2349; sección: 12. Estado de cierre de esta segunda parte > 1-dic-2026 — J-28: corrección del procesador y regeneración de chunks (LEM 5.4, LDU 5.1, LCC 2.9) > Observaciones registradas (fuera del alcance J-28, sin corregir) -->
### Observaciones registradas (fuera del alcance J-28, sin corregir)
<!-- Fuente local original: bloque L1235, líneas 2351-2351; sección: 12. Estado de cierre de esta segunda parte > 1-dic-2026 — J-28: corrección del procesador y regeneración de chunks (LEM 5.4, LDU 5.1, LCC 2.9) > Observaciones registradas (fuera del alcance J-28, sin corregir) -->
- Artículos BIS/TER sin distinción en el campo `articulo` (la regex captura solo dígitos).
<!-- Fuente local original: bloque L1236, líneas 2352-2354; sección: 12. Estado de cierre de esta segunda parte > 1-dic-2026 — J-28: corrección del procesador y regeneración de chunks (LEM 5.4, LDU 5.1, LCC 2.9) > Observaciones registradas (fuera del alcance J-28, sin corregir) -->
- Artículos cuyo texto completo es menor a 10 caracteres ("Se deroga") se descartan por el
  filtro `len < 10` del bucle de chunks: REGTO Verificación arts. 89–93 (89–92 ya faltaban
  antes de J-28; el 93 solo existía como chunk phantom con transitorios pegados).
<!-- Fuente local original: bloque L1237, líneas 2355-2356; sección: 12. Estado de cierre de esta segunda parte > 1-dic-2026 — J-28: corrección del procesador y regeneración de chunks (LEM 5.4, LDU 5.1, LCC 2.9) > Observaciones registradas (fuera del alcance J-28, sin corregir) -->
- El texto previo al artículo 1 (portada + decreto de expedición) no genera chunks en las
  tres leyes.
<!-- Fuente local original: bloque L1238, líneas 2357-2358; sección: 12. Estado de cierre de esta segunda parte > 1-dic-2026 — J-28: corrección del procesador y regeneración de chunks (LEM 5.4, LDU 5.1, LCC 2.9) > Observaciones registradas (fuera del alcance J-28, sin corregir) -->
- `LEY_DE_DESARROLLO_URBANO_DEL_DF_5.1_extracted.txt` conserva "Artículo 1 8"/"6 0"/"9 0"
  (no es consumido por el pipeline; el reviewed ya está reparado).
<!-- Fuente local original: bloque L1239, líneas 2359-2360; sección: 12. Estado de cierre de esta segunda parte > 1-dic-2026 — J-28: corrección del procesador y regeneración de chunks (LEM 5.4, LDU 5.1, LCC 2.9) > Observaciones registradas (fuera del alcance J-28, sin corregir) -->
- Fallos preexistentes del baseline PPCU en tests (secciones 76 vs 78; 7.3.x vs 8.3.x),
  correspondientes a la revisión M1 de ese instrumento.
<!-- Fuente local original: bloque L1240, líneas 2362-2362; sección: 12. Estado de cierre de esta segunda parte > 1-dic-2026 — J-28: corrección del procesador y regeneración de chunks (LEM 5.4, LDU 5.1, LCC 2.9) > Confirmaciones -->
### Confirmaciones
<!-- Fuente local original: bloque L1241, líneas 2364-2364; sección: 12. Estado de cierre de esta segunda parte > 1-dic-2026 — J-28: corrección del procesador y regeneración de chunks (LEM 5.4, LDU 5.1, LCC 2.9) > Confirmaciones -->
- No se ejecutó ningún comando Git.
<!-- Fuente local original: bloque L1242, líneas 2365-2366; sección: 12. Estado de cierre de esta segunda parte > 1-dic-2026 — J-28: corrección del procesador y regeneración de chunks (LEM 5.4, LDU 5.1, LCC 2.9) > Confirmaciones -->
- No se modificó Aurora PostgreSQL, embeddings, retriever, Lambda, API, frontend ni
  infraestructura AWS.
<!-- Fuente local original: bloque L1243, líneas 2367-2367; sección: 12. Estado de cierre de esta segunda parte > 1-dic-2026 — J-28: corrección del procesador y regeneración de chunks (LEM 5.4, LDU 5.1, LCC 2.9) > Confirmaciones -->
- J-27 no fue modificado (solo documentado como resuelto por el usuario).
<!-- Fuente local original: bloque L1244, líneas 2368-2368; sección: 12. Estado de cierre de esta segunda parte > 1-dic-2026 — J-28: corrección del procesador y regeneración de chunks (LEM 5.4, LDU 5.1, LCC 2.9) > Confirmaciones -->
- J-26 no fue actualizado (solo documentado como postergado por el usuario).
<!-- Fuente local original: bloque L1245, líneas 2370-2370; sección: 12. Estado de cierre de esta segunda parte > 4-dic-2026 — Revisión humana de los diez elementos pendientes/parciales del PPCU Hipódromo -->
## 4-dic-2026 — Revisión humana de los diez elementos pendientes/parciales del PPCU Hipódromo
<!-- Fuente local original: bloque L1246, líneas 2372-2373; sección: 12. Estado de cierre de esta segunda parte > 4-dic-2026 — Revisión humana de los diez elementos pendientes/parciales del PPCU Hipódromo -->
El usuario realizó directamente la comprobación visual del PDF fuente
`leyes_cdmx/PPCU_Hipodromo.pdf`. Resultados por elemento:
<!-- Fuente local original: bloque L1247, líneas 2375-2375; sección: 12. Estado de cierre de esta segunda parte > 4-dic-2026 — Revisión humana de los diez elementos pendientes/parciales del PPCU Hipódromo -->
| Elemento | Pág. PDF | Resultado de la revisión humana |
<!-- Fuente local original: bloque L1249, líneas 2377-2377; sección: 12. Estado de cierre de esta segunda parte > 4-dic-2026 — Revisión humana de los diez elementos pendientes/parciales del PPCU Hipódromo -->
| `PPCU_Hipodromo_tabla_08.json` (Salud) | 35 | Conforme con observación: el PDF contiene literalmente la errata «Sinaloa s/Nuevo»; se conserva como texto fuente. |
<!-- Fuente local original: bloque L1250, líneas 2378-2378; sección: 12. Estado de cierre de esta segunda parte > 4-dic-2026 — Revisión humana de los diez elementos pendientes/parciales del PPCU Hipódromo -->
| `PPCU_Hipodromo_tabla_09.json` (Educación) | 36–37 | Conforme con observación: domicilios correctamente extraídos. Algunos campos `Establecimiento` están vacíos en la fuente; el contexto permite inferir el tipo (p. ej. `Cozumel #55`, nombre `Cuauhtémoc`, aparentemente jardín de niños). Enriquecimiento semántico registrado como J-29, sin alterar el dato literal. |
<!-- Fuente local original: bloque L1251, líneas 2379-2379; sección: 12. Estado de cierre de esta segunda parte > 4-dic-2026 — Revisión humana de los diez elementos pendientes/parciales del PPCU Hipódromo -->
| `PPCU_Hipodromo_tabla_11.json` (Admón. Pública) | 40 | Conforme: las nueve filas y sus nombres están correctamente extraídos. |
<!-- Fuente local original: bloque L1252, líneas 2380-2380; sección: 12. Estado de cierre de esta segunda parte > 4-dic-2026 — Revisión humana de los diez elementos pendientes/parciales del PPCU Hipódromo -->
| `instrumentacion_fisico_natural.json` | 111–112 | Atribución confirmada: el fragmento «Dirección General de Construcción y Operación Hidráulica) programará y erogará los recursos necesarios, para completar las acciones que se describen en el apartado correspondiente a la estrategia.» corresponde al subprograma «Mejoramiento Ambiental, Renovación de Areas Verdes, Manejo y Mantenimiento de Areas Verdes, Manejo y Mantenimiento del Parque México». |
<!-- Fuente local original: bloque L1253, líneas 2381-2381; sección: 12. Estado de cierre de esta segunda parte > 4-dic-2026 — Revisión humana de los diez elementos pendientes/parciales del PPCU Hipódromo -->
| `instrumentacion_equipamiento.json` | 112 | Conforme con observación: el fragmento de la Dirección General de Construcción y Operación Hidráulica corresponde al mismo subprograma del registro anterior. |
<!-- Fuente local original: bloque L1254, líneas 2382-2382; sección: 12. Estado de cierre de esta segunda parte > 4-dic-2026 — Revisión humana de los diez elementos pendientes/parciales del PPCU Hipódromo -->
| `instrumentacion_vialidad_transporte.json` | 112 | Conforme: la extracción de la tabla es correcta. |
<!-- Fuente local original: bloque L1255, líneas 2383-2383; sección: 12. Estado de cierre de esta segunda parte > 4-dic-2026 — Revisión humana de los diez elementos pendientes/parciales del PPCU Hipódromo -->
| `instrumentacion_imagen_urbana_espacio_publico.json` | 113 | Conforme con observación: el PDF dice «Baquetas»; el usuario confirma que es errata y debe normalizarse a «Banquetas», conservando el texto literal original. Registrado como J-30. |
<!-- Fuente local original: bloque L1256, líneas 2384-2384; sección: 12. Estado de cierre de esta segunda parte > 4-dic-2026 — Revisión humana de los diez elementos pendientes/parciales del PPCU Hipódromo -->
| `instrumentacion_sitios_patrimoniales.json` | 113 | Conforme: la extracción de la celda extensa es correcta. |
<!-- Fuente local original: bloque L1257, líneas 2385-2385; sección: 12. Estado de cierre de esta segunda parte > 4-dic-2026 — Revisión humana de los diez elementos pendientes/parciales del PPCU Hipódromo -->
| `instrumentacion_estructura_urbana.json` | 114 | Conforme: las tres filas están correctamente extraídas. |
<!-- Fuente local original: bloque L1258, líneas 2386-2386; sección: 12. Estado de cierre de esta segunda parte > 4-dic-2026 — Revisión humana de los diez elementos pendientes/parciales del PPCU Hipódromo -->
| `instrumentacion_infraestructura.json` | 114 | Conforme: la última línea está correctamente extraída. |
<!-- Fuente local original: bloque L1259, líneas 2388-2388; sección: 12. Estado de cierre de esta segunda parte > 4-dic-2026 — Revisión humana de los diez elementos pendientes/parciales del PPCU Hipódromo -->
Notas de alcance:
<!-- Fuente local original: bloque L1260, líneas 2390-2391; sección: 12. Estado de cierre de esta segunda parte > 4-dic-2026 — Revisión humana de los diez elementos pendientes/parciales del PPCU Hipódromo -->
- Los diez elementos quedan con revisión humana al 4-dic-2026. No se volverá a pedir su
  cotejo visual salvo evidencia concreta de una inconsistencia.
<!-- Fuente local original: bloque L1261, líneas 2392-2393; sección: 12. Estado de cierre de esta segunda parte > 4-dic-2026 — Revisión humana de los diez elementos pendientes/parciales del PPCU Hipódromo -->
- La revisión humana confirma fidelidad documental; NO equivale a aprobar la estructura de
  los JSON ni su utilidad para recuperación RAG.
<!-- Fuente local original: bloque L1262, líneas 2394-2395; sección: 12. Estado de cierre de esta segunda parte > 4-dic-2026 — Revisión humana de los diez elementos pendientes/parciales del PPCU Hipódromo -->
- No se modificó el manifiesto ni ningún JSON. La actualización de estados del manifiesto se
  realizará durante la consolidación formal de M1, una vez revisados los demás pendientes.
<!-- Fuente local original: bloque L1263, líneas 2396-2398; sección: 12. Estado de cierre de esta segunda parte > 4-dic-2026 — Revisión humana de los diez elementos pendientes/parciales del PPCU Hipódromo -->
- Ajustes nuevos registrados en `ajustes_pendientes.md`: J-29 (enriquecimiento semántico de
  Tabla 09) y J-30 (normalización editorial de «Baquetas»), ambos pendientes, sin modificar
  los JSON en esta etapa.
<!-- Fuente local original: bloque L1264, líneas 2399-2401; sección: 12. Estado de cierre de esta segunda parte > 4-dic-2026 — Revisión humana de los diez elementos pendientes/parciales del PPCU Hipódromo -->
- La matriz de intervención por catalogación (p. 119) y la tabla de acciones prioritarias
  (pp. 101–104) NO forman parte de esta revisión humana; continúan como pendientes del
  manifiesto. Las acciones prioritarias se analizan en la entrada siguiente.

## Diferencias locales pendientes de conciliación
Los registros de esta sección se mantienen junto a los registros remotos sin escoger unilateralmente cuál prevalece. Los textos locales se conservan íntegros; los estados y resultados remotos siguen en la estructura principal. Las citas de `ajustes_pendientes.md` apuntan a su snapshot remoto/local, sin modificar esos estados.


### Plan local M1/M2 y secuencia remota M1
**Contraste remoto conservado:**
- GitHub, Plan remoto de Semana 10 / alcance M1:

  ```text
  **Esta actualización prevalece sobre la secuencia anterior en lo relativo al orden de ejecución y al alcance inmediato.** El trabajo operativo actual permanece en **M1: extracción y corrección de fuentes/artefactos de extracción**. M2 y los módulos posteriores no se consideran iniciados ni aprobados por el solo hecho de estar descritos aquí.
  ```

<!-- Fuente local original: bloque L1051, líneas 1927-1927; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > Siguiente paquete de trabajo -->
Preparar un único prompt de Cline que aborde M1.1–M1.3 y M2 en secuencia, con subpuntos numerados y reporte de evidencia por cada uno. Puede agrupar inspecciones compatibles, pero deberá detener la generación/regeneración de artefactos si encuentra una fuente no validada, una discrepancia de versión o una ambigüedad jurídica. Al finalizar, entregar matriz de estado, archivos revisados/modificados, comandos ejecutados, resultados, discrepancias, decisiones requeridas y lista exacta de puntos que habilitan M3.

### J-17/J-27 — carga histórica de Aurora y corrección de referencia
**Contraste remoto conservado:**
- GitHub, Estado remoto J-17/J-27:

  ```text
  | J-17 / J-27 | Revisión de Tabla 22 PPCU. La revisión de J-27 se reporta resuelta; conservar el registro histórico y las marcas de revisión que correspondan. No inferir estados ni afirmar validación jurídica integral. | ✅ J-27 resuelto; J-17 actualizado por la evidencia posterior |
  ```

<!-- Fuente local original: bloque L1077, líneas 1961-1961; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > Registro de correcciones M1 y cierre de J-17 — 26 de noviembre de 2026 -->
- Pendiente J-17: sincronizar `land_use_compatibility` en Aurora con la versión 78/546.
<!-- Fuente local original: bloque L1080, líneas 1964-1964; sección: 12. Estado de cierre de esta segunda parte > Semana 10 — Plan de trabajo, control de avance y auditoría exhaustiva > Registro de correcciones M1 y cierre de J-17 — 26 de noviembre de 2026 -->
- Si la carga fue exitosa, el estado vigente en Aurora es 78/546. Si no, J-17 permanece abierto con la causa observada.
<!-- Fuente local original: bloque L1182, líneas 2183-2189; sección: 12. Estado de cierre de esta segunda parte > Revisión integral M1 de los cinco instrumentos del corpus — 1 de diciembre de 2026 > PPCU Hipódromo -->
- Tabla 22 (pp. 80–81): encabezados H/HC/HO/HM/HCS/E/EA verificados; spot-check 10/10 celdas.
  HALLAZGO MAYOR (J-27): el JSON raíz (79 actividades / 553 celdas / 401 prohibido) diverge del
  estructurado (78 / 546 / 394). El raíz es más fiel al PDF: incluye "Terminales de
  autotransporte urbano y foráneo" (p. 81) que el estructurado omite, y corrige tres grafías
  ("verificentros", "paqueteria", "Industria vecina y pequeña"). El estructurado conserva el
  esquema normalizado con notas. Aurora se sincronizó (J-17) con 78/546, la versión que omite
  una fila del PDF. Decisión de canon + resincronización requieren autorización.

### J-22 — alcance de la integración técnica
**Contraste remoto conservado:**
- GitHub, Estado remoto J-22 (alcance Tabla 22 PPCU):

  ```text
  | J-22 | Integración de recuperación estructurada de Tabla 22 PPCU en el flujo público de Lambda y generación de respuestas. | Semana 9 — 24-nov-2026 | Commit `1a138f7de8cee5a4cd83b2a06eac6205e0e13feb`; consulta puntual con `activity`/`zonification` por API y consulta general desde CloudFront reportadas como probadas. No cierra validación jurídica ni captura de parámetros en frontend. |
  ```

<!-- Fuente local original: bloque L1136, líneas 2051-2051; sección: 12. Estado de cierre de esta segunda parte > J-22 — Integración de recuperación estructurada — 27 de noviembre de 2026 > Pruebas -->
**Encabezado local conservado literalmente:** `### Pruebas`
<!-- Fuente local original: bloque L1141, líneas 2059-2059; sección: 12. Estado de cierre de esta segunda parte > J-22 — Integración de recuperación estructurada — 27 de noviembre de 2026 > Estado y pendientes -->
J-22 queda en **🟡 Parcial** en `ajustes_pendientes.md`: pendiente de autorización los cambios de esquema en Aurora (CHECK de zonificación con CB, columna para notas, alias del Cuadro 15), la carga de datos, el despliegue de Lambda y la actualización del frontend. Ninguna prueba técnica equivale a validación jurídica.

### J-25 — antecedente local de aliases y J-25 remoto de permitido (*)
**Contraste remoto conservado:**
- GitHub, Estado remoto de J-25:

  ```text
  | J-25 | El estado literal permitido (*) requiere conservar su procedencia y la resolución específica que corresponda; no cambiarlo por inferencia. | ⬜ Mantener abierto salvo evidencia específica de cierre |
  ```

<!-- Fuente local original: bloque L1174, líneas 2153-2158; sección: 12. Estado de cierre de esta segunda parte > Continuación J-22 + Validación integral de las tres leyes — 27 de noviembre de 2026 > Estado -->
Ninguna ley se declara íntegramente validada para uso como fundamento
jurídico sin revisión humana. Pendientes registrados en
`ajustes_pendientes.md` (J-25 aliases del Cuadro 15; J-26 correcciones de
integridad y vigencia). Las URLs de fuente oficial quedan registradas aquí;
su incorporación a `documentos_config.json` queda como propuesta, no se
ejecutó.

### M1 — cortes de inventario del 1 y 6 de diciembre
**Contraste remoto conservado:**
- GitHub, Conteo remoto M1 de PPCU al 6-dic:

  ```text
  | PPCU Hipódromo | 122 | Índice, apartados, tablas y elementos de instrumentación revisados. Se identificaron 33 elementos; 21 cotejados, 10 parciales y 2 pendientes. |
  ```

<!-- Fuente local original: bloque L1183, líneas 2190-2195; sección: 12. Estado de cierre de esta segunda parte > Revisión integral M1 de los cinco instrumentos del corpus — 1 de diciembre de 2026 > PPCU Hipódromo -->
- Tablas 1–21 y 24 + instrumentación: manifiesto con 33 elementos y 33 archivos existentes;
  20 cotejadas, 10 parciales (incidencias documentadas: tabla_07 "+6"/"+46", tabla_09
  instituciones fusionadas, tabla_12 12,442/12,742 de la propia fuente, etc.), 2 pendientes
  (`acciones_prioritarias` pp. 101–104; `matriz_intervencion_catalogacion` p. 119, escaneo de
  baja resolución). Spot-checks de tablas 1, 12 y 24: coinciden. Gráficos 1–23 y Gráfica 24 sin
  archivo estructurado: exclusión documentada en el manifiesto.

### Discrepancias interdocumentales que deben permanecer visibles

#### X-01 — Dos asuntos distintos llevan localmente ID J-25: aliases del Cuadro 15 y significado de permitido (*). La versión remota conserva J-25 para permitido (*), no incluye por separado el pendiente de aliases.

**Procedencia:** ajustes_pendientes.md local, filas previas L162 y L164; comparación previa con GitHub mvp-estancia. **Tratamiento:** Conservar ambos textos y procedencias; no reasignar ID, cambiar estado ni borrar ninguno. Esta reconciliación actualiza ambos documentos, conforme a la instrucción vigente.

#### X-02 — S10-05 figura Pendiente en la tabla principal y Parcial en el snapshot actualizado del 6-dic.

**Procedencia:** ajustes_pendientes.md local y GitHub, snapshot S10 con fecha 6-dic-2026; comparación previa. **Tratamiento:** Conservar ambos estados y distinguir tabla/snapshot; no declarar un estado único ni cambiar las filas originales. Documentar la discrepancia en ambos archivos.


### Alcance de esta integración

Se conservan los estados remotos de J-26, J-27, J-28, J-29 y J-30; M1 permanece abierto. PR-01 a PR-09 siguen siendo decisiones humanas resueltas, sin cambiar `needs_review: true` ni `estado_revision: por_validar`. Los antecedentes locales se conservan como antecedentes y las discrepancias anteriores quedan pendientes de decisión humana.

## 6-dic-2026 — Consolidación de la ruta de cierre de Semana 10 y cinco condiciones prioritarias

**Propósito:** integrar al plan de Semana 10 cinco asuntos prioritarios identificados en la revisión del dictamen preliminar de M1. Esta entrada complementa —no sustituye ni reescribe— el plan original del 25-nov-2026, la actualización modular del 1-dic-2026 ni los avances registrados el 6-dic-2026.

### 1. Jerarquía de la ruta de trabajo

Se conservan las dos vistas de Semana 10 que ya existen en esta Bitácora:

- El plan inicial de ocho frentes (M1–M8), que cubre integridad documental, chunks/embeddings, tablas, recuperación, evaluación, arquitectura/API/frontend, operación AWS y seguridad.
- La actualización modular del 1-dic-2026, que precisa el pipeline documental y prevalece para el orden operativo inmediato: M1 extracción; M2 calidad de extracción y cotejo; M3 chunking/metadatos; M4 calidad de vectorización; M5 recuperación; M6 generación y citas; M7 integración/API/frontend; M8 evaluación, operación y entrega.

**Estado operativo:** el trabajo inmediato permanece limitado a M1 y sus comprobaciones de calidad vinculadas. No se considera M1 aceptado ni se habilita M2/M3 por la existencia de informes, pruebas aisladas o archivos. Cada gate requiere evidencia y aceptación explícita.

### 2. Cinco asuntos prioritarios incorporados al cierre

#### C-01 — Criterio formal de aceptación de M1 y reproducción de pruebas

**Relacionados:** plan inicial M1/M5; pipeline modular M1/M2; asuntos J-07/J-15 y S10.

- Definir criterios verificables para cada uno de los cinco instrumentos del corpus.
- Identificar PDF fuente, versión, páginas, artefactos derivados, hashes disponibles y relación entre ellos.
- Reproducir las verificaciones con comandos registrados y conservar salidas completas.
- Para cada hallazgo registrar identificador, instrumento, página, archivo/objeto/chunk, resultado, evidencia y resolución o bloqueo.
- Separar comprobación documental, validación técnica, prueba AWS/E2E y revisión jurídica humana.
- Preparar una matriz de aceptación con estado Comprobado, Parcial, Pendiente, Bloqueado o No aplica. La aceptación global de M1 requiere decisión expresa; no se deduce de porcentajes ni de conteos agregados.

**Entregable:** matriz de aceptación M1 reproducible para los cinco instrumentos y relación explícita de bloqueos residuales.

#### C-02 — Integridad de chunks de las tres leyes

**Relacionados:** plan inicial M1/M2/M5; pipeline modular M1/M2/M3; J-28 y observaciones posteriores.

- Reexaminar los artefactos vigentes de LEM 5.4, LDU 5.1 y LCC 2.9 contra sus PDF incorporados al corpus.
- Comprobar transitorios, encabezados, artículos BIS/TER, asignación de metadatos, artículos cortos, preámbulos y fechas de publicación.
- Distinguir los defectos ya corregidos por J-28 de las observaciones expresamente dejadas fuera de su alcance.
- Verificar que los chunks actuales reflejen los derivados corregidos y que sus IDs, citas, páginas y metadatos sean consistentes.
- No incorporar reformas posteriores ni sustituir los PDF del corpus: J-26 continúa postergado por decisión del usuario.
- No regenerar chunks ni embeddings hasta que se valide la fuente, se presente comparación previa y exista autorización.

**Entregable:** matriz por ley con artículo/transitorio, página PDF, chunk esperado/actual, defecto, evidencia y estado. Cualquier corrección propuesta debe señalar el archivo fuente o procesador responsable.

#### C-03 — Conciliación del conteo 62/64 del Cuadro 17 del PDDU

**Relacionados:** plan inicial M1/M3; pipeline modular M1/M2; J-19 y el inventario de cuadros PDDU.

- Localizar los documentos y artefactos que reportan 62 y 64 bandas/elementos.
- Determinar si los conteos usan la misma unidad: bandas, filas, segmentos, continuaciones o registros estructurados.
- Cotejar títulos, páginas, continuaciones, celdas fusionadas, duplicaciones y límites de cada elemento contra el PDF.
- Identificar exactamente qué dos elementos explican la diferencia, si la diferencia se confirma; no asumir de antemano que se trata de dos bandas omitidas.
- Conservar el inventario con identificadores estables y páginas de procedencia.

**Entregable:** conciliación reproducible 62/64, con lista nominal de elementos y explicación de cada diferencia o bloqueo.

#### C-04 — Significado y tratamiento de «condicionados» en el Cuadro 15 del PDDU

**Relacionados:** plan inicial M1/M3/M4; pipeline modular M1/M2/M5/M6; J-19, J-22 y el pendiente de aliases del Cuadro 15.

- Localizar el término y sus apariciones en el PDF, encabezados, celdas, notas y artefactos derivados.
- Determinar primero qué dice literalmente la fuente y dónde aparece; no asumir que «condicionados» constituye una categoría/estado independiente.
- Distinguir el texto literal de la nota o condición, la representación estructurada y cualquier interpretación.
- Verificar que las 118 actividades, 826 celdas, zonificaciones y notas tengan trazabilidad, sin convertir condiciones en permisos o prohibiciones.
- Someter la interpretación normativa y su efecto sobre la consulta a revisión jurídica humana.
- No modificar esquema, aliases, datos de Aurora, recuperador ni frontend como parte de esta comprobación.

**Entregable:** ficha de cotejo del Cuadro 15 con página, celda/actividad, texto literal, nota asociada, representación actual y pregunta jurídica pendiente.

#### C-05 — Estado real de Aurora, reversibilidad y autorización jurídica

**Relacionados:** plan inicial M2/M3/M8; pipeline modular M3/M4/M8; J-17/J-22/J-25/J-26.

- Antes de cualquier carga, verificar el estado real del esquema y los datos de Aurora; los conteos históricos no acreditan el estado actual.
- Contrastar los registros locales con la carga histórica conocida y señalar explícitamente cualquier dato que no pueda confirmarse.
- Revisar estáticamente el procedimiento de carga y el posible rollback por `document_id`: alcance de borrado/reemplazo, claves foráneas, transacciones, respaldo y recuperación.
- Preparar una propuesta de operación reversible, sin ejecutarla.
- Obtener revisión jurídica de vigencia, significado de estados/notas, aplicabilidad y suficiencia de citas antes de utilizar las estructuras como fundamento.
- No conectarse ni ejecutar consultas contra Aurora, no cargar ni modificar datos, no alterar esquema y no desplegar sin autorización expresa específica.

**Entregable:** diagnóstico documentado de esquema/datos (cuando exista autorización para consulta de solo lectura), revisión estática del cargador/rollback y plan de operación con riesgos, respaldos, validaciones y autorizaciones requeridas.

### 3. Cotejos que debe realizar una persona

Las siguientes comprobaciones son más confiables y eficientes mediante revisión visual directa del PDF, con registro de página y resultado. Copilot puede preparar las referencias y señalar diferencias, pero no sustituye la observación humana:

1. **PDDU, Cuadro 17:** cotejo visual de cada banda, continuación y celda fusionada en las páginas correspondientes para resolver el conteo 62/64. La inspección debe registrar qué se contó y evitar comparar unidades distintas.
2. **PDDU, Cuadro 15:** lectura visual del encabezado, celdas y notas donde aparezca «condicionados». La determinación de su significado y efecto normativo requiere además revisión jurídica humana.
3. **PPCU, matriz de intervención/catalogación, página 119:** la Bitácora ya registra que la resolución de la imagen impide un cotejo completo. Solo una persona que inspeccione el original legible puede decidir si los valores se distinguen; no completar por inferencia.
4. **Cualquier discrepancia OCR o de estructura detectada en las tres leyes:** Copilot puede localizar y comparar texto, pero los casos dudosos de encabezados, signos, tablas, transitorios o distribución visual deben cotejarse contra la página del PDF.
5. **Aceptación jurídica final de los cinco instrumentos:** la vigencia, interpretación, aplicabilidad y suficiencia de una disposición/cita no se resuelven con pruebas de software ni con coincidencia textual.

### 4. Verificaciones automatizables por Copilot

Copilot puede realizar primero, en modo de solo lectura y sobre el repositorio local:

- inventario de los archivos fuente y derivados existentes, tamaños y hashes;
- validación sintáctica de JSON y esquemas ya definidos;
- conteos reproducibles de registros, actividades, celdas, chunks, artículos, transitorios y bandas, indicando exactamente qué unidad cuenta cada script;
- búsqueda de encabezados/artículos/transitorios y comparación de índices, texto revisado y chunks;
- detección de IDs duplicados, referencias ausentes, chunks vacíos, metadatos inconsistentes y relaciones documento/chunk;
- comparación de scripts, tests y artefactos de carga, incluyendo alcance de rollback;
- ejecución de pruebas locales no destructivas ya existentes, con comando y salida completos.

Una comprobación automatizada no convierte un resultado en validación jurídica ni autoriza regenerar artefactos. Los conteos deben acompañarse de la lista de elementos que los componen.

### 5. Secuencia de cierre y puertas de avance

1. Ejecutar las verificaciones locales de solo lectura de C-01 a C-04 y preparar la evidencia para los cotejos humanos.
2. Realizar los cotejos visuales señalados en la sección 3 y registrar las decisiones humanas, sin alterar los originales.
3. Integrar resultados y bloqueos en la matriz M1. Distinguir errores confirmados, diferencias de conteo, dudas documentales y cuestiones jurídicas.
4. Solicitar aceptación expresa de M1. Si quedan bloqueos, describir su impacto y solicitar decisión; no declarar cierre tácito.
5. Solo después de aceptar M1, proponer el paquete M2/M3 correspondiente. La generación o regeneración de chunks, embeddings y cualquier carga permanecen sujetas a autorización.
6. Revisar Aurora, rollback y datos únicamente bajo autorización específica. La revisión jurídica es una condición independiente y no se sustituye por la aceptación técnica.
7. Continuar con los módulos restantes del plan original de Semana 10: recuperación y evaluación; generación/citas; integración/API/frontend; documentación, seguridad, operación, demo y entrega.

### 6. Restricciones y estado

- M1 permanece **abierto**; esta entrada no acepta ni cierra el módulo.
- M2 y los módulos posteriores no se consideran iniciados por esta actualización.
- No modificar PDFs originales, fuentes revisadas, JSON, procesador, chunks, embeddings, retriever, Lambda, API, frontend, Aurora, IAM, Terraform ni recursos AWS durante las verificaciones iniciales.
- No invocar Bedrock, ejecutar cargas, desplegar, reconstruir ni destruir DEV.
- No cambiar `needs_review`, `estado_revision` ni estados literales.
- No incorporar reformas posteriores al corpus ni reabrir J-26.
- No hacer commit/push local desde Copilot sin autorización expresa. Esta actualización documental se publicó directamente en GitHub, rama `mvp-estancia`.



## 7-dic-2026 — Registro de cotejos humanos 1–14 (PPCU, PDDU y leyes)

**Alcance:** incorporar los resultados comunicados por el usuario para los 14 cotejos humanos. Esta nota documenta observaciones de fuente, decisiones de representación y pendientes. No modifica PDF, archivos reviewed, JSON, chunks, embeddings, recuperador, Aurora, Lambda, API ni frontend. Tampoco declara aceptado M1.

### A. PPCU Hipódromo

**Cotejo Humano 1 — Tabla 08, página 35**
- Archivo: `PPCU_Hipodromo_tabla_08.json`.
- Resultado: la extracción es correcta. La celda dice literalmente «Sinaloa s/Nuevo».
- Tratamiento: conservar el texto literal; no corregirlo editorialmente.

**Cotejo Humano 2 — Tabla 09, páginas 36–37**
- Archivo: `PPCU_Hipodromo_tabla_09.json`.
- Resultado: son dos filas separadas. «Cámara de Comercio» corresponde al domicilio «Guanajuato #69» y «Amado Nervo» corresponde a «Bajío #307». La calle «Choapan» está correctamente transcrita.
- Tratamiento: conservar la separación de las dos filas y sus correspondencias. No fusionar los registros.

**Cotejo Humano 3 — Instrumentación físico-natural, páginas 111–112**
- Archivo: `PPCU_Hipodromo_instrumentacion_fisico_natural.json`.
- Resultado: el fragmento «…Operación Hidráulica) programará…» pertenece a la celda anterior, cuyo subprograma es «Mejoramiento Ambiental. Renovación…».
- Tratamiento: registrar la continuidad de la celda; no tratar el fragmento como una fila independiente.

**Cotejo Humano 4 — Instrumentación de equipamiento, página 112**
- Archivo: `PPCU_Hipodromo_instrumentacion_equipamiento.json`.
- Resultado: la nota del JSON es correcta. Una sola celda contiene dos acciones del subprograma, separadas por punto y seguido, y una sola instrumentación.
- Tratamiento: conservar una celda; no dividirla en dos.

**Cotejo Humano 5 — Instrumentación de vialidad y transporte, página 112**
- Archivo: `PPCU_Hipodromo_instrumentacion_vialidad_transporte.json`.
- Resultado: la extracción del JSON es correcta.
- Tratamiento: no se identifica corrección derivada de este cotejo.

**Cotejo Humano 6 — Instrumentación de sitios patrimoniales, página 113**
- Archivo: `PPCU_Hipodromo_instrumentacion_sitios_patrimoniales.json`.
- Resultado: el texto está completo y contiene dos acciones del subprograma y varias instrumentaciones. El JSON las representa actualmente como dos filas, aunque el cotejo humano identifica una sola fila extensa.
- Tratamiento: no modificar ahora la estructura. Se conserva la observación para decidir si la diferencia de representación afecta la recuperación; el usuario considera que posiblemente no sea necesario cambiarla.

**Cotejo Humano 7 — Instrumentación de infraestructura, página 114**
- Archivo: `PPCU_Hipodromo_instrumentacion_infraestructura.json`.
- Resultado: los textos están completos.
- Tratamiento: no se identifica corrección derivada de este cotejo.

**Cotejo Humano 8 — Acciones prioritarias, páginas 101–104**
- Archivo: `PPCU_Hipodromo_acciones_prioritarias.json`.
- Resultado reportado por el usuario: el JSON actual contiene 56 páginas y se encuentra en el entorno local.
- Límite de verificación: el artefacto local no se ha inspeccionado ni se ha confirmado que esté incorporado en GitHub. Por tanto, el antecedente anterior de cero filas queda actualizado como observación histórica, pero no se declara validado el nuevo archivo ni se considera cerrado el elemento del inventario hasta comprobar el artefacto local y su estructura.
- Tratamiento: no sobrescribir ni sustituir archivos. Mantener la verificación pendiente de la versión local.

**Cotejo Humano 9 — Matriz de intervención por calidad de catalogación, página 119**
- Archivo: `PPCU_Hipodromo_matriz_intervencion_catalogacion.json`.
- Resultado: la matriz no es legible en el PDF disponible. Se requiere consultar el texto original para determinar si existe una versión legible.
- Tratamiento: trasladar esta actividad a trabajo posterior al cronograma de 10 semanas. No completar valores por inferencia ni declarar resuelta la matriz.

### B. PDDU Cuauhtémoc

**Cotejo Humano 10 — Artefacto denominado `PDDU-CUAUHTÉMOC_cuadro_17.json`, páginas 97–107**
- Resultado: el JSON reúne varias tablas y su nombre/identificador actual no describe adecuadamente la estructura. El Cuadro 17 propiamente dicho en la página 97 es una tabla de cuatro filas, incluido el título. El JSON, en cambio, inicia en la página 97 y termina en la 107.
- La revisión humana identifica las siguientes tablas asociadas a acciones estratégicas:
  1. Página 98: tabla completa en esa página.
  2. Páginas 99–100: tabla que inicia en la 99 y continúa hasta la 100.
  3. Páginas 101–102: tabla que inicia en la 101 y termina en la 102.
  4. Páginas 102–103: tabla que inicia en la 102 y termina en la 103.
  5. Página 103: tabla que inicia y termina en esa página.
  6. Página 104: tabla que inicia y termina en esa página.
  7. Página 106: tabla que inicia y termina en esa página.
  8. Página 107: tabla que inicia y termina en esa página.
- Cada tabla se asocia a una acción estratégica; por ejemplo, «6.1.1 Socioeconómicas» corresponde a la tabla de la página 98. Las tablas que comienzan en la página 98 utilizan las columnas «Programa», «Subprograma», «Ubicación» y «Plazos de Ejecución». El número de filas debe determinarse distinguiendo el contenido de cada columna; no basta contar bandas de texto sin identificar su columna.
- Tratamiento: revisar el modelo de datos y la denominación del artefacto para representar por separado las tablas y su acción estratégica asociada. La lista de la página 105 debe conservarse como elemento separado. No asumir que las 64 bandas previamente reportadas equivalen a filas homogéneas de una sola tabla.

**Cotejo Humano 11 — Cuadro 15, notas 1 y 2**
- Archivo: `PDDU-CUAUHTÉMOC_cuadro_15.json`.
- Resultado: el usuario identifica el significado de las notas de la siguiente manera:
  - **Nota 1:** «En las Colonias: Morelos, Peralvillo, Ex Hipódromo de Peralvillo, Maza, Felipe Pescador, Valle Gómez, Tránsito, Esperanza y Paulino Navarro, con zonificación Habitacional se permitirá el Comercio vecinal de productos alimenticios frescos o semiprocesados y el Comercio vecinal de productos básicos, de uso personal y doméstico en planta baja y en un área máxima de 50 m2.»
  - **Nota 2:** «En las Colonias Juárez (excepto el Sector Oriente de la Colonia Juárez), Roma Norte y Tabacalera con zonificación HM, se permitirán estos usos del suelo, sólo en los predios localizados sobre los corredores urbanos con zonificación HO y HM.»
- Interpretación comunicada por el usuario: son condicionantes para permisos de actividades de uso de suelo, aplicables únicamente en determinadas colonias; no son condiciones de carácter general.
- Tratamiento: conservar las notas completas y su asociación con las celdas correspondientes. La revisión humana aclara su alcance descriptivo, pero no sustituye la revisión jurídica de su efecto normativo.

**Cotejo Humano 12 — Inmuebles con uso autorizado, páginas 89–93**
- Archivo: `PDDU-CUAUHTÉMOC_inmuebles_uso_autorizado.json`.
- Resultado: las páginas 80 y 85 no guardan relación con el cuadro de inmuebles con uso autorizado. El JSON identifica correctamente el inicio en la página 89 y el final en la página 93.
- Tratamiento: cada fila que contenga un inmueble o dirección con la leyenda «condicionado» debe conservar íntegramente el texto «Cambio condicionado a cumplir con el procedimiento establecido en el Artículo 26 de la LDUDF», asociado al inmueble o dirección correspondiente. No convertir esa condición particular en un estado general del Cuadro 15.

### C. Corpus de leyes

**Cotejo Humano 13 — LEM 5.4, artículo 4, fracción XIII**
- Archivo: `leyes_cdmx/LEY_DE_ESTABLECIMIENTOS_MERCANTILES_PARA_LA_CDMX_5.4_reviewed_chunks.json`.
- Verificación en GitHub: el commit `f11866baabecb8f2907364f799b3b72307d51810` (6-dic-2026) incluye la versión regenerada del JSON de chunks de LEM y su respaldo `.backup-20261201-195542.j28`. El archivo actual contiene 343 chunks.
- El chunk `7605c19b4822` existe. Sus metadatos identifican `articulo: "4"`, `fraccion: "XIII"`; su texto incorpora las fracciones XIII bis, XIII ter y XIII quáter dentro del mismo chunk y la cita corresponde al artículo 4, fracción XIII.
- El mismo commit incorpora el JSON regenerado de LCC con 489 chunks y su respaldo J-28.
- Conclusión: la regeneración asociada a J-28 sí quedó incorporada en GitHub; el artículo 4, fracción XIII y sus apartados bis/ter/quáter ya están en el chunk señalado. No se requiere regenerar de nuevo por este cotejo. Esta constatación de estructura no constituye una conclusión sobre la vigencia o los efectos jurídicos de esas disposiciones.

**Cotejo Humano 14 — LCC 2.9, tabla del artículo 32, páginas 20–21**
- Archivo: `LEY_DE_CULTURA_CIVICA_DE_LA_CIUDAD_DE_MEXICO_2.9_reviewed_chunks.json` y el artefacto estructurado que se defina para la tabla.
- Resultado: esta tabla debe recuperarse mediante el recuperador estructurado; no debe depender exclusivamente de recuperación semántica de texto lineal.
- Antecedente: J-28 ya documenta que el texto corrido conserva las filas, pero que no existe un archivo estructurado de la tabla.
- Tratamiento: registrar como trabajo pendiente el diseño de extracción/representación y recuperación estructurada para que la tabla pueda consultarse conservando filas, columnas, valores y procedencia. No modificar ahora el retriever, el esquema de Aurora ni crear tablas nuevas.

### D. Estado derivado de los 14 cotejos

- **Cotejos con resultado humano confirmado:** 1, 2, 3, 4, 5, 7, 11 (aclaración descriptiva de las notas) y 12.
- **Cotejo 13:** confirmado contra el archivo y el historial de GitHub; J-28 ya había regenerado y publicado los chunks.
- **Cotejo 6:** texto completo; discrepancia de representación entre una fila visual y dos filas JSON queda documentada, sin cambio autorizado ni necesidad demostrada de modificarla.
- **Cotejo 8:** existencia de un JSON local de 56 páginas reportada por el usuario; falta inspección directa y confirmación de versionado.
- **Cotejo 9:** pospuesto para después del cronograma de 10 semanas.
- **Cotejo 10:** pendiente rediseñar la representación del conjunto de tablas por acción estratégica.
- **Cotejo 14:** pendiente habilitar recuperación estructurada de la tabla del artículo 32.
- Estos resultados no aceptan M1 ni autorizan M2/M3, regeneración de artefactos, carga de datos o cambios al recuperador.

