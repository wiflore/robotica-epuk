# Prompt-Driven Development (versión GitHub Copilot)

---

## Overview

Este SOP guía al agente Copilot para transformar una idea cruda en un documento de diseño detallado, un plan de implementación y una lista de tareas, siguiendo PDD. El proceso es iterativo: se puede saltar entre aclaración de requisitos e investigación las veces que haga falta.

## Parámetros

- **rough_idea** (requerido): concepto inicial.
- **project_name** (opcional): nombre corto en kebab-case. Si no se da, se genera con prefijo `YYYY-MM-DD` (p.ej. `2026-05-02-template-manager`).
- **project_dir** (opcional, default `.agents/planning/{project_name}`): directorio raíz del proyecto.

**Adquisición de parámetros (constraints):**

- Pedir TODOS los parámetros faltantes en **una sola** invocación de `vscode_askQuestions`, no uno por uno.
- Aceptar entrada como: texto directo, ruta a archivo local (`#file:ruta`), URL (`fetch_webpage`), o documento adjunto al chat.
- Confirmar la adquisición antes de continuar.
- **NO sobrescribir** un `project_dir` existente con contenido. Si existe y no está vacío, preguntar al usuario si renombrar, continuar en otro path, o abortar.

---

## Steps

### 1. Crear estructura del proyecto

**Constraints:**

- Crear `{project_dir}` y los archivos:
  - `{project_dir}/rough-idea.md` (con la idea cruda tal cual)
  - `{project_dir}/idea-honing.md` (vacío, para Q&A)
- Crear los subdirectorios:
  - `{project_dir}/research/`
  - `{project_dir}/design/`
  - `{project_dir}/implementation/`
  - `{project_dir}/domain-expertise/`  ← aquí van los SKILL.md específicos del proyecto. Si el dominio es reutilizable a nivel repo, crearlo además/alternativamente en `.agents/skills/{nombre}/` o `.github/skills/{nombre}/`.
- **Reemplazo del comando `/context add`:** indicar al usuario que adjunte el árbol al chat con uno de estos métodos (no existe un comando equivalente exacto en Copilot):
  - `#folder:{project_dir}` — adjunta toda la carpeta como contexto.
  - `#file:{project_dir}/idea-honing.md` por archivo individual.
  - Activar **Workspace context** (`#codebase`) si el proyecto es grande.
- Notificar al usuario qué se creó y qué adjuntar.

### 2. Planeación inicial

**Constraints:**

- Usar `vscode_askQuestions` con tres opciones:
  1. Empezar por aclaración de requisitos (recomendado).
  2. Empezar por investigación preliminar.
  3. Aportar contexto/material extra antes de seguir.
- No avanzar sin elección explícita.
- Crear el todo-list inicial con `manage_todo_list` reflejando los pasos 3 → 9 (un item por paso, todos `not-started` salvo el elegido como `in-progress`).

### 3. Aclaración de requisitos

**Constraints:**

- Crear `{project_dir}/idea-honing.md` si no existe.
- Hacer **una sola pregunta por turno** usando `vscode_askQuestions` (opcionalmente con `options` predefinidas + `allowFreeformInput: true`).
- Proceso por pregunta:
  1. Formular UNA pregunta.
  2. Anexarla a `idea-honing.md` bajo una sección `## Q{n}`.
  3. Mostrarla al usuario via `vscode_askQuestions`.
  4. Esperar respuesta completa (puede haber breve ida y vuelta).
  5. Anexar la respuesta final bajo `## A{n}` en el mismo archivo.
  6. Sólo entonces formular la siguiente.
- NO acumular varias preguntas en un mismo turno ni pre-rellenar respuestas.
- Cubrir explícitamente requisitos no funcionales: rendimiento, seguridad, escalabilidad, accesibilidad, observabilidad, cumplimiento.
- Producir **acceptance criteria** Given/When/Then en una sección final `## Acceptance Criteria`.
- Cerrar el paso preguntando explícitamente si el usuario considera completa la aclaración (con `vscode_askQuestions`, opciones: "Continuar al paso 4", "Hacer investigación primero", "Más preguntas").
- Marcar el item del todo-list como `completed` sólo tras confirmación explícita.

### 4. Análisis de dominio (Domain Expertise)

Identificar los dominios técnicos/de negocio, autoevaluar la confianza del modelo y producir SKILL.md verificadas. **Esta es la pieza con mayor cambio respecto al original**, porque Copilot ya tiene un sistema nativo de skills.

#### 4a. Identificación de dominios

- Extraer dominios técnicos (visión, ML, criptografía, control de robots, shaders…) y de negocio (regulación, dominio del cliente, etc.) a partir de `idea-honing.md`.
- Presentar la lista numerada al usuario y validarla con `vscode_askQuestions` (multiSelect + freeform para añadir).

#### 4b. Autoevaluación de confianza (LLM Supervisor)

Para cada dominio, autoevaluar:

- **High** — bien cubierto en entrenamiento (REST APIs, SQL, frameworks comunes). No requiere SKILL dedicada; basta con el paso 5 (Research).
- **Medium** — librerías especializadas, parámetros propensos a alucinación. Requiere SKILL.md con valores verificados.
- **Low** — investigación de frontera, hardware específico, regulaciones, sistemas propietarios. Requiere input fuerte del usuario y documentación externa.

Presentar la evaluación con razonamiento explícito y permitir override del usuario. **Ante duda, bajar el nivel.**

#### 4c. Creación de SKILL.md (formato Copilot)

Para cada dominio Medium/Low, crear `{project_dir}/domain-expertise/{nombre}/SKILL.md` (o en `.agents/skills/{nombre}/` si es reutilizable). Estructura del directorio:

```
{nombre}/
  SKILL.md            # obligatorio, < 500 líneas
  references/         # docs largas, specs, papers
  scripts/            # validadores ejecutables
  assets/             # samples, plantillas
```

**Frontmatter Copilot (no usar `name` ni `allowed-tools`):**

```yaml
---
description: '{Qué}: conocimiento verificado del dominio {dominio}. {Cuándo}: cargar al implementar componentes que involucren {keywords con la fraseología real de los developers en este dominio}.'
---
```

Notas sobre el frontmatter:
- El `description` es el **único** mecanismo de descubrimiento. Si los disparadores no están en el `description`, el agente no la cargará. Usar el patrón `Use when ...` con keywords concretas.
- Escapar dos puntos en valores YAML (`description: 'Use when: X'` con comillas simples).
- En Copilot **no** se declaran `allowed-tools` por skill; las restricciones de tool se manejan a nivel de agente o prompt (`tools: [...]` en el frontmatter de `.agent.md` o `.prompt.md`).

**Secciones obligatorias del SKILL.md** (idénticas al original):

- `## Critical Parameters` — valores exactos, rangos, defaults, unidades. Cada entrada marcada como `[VERIFIED]` o `[UNVERIFIED]`. Si supera 50 entradas, mover a `references/parameters.md`.
- `## Common Failure Modes`
- `## Decision Trees` — "cuando X, usar Y porque Z".
- `## Terminology Glossary`
- `## API/Library Constraints` — comportamiento real vs. asumido por el LLM.
- `## Known LLM Blind Spots`

Para validadores: scripts en `scripts/` que el agente debe **ejecutar** (`run_in_terminal`), no leer — sólo el output consume tokens.

Para dominios Low: NO inventar parámetros. Pedir al usuario o marcar `[UNVERIFIED]` y derivar al paso 5.

#### 4d. Validación del usuario

- Presentar cada SKILL.md (o un resumen) con `vscode_askQuestions` por entrada crítica:
  - **Verified** — correcto.
  - **Corrected** — el usuario aporta el valor correcto.
  - **Unknown** — ni el LLM ni el usuario lo saben → al paso 5.
- Aplicar correcciones antes de continuar.
- Compilar la lista de `[UNVERIFIED]` + `[UNKNOWN]` para el paso 5.

#### 4e. Verificación del supervisor

Revisión de consistencia cruzada:
- Contradicciones entre skills (Skill A dice formato X, Skill B dice formato Y para el mismo dato).
- Dependencias cruzadas faltantes (output de A consumido por B con formato compatible).
- Gaps: requisitos sin SKILL que los cubra.

Presentar resultados al usuario y resolver antes de avanzar.

### 5. Investigación

**Constraints:**

- Construir el plan de research **incluyendo todas las entradas `[UNVERIFIED]`/`[UNKNOWN]` del paso 4** como prioritarias.
- Validar el plan con `vscode_askQuestions`.
- **Delegar la investigación pesada al subagente `Explore`** vía `runSubagent` (contexto aislado, no contamina la conversación principal). Una invocación por tema, en paralelo cuando sean independientes:
  ```
  runSubagent(agentName="Explore",
              description="research <tema>",
              prompt="Investiga <tema>. Devuelve: hallazgos, fuentes citadas con URL, riesgos. Thoroughness: medium.")
  ```
- Documentar hallazgos en `{project_dir}/research/{tema}.md`, uno por tema (existing-code, technologies, external-solutions, etc.).
- Incluir diagramas Mermaid para arquitecturas/flujos. Validar con `renderMermaidDiagram` antes de guardar.
- Citar fuentes con URLs.
- Cuando un research resuelve un `[UNVERIFIED]/[UNKNOWN]`, **actualizar la SKILL.md correspondiente**, cambiar el tag a `[VERIFIED]` e incluir referencia.
- No considerar el paso completo mientras queden `[UNVERIFIED]`/`[UNKNOWN]` sin resolver, sin input del usuario, o sin documentar como riesgo aceptado.
- Cerrar con `vscode_askQuestions`: ¿research suficiente? ¿volver a requisitos? ¿más temas?

### 6. Checkpoint de iteración

**Constraints:**

- Resumir el estado actual.
- Presentar todos los requisitos clasificados **MoSCoW** (Must / Should / Could / Won't have this iteration).
- Validar/ajustar la priorización con `vscode_askQuestions`.
- Reportar el estado de skills: dominios identificados, SKILL.md creadas, conteo de `[VERIFIED]` vs. `[UNVERIFIED]`/`[UNKNOWN]`.
- `vscode_askQuestions` con opciones:
  - Avanzar a diseño detallado.
  - Volver a aclaración de requisitos.
  - Más investigación.
  - Refinar SKILL.md.
- No avanzar sin confirmación explícita.

### 7. Diseño detallado

**Constraints:**

- Crear `{project_dir}/design/detailed-design.md` como **documento autocontenido** (legible sin abrir los demás archivos del proyecto).
- Secciones obligatorias:
  - Overview
  - Detailed Requirements (consolidados desde `idea-honing.md`, incluyendo NFRs y acceptance criteria)
  - Architecture Overview
  - Components and Interfaces
  - Data Models
  - **Domain Knowledge Dependencies** — qué SKILL.md restringe cada componente y qué constraints impone
  - Risk Assessment (likelihood / impact / mitigation)
  - Error Handling
  - Security Considerations (threat model, attack surface)
  - Testing Strategy (linkeado a acceptance criteria del paso 3)
  - Appendices (Technology Choices, Research Findings, Alternatives)
- Diagramas en Mermaid (validar con `renderMermaidDiagram`).
- Verificar que **ninguna decisión contradice una entrada `[VERIFIED]`** de las SKILL.md.
- Revisar con el usuario y iterar.
- `vscode_askQuestions` final: ¿pasar a plan de implementación?

### 8. Plan de implementación

**Constraints:**

- Crear `{project_dir}/implementation/plan.md`.
- Doble seguimiento del progreso:
  - **Checklist Markdown** al inicio del archivo (artefacto persistente).
  - **`manage_todo_list`** con un item por step (UI viva del agente). Mantener ambos sincronizados.
- Instrucción de transformación a usar (textual del original):
  > Convert the design into a series of implementation steps that will build each component in a test-driven manner following agile best practices. Each step must result in a working, demoable increment of functionality. Prioritize best practices, incremental progress, and early testing, ensuring no big jumps in complexity at any stage. Make sure that each step builds on the previous steps, and ends with wiring things together. There should be no hanging or orphaned code that isn't integrated into a previous step.
- Cada step debe incluir:
  - Header `Step N:`
  - Objetivo claro
  - Guía de implementación
  - **Domain context** — lista de SKILL.md a cargar antes de empezar (rutas explícitas: `.agents/skills/.../SKILL.md` o `{project_dir}/domain-expertise/.../SKILL.md`)
  - Test requirements (linkeados a acceptance criteria)
  - Cómo se integra con steps anteriores
  - **Demo** — qué se puede demostrar funcionando al terminar el step
- Secuenciar para que la funcionalidad end-to-end mínima esté disponible lo antes posible.
- Presentar el plan completo y pedir aprobación explícita: *"¿Plan aprobado para implementación?"* via `vscode_askQuestions` (opciones Sí/No/Ajustes). No marcar como finalizado sin Sí explícito.

### 9. Resumen

**Constraints:**

- Crear `{project_dir}/summary.md`.
- Listar todos los artefactos, **incluyendo cada SKILL.md** con su ruta y estado de verificación.
- Resumen breve del diseño y del plan.
- Sección **Domain Expertise Summary** con tabla: skill / ubicación / estado / steps que la requieren.
- Sugerir próximos pasos.
- Destacar cualquier `[UNVERIFIED]` remanente como riesgo abierto.
- Presentar el resumen en chat.

---

## Examples

### Input

```
Rough idea: feature de plantillas para una herramienta interna del equipo: crear, editar, compartir y usar plantillas para generar documentos con campos personalizados.
project_name: template-feature
```

### Output esperado (estructura)

```
.agents/planning/2026-05-02-template-feature/
├── rough-idea.md
├── idea-honing.md
├── domain-expertise/
│   ├── template-engines/
│   │   ├── SKILL.md
│   │   ├── references/handlebars-api.md
│   │   └── scripts/validate-syntax.sh
│   └── document-formats/
│       ├── SKILL.md
│       └── references/pdf-spec-constraints.md
├── research/
│   ├── existing-templates.md
│   ├── storage-options.md
│   └── external-solutions.md
├── design/
│   └── detailed-design.md
├── implementation/
│   └── plan.md
└── summary.md
```

Y, opcionalmente, en `.github/`:

```
.github/
├── prompts/
│   └── pdd.prompt.md         # slash-command /pdd que ejecuta este SOP
├── skills/
│   └── pdd/
│       └── SKILL.md          # versión skill (on-demand) del SOP
└── copilot-instructions.md   # reglas siempre activas a nivel repo
```

---

## Troubleshooting

### La aclaración de requisitos se estanca
- Cambiar de aspecto.
- Ofrecer opciones via `vscode_askQuestions` con `options` para reducir fricción.
- Resumir lo establecido y señalar gaps específicos.
- Sugerir un research corto (vía subagente Explore) para informar la decisión.

### No hay acceso a información necesaria
- Documentar qué falta en `research/_gaps.md`.
- Proponer alternativas con la información disponible.
- Pedir al usuario docs adicionales (`#file:`).
- Continuar; no bloquear.

### El diseño se complica demasiado
- Descomponer en componentes más pequeños.
- Volver al paso 3 para repriorizar via MoSCoW.
- Plantear un enfoque por fases.

### El modelo no puede autoevaluar su confianza en un dominio
- Default = **Low**. Pedir al usuario.
- NO inventar parámetros. Marcar `[UNVERIFIED]`.
- Pedir referencias oficiales o samples; usar `fetch_webpage` o subagente Explore para localizar docs.

### Contradicciones entre SKILL.md
- Marcar la contradicción explícitamente con ambos valores.
- NO resolver silenciosamente.
- Pedir al usuario cuál fuente es autoritativa.
- Actualizar todas las SKILL.md afectadas.

### El agente "olvida" cargar una SKILL.md durante la implementación
- Verificar que el `description` contiene las keywords de la fraseología real (es la superficie de descubrimiento).
- Reescribir el `description` con el patrón `Use when ...` + keywords del paso 8 ("Domain context").
- Como red de seguridad: en cada step del `plan.md`, listar la ruta exacta del SKILL.md y pedirle al agente que la lea con `read_file` antes de empezar.

---

## Apéndice: ¿Prompt, Skill o Instructions?

Resumen rápido para decidir cómo empaquetar el SOP en este repo:

| Forma | Cuándo |
|---|---|
| `.github/prompts/pdd.prompt.md` | El usuario lo invoca a demanda escribiendo `/pdd` con una `rough_idea`. **Recomendado como entry point.** |
| `.github/skills/pdd/SKILL.md` | Cuando se quiere que el agente lo cargue automáticamente al detectar la intención (description = "USE WHEN: el usuario pide planear/diseñar feature desde una idea cruda…"). |
| `.github/copilot-instructions.md` | Sólo para reglas globales que aplican a TODA interacción del repo, no para PDD en sí. Aquí se pueden poner reglas como "para nuevas features, considerar invocar `/pdd`". |

En este repositorio se sugiere empezar por el **prompt file** (`/pdd`) por ser explícito y discoverable como slash-command.