<p align="center">
  <img src="assets/logo.webp" alt="SmartShield Audit — emblem of defensive cybersecurity" width="256" height="256" />
</p>

# SmartShield Audit

**Audita. Corrige. Verifica. Antes de producción.**

![Version](https://img.shields.io/badge/version-0.3.1-blue) ![Python](https://img.shields.io/badge/python-3.9%2B-3776AB) ![Local unit tests](https://img.shields.io/badge/local_unit_tests-24%2F24-brightgreen) ![CLI scenarios](https://img.shields.io/badge/CLI_scenarios-3%2F3-brightgreen) ![Status](https://img.shields.io/badge/status-experimental-orange)

> Security review and pre-release remediation for AI coding agents. A local, dependency-free policy gate prevents incomplete reports or unresolved high/critical findings from being treated as ready for release.

SmartShield Audit es una Agent Skill de seguridad defensiva para Claude Code, Codex y otros agentes capaces de leer `SKILL.md` y ejecutar Python. Organiza auditorías, guía correcciones verificables y evalúa informes antes de que un responsable autorice el despliegue. Está inspirada en [OWASP ASVS](https://owasp.org/projects/asvs/), no certificada por OWASP.

## Novedades v0.3.1 — Detección e instalación asistida de POSO

Al invocar SmartShield por primera vez, Claude comprueba si TokenProxy ya está disponible. Si existe y funciona, lo reutiliza; si falta, propone descargar [POSO](https://github.com/juanmanuel767/poso), compilar únicamente TokenProxy desde una revisión fijada y registrar el MCP tras tu autorización. Si está desconectado, diagnostica antes de reinstalar. Si no autorizas la instalación o falla, conserva el modo nativo.

```mermaid
flowchart TD
    S[Invocar SmartShield] --> T{TokenProxy disponible}
    T -->|Sí| R[Reutilizar]
    T -->|No| D[Diagnosticar]
    D --> M{Falta realmente}
    M -->|No| F[Reparación autorizada o modo nativo]
    M -->|Sí| A{Autorizar instalación}
    A -->|Sí| P[POSO: revisión fijada y build]
    P --> V[Registrar MCP y verificar]
    A -->|No| N[Modo nativo]
    V -->|Conectado| R
    V -->|Fallo| N
```

Tras instalar los archivos de la Skill, escribe `/smartshield-audit` en Claude Code; también puedes pedir «Configura SmartShield y TokenProxy, solo instalación». No necesitas descargar POSO manualmente si Claude dispone de terminal y autorizas la operación. Node.js 22.5+ y npm son requisitos de TokenProxy. No instala los hooks globales de POSO ni OpenCode automáticamente; esas acciones requieren aprobación separada.

[Protocolo de instalación y escenarios de aceptación](references/setup-tokenproxy.md). Esta actualización añade instrucciones de arranque, no un instalador que se ejecute al copiar archivos. La instalación real en Claude Code sigue pendiente de validación.

## Novedades v0.3 — Claude + TokenProxy

Claude dirige la revisión, tres perfiles especializados revisan código en paralelo limitado y un cuarto verifica de forma separada. El motor Node.js distribuye controles, limita el plan de llamadas, deduplica IDs y marca cobertura incompleta. Los perfiles son subagentes nativos instalables de Claude Code; el motor no lanza procesos por sí solo. TokenProxy de [POSO](https://github.com/juanmanuel767/poso/tree/main/tokenproxy) es opcional para compactar contexto y delegar correcciones acotadas a OpenCode, siempre en un entorno separado autorizado.

```mermaid
flowchart TD
    C[Claude supervisor] --> P[Plan determinista]
    P --> A[Accesos]
    P --> D[Datos]
    P --> I[Plataforma]
    A --> C
    D --> C
    I --> C
    C --> T[TokenProxy / OpenCode opcional]
    T --> C
    C --> V[Verificador independiente]
    V --> G[Evidence Gate y revisión humana]
```

Instalación adicional desde la raíz de este repositorio (revisa primero los archivos, no sobrescribas perfiles personalizados):

```bash
mkdir -p ~/.claude/agents
cp -n agents/smartshield-*.md ~/.claude/agents/
node scripts/orchestrator.mjs plan
node --test tests/test_orchestrator.mjs
```

Después de instalar/actualizar la Skill, pide a Claude: «Usa smartshield-audit con el protocolo multiagente. Ejecuta los subagentes de solo lectura del plan; usa TokenProxy si está disponible y autorizado; verifica evidencias actuales y no despliegues». Si Claude no encuentra los perfiles, reinicia la sesión.

**16/16 comprobaciones deterministas ejecutadas** sobre las funciones del planificador; [evidencia](docs/test-results-v0.3.md). Los 24 tests Python de v0.2 permanecen sin cambios. Las ejecuciones reales de Claude/OpenCode y el ahorro de tokens todavía no han sido medidos. Node 22+ es necesario para el planificador; no requiere paquetes npm. Consulta [flujo multiagente](references/multi-agent.md) e [integración TokenProxy](references/tokenproxy.md).

## Novedades v0.2 — Evidence Gate

El nuevo filtro `scripts/review_gate.py` conserva la política original y añade validaciones obligatorias para revisiones de preproducción: identidad de la revisión de código, cobertura vigente, presupuesto de rondas, dos revisiones finales con identificadores y métodos distintos, regresión aprobada y verificación separada de correcciones. Los informes sin esos metadatos devuelven `INCOMPLETE`. Un riesgo grave pendiente sigue devolviendo `BLOCK`.

**Evidencia local:** 24/24 pruebas unitarias aprobadas (12 originales + 12 nuevas). La plantilla vacía también devuelve código 2 con el nuevo filtro. [Resultados v0.2](docs/test-results-v0.2.md). El filtro valida declaraciones estructuradas, no la autenticidad de las evidencias, la independencia real de los revisores ni la seguridad del software.

La auditoría incremental es un procedimiento de reutilización prudente de evidencias, no un analizador de cambios automático. Todavía no hay ejecución multiagente autónoma ni ahorro de tokens medido.

## Índice

- [Ventajas](#ventajas)
- [Cómo funciona](#cómo-funciona)
- [Auditoría adversarial iterativa](#auditoría-adversarial-iterativa)
- [Cobertura](#cobertura)
- [Instalación](#instalación)
- [Filtro de producción](#filtro-de-producción)
- [Pruebas y evidencias](#pruebas-y-evidencias)
- [Herramientas externas](#herramientas-externas)
- [Arquitectura](#arquitectura)
- [Limitaciones](#limitaciones)

## Ventajas

| Auditoría sin procedimiento fijo | Con SmartShield Audit |
| --- | --- |
| El agente decide qué revisar en cada sesión. | Lista de controles reutilizable y cobertura explícita. |
| Un hallazgo puede quedar marcado como corregido sin verificación. | Exige evidencia de verificación para correcciones y falsos positivos. |
| Una revisión parcial puede confundirse con éxito. | El filtro devuelve `INCOMPLETE` si falta cobertura o evidencia. |
| Los riesgos altos pueden perderse en un informe largo. | Devuelve `BLOCK` ante riesgos altos/críticos no resueltos. |
| Instrucciones repetidas y salida extensa. | Referencias modulares y salida JSON breve; ahorro de tokens aún no medido. |

El motor local usa únicamente la biblioteca estándar de Python. No necesita una clave API propia ni servicios de pago. El agente anfitrión y las herramientas externas pueden tener sus propios límites y costes.

## Cómo funciona

```mermaid
flowchart TD
    A[Definir alcance autorizado] --> B[Auditar código y configuración]
    B --> C[Confirmar y priorizar hallazgos]
    C --> D[Aplicar correcciones revisables]
    D --> E[Repetir pruebas y análisis]
    E --> F[Completar informe JSON]
    F --> G{Filtro local}
    G -->|1 BLOCK| H[Resolver riesgos graves]
    G -->|2 INCOMPLETE| I[Completar evidencia]
    H --> E
    I --> E
    G -->|0 POLICY_PASS| J[Revisión humana antes de desplegar]
```

El agente realiza la auditoría y las correcciones en un entorno autorizado. `gate.py` valida la estructura y la política del informe; no escanea el código por sí solo.

## Auditoría adversarial iterativa

Modo de revisión defensiva inspirado en la mentalidad de un auditor experimentado: cuestiona supuestos, revisa límites de confianza, comprueba la lógica de negocio y no confunde un escaneo limpio con seguridad.

El agente sigue rondas de inventario, revisión, corrección y verificación independiente. Por defecto realiza hasta cinco rondas; para cerrar por convergencia requiere dos rondas sustantivas consecutivas sin nuevos hallazgos confirmados, cobertura acreditada, pruebas relevantes aprobadas y ningún riesgo alto/crítico ni sospecha pendiente. Si agota el presupuesto, declara la revisión incompleta o bloqueada según corresponda. Solo actúa sobre proyectos autorizados y pruebas aisladas aprobadas.

Consulta el [protocolo de revisión iterativa](references/iterative-review.md). Es una mejora de las instrucciones de la Skill, no un escáner autónomo ni una modificación del motor Python. La eficacia del protocolo en sesiones reales de agentes está pendiente de medición. Desde v0.2, el nuevo filtro comprueba los metadatos de las rondas.

## Cobertura

| Área | Qué debe revisarse |
| --- | --- |
| Autenticación | Contraseñas, sesiones, recuperación y tokens |
| Autorización | Roles, permisos, propiedad y aislamiento entre usuarios |
| Entradas | Validación, SQLi, XSS, CSRF y archivos según aplique |
| Secretos | Credenciales expuestas y registros sensibles |
| Dependencias | Avisos de vulnerabilidades y actualizaciones verificadas |
| Configuración | TLS, CORS, depuración, permisos e infraestructura |
| Privacidad | Minimización, almacenamiento y retención de datos |
| Lógica de negocio | Integridad de precios, saldos y transacciones |
| Regresión | Pruebas de seguridad, errores y funcionamiento normal |

Aplicable como guía para web, móvil, API, escritorio y servicios. Los controles específicos de cada plataforma se seleccionan según el alcance; no implica soporte automático para todos los frameworks.

## Instalación

```bash
git clone https://github.com/celestechacon375-jpg/smartshield-audit.git
```

Requisitos: agente compatible con Agent Skills, acceso autorizado al proyecto y Python 3.9+ para el filtro.

Desde la carpeta que contiene `smartshield-audit/` (Linux/macOS):

```bash
mkdir -p ~/.claude/skills
cp -r smartshield-audit ~/.claude/skills/
# Para Codex:
mkdir -p ~/.agents/skills
cp -r smartshield-audit ~/.agents/skills/
```

En el agente, desde el proyecto autorizado:

> Utiliza smartshield-audit para auditar y corregir vulnerabilidades antes de producción. No despliegues. Conserva la funcionalidad existente, ejecuta las pruebas y entrega un informe con evidencias y riesgos pendientes. No reveles secretos ni escanees sistemas externos sin autorización.

## Filtro de producción

**Para preproducción usa el filtro v0.2:** prepara el informe con `references/report-template.json`, registra las rondas y revisiones según [el esquema](references/evidence-gate.md), y suministra el identificador de la revisión desde una fuente confiable, no desde el informe.

```bash
python3 scripts/review_gate.py /ruta/privada/report.json --revision <commit-o-snapshot>
```

El filtro original se conserva para comprobaciones de estructura y compatibilidad; no debe usarse por sí solo para aprobar una revisión iterativa.


Copia `references/report-template.json` a una ubicación privada y rellénala con evidencias reales. Cada área requiere `verified` o `not_applicable` y evidencia/justificación no vacía. Cada hallazgo requiere `id`, `severity`, `status` y `evidence`. `verified_fixed` y `false_positive` requieren `verification`; `accepted_risk` requiere `approved_by` y `reason`. Los riesgos altos/críticos aceptados continúan bloqueados. Las sospechas pendientes no pasan; los hallazgos abiertos medios o inferiores deben comunicarse al responsable, aunque no bloqueen por defecto.

```bash
python3 scripts/gate.py /ruta/privada/report.json
```

| Código | Resultado | Acción |
| --- | --- | --- |
| 0 | `POLICY_PASS` | Solicitar revisión humana; no significa seguridad certificada. |
| 1 | `BLOCK` | Resolver riesgos altos/críticos. |
| 2 | `INCOMPLETE` | Completar cobertura y evidencia o corregir el informe. |

## Pruebas y evidencias

Los resultados siguientes corresponden a v0.1. Para v0.2 se añadieron 12 pruebas de metadatos y convergencia, sin modificar las 12 originales; [ver evidencia](docs/test-results-v0.2.md).

[![CI](https://github.com/celestechacon375-jpg/smartshield-audit/actions/workflows/tests.yml/badge.svg)](https://github.com/celestechacon375-jpg/smartshield-audit/actions/workflows/tests.yml)

Ejecutadas localmente con Python 3.13.5: **12/12 pruebas unitarias y 3/3 escenarios CLI aprobados.** Las pruebas usan informes sintéticos, no aplicaciones reales.

| Prueba | Resultado esperado | Resultado local |
| --- | --- | --- |
| Informe completo | `POLICY_PASS` | PASS |
| Riesgo alto abierto | `BLOCK` | PASS |
| Riesgo crítico abierto | `BLOCK` | PASS |
| Área omitida | `INCOMPLETE` | PASS |
| Control no ejecutado | `INCOMPLETE` | PASS |
| Corrección verificada | `POLICY_PASS` | PASS |
| Corrección grave sin verificar | `BLOCK` | PASS |
| Aceptación de riesgo alto | `BLOCK` | PASS |
| Sospecha de nivel medio | `INCOMPLETE` | PASS |
| ID duplicado | `INCOMPLETE` | PASS |
| Evidencia sensible no impresa | Sin texto sensible en salida | PASS |
| Falso positivo verificado | `POLICY_PASS` | PASS |

### Demostración del filtro

| Escenario sintético | Código esperado | Código obtenido |
| --- | ---: | ---: |
| Plantilla sin auditoría | 2 | 2 |
| Hallazgo crítico abierto | 1 | 1 |
| Hallazgo crítico corregido y verificado | 0 | 0 |

Evidencia completa: [registro de pruebas](docs/test-results.txt) · [salida de la CLI](docs/gate-demo.txt).

Reproducir:

```bash
python3 -m unittest discover -s tests -v
python3 scripts/gate.py references/report-template.json
# Debe finalizar con código 2: INCOMPLETE.
```

Se incluye un [workflow de GitHub Actions](.github/workflows/tests.yml) para ejecutar las pruebas con Python 3.9, 3.11 y 3.13 en cada push o pull request. Su ejecución remota está pendiente; no se presenta como aprobada hasta disponer de resultados de GitHub.

## Herramientas externas

| Herramienta | Objetivo |
| --- | --- |
| [Gitleaks](https://github.com/gitleaks/gitleaks) | Secretos expuestos |
| [Trivy](https://trivy.dev/) | Dependencias y configuraciones |
| [Semgrep CE](https://semgrep.dev/docs/) | Análisis estático mediante reglas |
| [OWASP ZAP](https://www.zaproxy.org/) | Pruebas web autorizadas en entorno aislado |

Son opcionales, requieren instalación y reglas adecuadas y no se ejecutaron en este experimento. Consulta [tools.md](references/tools.md). La Skill no debe instalar herramientas, abrir servicios, escanear sistemas externos ni transmitir código sin autorización. No se incluyen importadores automáticos de informes.

## Arquitectura

```text
smartshield-audit/
├── SKILL.md
├── README.md
├── references/
│   ├── audit.md
│   ├── iterative-review.md
│   ├── evidence-gate.md
│   ├── tools.md
│   └── report-template.json
├── scripts/gate.py
├── scripts/review_gate.py
├── tests/test_gate.py
├── tests/test_review_gate.py
├── docs/
│   ├── test-results.txt
│   └── gate-demo.txt
└── .github/workflows/tests.yml
```

## Limitaciones

- El filtro comprueba la estructura y política del informe, no la autenticidad de sus evidencias ni la identidad del aprobador.
- No detecta ni corrige vulnerabilidades por sí solo; depende del agente, los escáneres y una revisión humana.
- No se ha comparado la cobertura sobre una aplicación real ni el consumo efectivo de tokens.
- La auditoría no garantiza que el software esté libre de vulnerabilidades. No autoriza automáticamente un despliegue.
- La licencia de distribución está pendiente de decisión del titular.

Próximos experimentos: importar hallazgos de escáneres, verificar reparaciones en aplicaciones de prueba y comparar cobertura y consumo de agentes con/sin la Skill.

Referencias: [Agent Skills](https://agentskills.io/specification), [OWASP ASVS](https://owasp.org/projects/asvs/), [OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/).

## Referencia de investigación v0.2

Diseño independiente informado por [la publicación de Cloudflare del 9 de diciembre de 2026](https://blog.cloudflare.com/new-security-audit-skill/) sobre control de cobertura, verificación independiente y auditoría incremental. No se incorpora su código ni se afirma equivalencia de cobertura.
