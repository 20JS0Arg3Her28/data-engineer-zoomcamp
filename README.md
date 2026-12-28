# Data Engineering Zoomcamp — implementación

Implementación propia del [Data Engineering Zoomcamp](https://github.com/DataTalksClub/data-engineering-zoomcamp)
de DataTalksClub, módulo por módulo, con la infraestructura provisionada en
Google Cloud.

Este repositorio no es un fork del curso: es mi código, mi estructura y mis
notas sobre lo que fui resolviendo.

> **Rellená esto:** dos o tres frases sobre por qué estás haciendo el curso y
> qué querés demostrar con el repo. Es lo primero que lee alguien que lo abre.

---

## Stack

| Capa | Herramienta |
|---|---|
| Contenedores | Docker, Docker Compose |
| Base de datos local | PostgreSQL 13 |
| Infraestructura como código | Terraform |
| Nube | Google Cloud (Cloud Storage, BigQuery) |
| Lenguaje | Python 3 (pandas, SQLAlchemy) |
| Gestión de entorno | uv |

---

## Estructura

```
.
├── 01-docker-postgres/      Ingesta del dataset NY Taxi a Postgres en contenedores
├── 02-terraform-gcp/        Data lake en GCS y data warehouse en BigQuery con Terraform
├── 03-bigquery/             (pendiente)
├── 04-analytics-engineering/(pendiente)
├── 05-batch/                (pendiente)
├── 06-streaming/            (pendiente)
└── proyecto-final/          (pendiente)
```

Cada carpeta tiene su propio `README.md` con el detalle de ese módulo.

---

## Módulo 1 — Docker y Postgres

Ingesta del dataset público de viajes en taxi de Nueva York a una base
PostgreSQL corriendo en contenedores.

**Qué hay:**

| Archivo | Qué es |
|---|---|
| `docker-compose.yaml` | Postgres y pgAdmin en una red común |
| `ingest_data.py` | Descarga el CSV, lo lee por chunks y lo carga con SQLAlchemy |
| `data_ingestion.ipynb` | El mismo proceso explorado paso a paso |
| `pyproject.toml` / `uv.lock` | Dependencias fijadas |

**Cómo correrlo:**

```bash
cd 01-docker-postgres
./download_data.sh          # trae el CSV, que no está versionado
docker compose up -d
uv run python ingest_data.py
```

> **Rellená esto:** el puerto que usaste y por qué, si tuviste que cambiarlo.

---

## Módulo 2 — Terraform y GCP

Provisiona un bucket de Cloud Storage (data lake) y un dataset de BigQuery
(data warehouse) con Terraform.

**Qué hay:**

| Archivo | Qué es |
|---|---|
| `main.tf` | Los dos recursos y el provider |
| `variables.tf` | Declaración de variables |
| `terraform.tfvars.example` | Plantilla de valores — copiala a `terraform.tfvars` |

**Cómo correrlo:**

```bash
cd 02-terraform-gcp
cp terraform.tfvars.example terraform.tfvars   # y poné tus valores
export GOOGLE_APPLICATION_CREDENTIALS=~/.gc/tu-clave.json

terraform init
terraform plan
terraform apply
terraform destroy     # al terminar
```

**Requisitos previos en GCP:** un proyecto con facturación activa, una service
account con los roles `storage.admin`, `storage.objectAdmin` y `bigquery.admin`,
y las APIs `iam` e `iamcredentials` habilitadas.

---

## Manejo de credenciales

Ninguna credencial vive en este repositorio.

| Archivo | Estado |
|---|---|
| Clave JSON de la service account | Fuera del repo, en `~/.gc/`, con permisos `600` |
| `terraform.tfvars` | Ignorado por git |
| `terraform.tfvars.example` | Versionado, con valores de ejemplo |
| `terraform.tfstate` | Ignorado — puede contener secretos en texto plano |

El patrón es el mismo de `.env` / `.env.example`: se versiona la forma, nunca
el contenido.

---

## Notas de implementación

Problemas reales que aparecieron y cómo se resolvieron. Esta sección es la que
vale.

> **Rellená y ampliá.** Lo de abajo son los que ya resolviste; agregá los que
> vayan saliendo. Escribilos como el problema, la causa y la solución — no como
> una lista de pasos.

**El proyecto de GCP va sin organización.** Las cuentas nuevas de Google generan
una organización automática, y sus políticas *secure-by-default* bloquean la
creación de claves JSON de service account — justo lo que Terraform necesita.
La consola web mete todo en la organización por defecto; `gcloud projects create`
sin `--organization` lo deja fuera. Efecto secundario: el selector de proyectos
de la consola filtra por organización y no muestra el proyecto, hay que cambiar
el filtro a "Sin organización".

**`gcloud auth login` no autentica a Terraform.** Son tres mecanismos distintos:
`gcloud auth login` (la CLI), `gcloud auth application-default login` (las
librerías) y la variable `GOOGLE_APPLICATION_CREDENTIALS` (la service account,
y tiene prioridad sobre las otras dos). Haber corrido el primero y ver "You are
now logged in as…" no implica que Terraform pueda autenticarse.

**`force_destroy` y `delete_contents_on_destroy`.** Sin el primero, `terraform
destroy` falla con un bucket que tenga objetos. Sin el segundo, falla con un
dataset de BigQuery que tenga tablas. En ambos casos el recurso queda vivo
consumiendo crédito.

---

## Control de costos

El curso corre dentro del crédito de prueba de GCP. Medidas tomadas:

- Presupuesto de alerta mensual con umbrales al 50 %, 90 % y 100 %, midiendo
  gasto **bruto** (sin descontar créditos, para que la alerta llegue a sonar)
- `terraform destroy` al cerrar cada sesión de trabajo
- Revisión del consumo en la consola antes de empezar

---

## Referencias

- [Data Engineering Zoomcamp](https://github.com/DataTalksClub/data-engineering-zoomcamp) — DataTalksClub
- [NYC TLC Trip Record Data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page)