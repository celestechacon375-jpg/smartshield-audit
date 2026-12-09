<p align="center">
  <img src="assets/logo.webp" alt="SmartShield Audit — emblem of defensive cybersecurity" width="256" height="256" />
</p>

# SmartShield Audit

**Audita. Corrige. Verifica. Antes de producción.**

![Version](https://img.shields.io/badge/version-0.1.0-blue) ![Python](https://img.shields.io/badge/python-3.9%2B-3776AB) ![Local unit tests](https://img.shields.io/badge/local_unit_tests-12%2F12-brightgreen) ![CLI scenarios](https://img.shields.io/badge/CLI_scenarios-3%2F3-brightgreen) ![Status](https://img.shields.io/badge/status-experimental-orange)

> Security review and pre-release remediation for AI coding agents. A local, dependency-free policy gate prevents incomplete reports or unresolved high/critical findings from being treated as ready for release.

SmartShield Audit es una Agent Skill de seguridad defensiva para Claude Code, Codex y otros agentes capaces de leer `SKILL.md` y ejecutar Python. Organiza auditorías, guía correcciones verificables y evalúa informes antes de que un responsable autorice el despliegue. Está inspirada en [OWASP ASVS](https://owasp.org/projects/asvs/), no certificada por OWASP.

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

Consulta el [protocolo de revisión iterativa](references/iterative-review.md). Es una mejora de las instrucciones de la Skill, no un escáner autónomo ni una modificación del motor Python. La eficacia del protocolo en sesiones reales de agentes está pendiente de medición.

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
│   ├── tools.md
│   └── report-template.json
├── scripts/gate.py
├── tests/test_gate.py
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
