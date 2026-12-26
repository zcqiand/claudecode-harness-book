# Ingeniería de Harness: Construir sistemas fiables en torno a Claude Code - Listados de código

[English](README.md) | [日本語](README.ja.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [Deutsch](README.de.md) | Español

## Sobre este libro

*Ingeniería de Harness: Construir sistemas fiables en torno a Claude Code* es un libro práctico de ingeniería de IA orientado a aplicaciones («application-driven»). Es el primero en exponer de forma sistemática la fórmula de ingeniería «AI Agent = Modelo (Model) + Capacidad de ingeniería (Harness)» y te enseña a pasar de la «interacción tipo gacha» a la «salida controlable»: el problema no está en la capacidad del modelo, sino en la capacidad de ingeniería. Sus 20 capítulos se organizan en cuatro volúmenes: el volumen del plano de control establece la comprensión de la ingeniería de Harness mediante experimentos comparativos y primeros principios, y explica a fondo la gobernanza del contexto y los límites de permisos; el volumen del motor de ejecución profundiza en Agent Loop y Query Loop y cubre la descomposición de tareas, la colaboración entre varios archivos, la recuperación de errores y la persistencia; el volumen del proyecto de extremo a extremo entrega un sistema completo de nivel productivo para el flujo de reembolso de gastos; y el volumen de escalado aborda arquitecturas multiagente, gestión del conocimiento en equipo, control de costes y seguridad y cumplimiento.

Tecnologías y versiones: basado en Claude Code (versión del segundo trimestre de 2026) y los modelos Claude Sonnet 4.6 / Claude Opus 4.7; los proyectos prácticos abarcan Python 3.10+ (un juego RPG de aventuras de texto) y Java 21 + Spring Boot 3.3 + React 18 + PostgreSQL 16 (el sistema de reembolso de gastos), y llevan a la práctica CI/CD y la colaboración multiagente.

Público objetivo: estudiantes universitarios que se incorporan al mercado laboral y programadores en transición: desarrolladores con base de Python que quieren dominar habilidades prácticas de desarrollo de aplicaciones de IA, e ingenieros que desean usar Claude Code a escala y a bajo coste en equipos y empresas. Al terminar tendrás un marco mental «Model + Harness», podrás entregar un sistema completo con base de datos, API, frontend y despliegue, y reducirás notablemente el desperdicio de Token y aumentarás la tasa de éxito al primer intento.

## Características del libro

**Primero, innovación en la metodología central.** Expone por primera vez de forma sistemática la fórmula de ingeniería «AI Agent = Model + Harness»; no enseña un manual de uso de herramientas, sino una metodología completa y un marco de pensamiento para usar la IA con enfoque de ingeniería.

**Segundo, arranque con un experimento comparativo contundente.** Se ejecuta el mismo Prompt en dos entornos —«llamada a la API en bruto» y «Harness completo»— y los datos muestran de forma directa la enorme diferencia de resultados, para que veas con tus propios ojos el valor de la ingeniería de Harness.

**Tercero, tres casos prácticos progresivos.** Un juego RPG de aventuras de texto, un sistema de flujo de reembolso de gastos y un sistema multiagente de apoyo al aprendizaje con IA cubren todo el espectro desde el desarrollo individual hasta la colaboración en equipo; cada caso es un proyecto completo y ejecutable.

**Cuarto, control preciso y orientación al coste.** Explica técnicas de control preciso como la salida estructurada, las declaraciones de restricciones y la precarga de contexto, y encierra esas capacidades en configuraciones desplegables como settings.json, permisos, Hooks y modo headless. Cierra con el control de costes y la economía de Token, para que incluso los equipos con presupuesto limitado puedan usar bien la IA.

## Sobre los listados de código

Todos los listados de código del libro están recopilados en este directorio y corresponden a los bloques de título "代码清单 N-M" (Listado N-M) del manuscrito.

### Entorno de ejecución

```bash
# Entorno de ejecución: se requieren Claude Code CLI y Python 3.10+ (el caso RPG está implementado solo con la biblioteca estándar, sin dependencias de terceros); primero verifica que ambos estén disponibles
claude --version
python3 --version
# Ejecutar un listado bash individual (tomando como ejemplo el capítulo 1, «Instalación nativa de Claude Code»)
bash "src/代码清单1-3_ 原生安装Claude Code.sh"
# Ejecutar un listado de Python: entra en el proyecto RPG de aventuras de texto (text-adventure-rpg), instálalo y arráncalo
cd text-adventure-rpg
pip install -e .
text-rpg
```

### Estructura de directorios

```
src/
├── 代码清单1-* … 代码清单20-*   # Capítulos 1-20, 152 archivos de listado en total (nomenclatura «代码清单N-M_ 描述.扩展名», es decir, ListingN-M_description.ext)
└── extracted_code_manifest.json   # Índice de todos los listados (title/lang/chapter_file/line/extracted_file/source)
```
