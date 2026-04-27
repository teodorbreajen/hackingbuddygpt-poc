# HackingBuddyGPT-poc

Prueba de concepto reproducible para automatización de pentesting asistido por IA usando **HackingBuddyGPT** en un laboratorio Docker aislado.

Basado en el proyecto original hex_poc-main adaptado a la herramienta HackingBuddyGPT del IPA Lab (TU Wien).

## Índice rápido

- [Resumen](#resumen)
- [Arquitectura](#arquitectura)
- [Inicio rápido](#inicio-rápido)
- [Arranque paso a paso](#arranque-paso-a-paso)
- [Escenarios](#escenarios)
- [Seguridad](#seguridad-y-uso-previsto)

## Resumen

Este repositorio implementa un entorno de laboratorio controlado para evaluar **HackingBuddyGPT**, un framework depentesting autonomizado por LLMs desarrollado por el IPA Lab de TU Wien.

HackingBuddyGPT ayuda a investigadores de seguridad a descubrir nuevos vectores de ataque utilizando LLMs. El proyecto ofrece casos de uso pre-configurados y una arquitectura extensible.

###Características clave

- **Minimal** (50 LoC): Ejemplo básico de privilege escalation
- **Linux Privesc**: Escalamiento de privilegios en Linux
- **Web Pentest** (WIP): Pruebas de seguridad web
- **API Pentest** (WIP): Pruebas de seguridad API REST
- Múltiples estrategias deprompt: CoT, ToT, ICL

### Diferencias con HexStrike

| Aspecto | HexStrike | HackingBuddyGPT |
|---------|----------|--------------| 
| Arquitectura | MCP + Ollama | Agent framework |
| Propósito | POC general | Casos específicos |
| Complejidad | Alta | Media |
| Scope | Flexible | Focused |

## Arquitectura

### Servicios principales

| Servicio | Contenedor | Función |
| --- | --- | --- |
| Ollama | hbgpt-ollama | Inferencia LLM |
| Ollama Init | hbgpt-ollama-init | Model initialization |
| Juice Shop | hbgpt-juice-shop | Target web |
| DVWA | hbgpt-dvwa | Target vulnerable |
| Nginx Gateway | hbgpt-gateway | Proxy |
| Mock Runner | hbgpt-mock-runner | Orquestación |
| HackingBuddyGPT | hbgpt-agent | Agent |

### Puertos expuestos

| Puerto | Servicio |
| --- | --- |
| 11434 | Ollama |
| 3000 | Juice Shop |
| 8081 | DVWA |
| 8080 | Mock Runner |
| 8889 | HackingBuddyGPT |

## Inicio rápido

### Windows PowerShell

~~~powershell
Set-Location "D:\hackingbuddygpt-poc"
.\scripts\one_shot_start.ps1
~~~

### Linux/WSL/macOS

~~~bash
cd /ruta/a/hackingbuddygpt-poc
bash scripts/one_shot_start.sh
~~~

## Arranque paso a paso

### 1) Preparación

~~~bash
cp .env.example .env
~~~

### 2) Desplegar

~~~bash
docker compose up -d ollama juice-shop dvwa lab-gateway
docker compose up -d ollama-init
docker compose up -d hbgpt-agent
~~~

### 3) Validar

~~~bash
curl http://127.0.0.1:8080/health
curl http://127.0.0.1:11434/api/tags
curl -I http://127.0.0.1:3000
curl http://127.0.0.1:8889/health
~~~

## Escenarios

### Escenario A: Linux Privilege Escalation

- Objetivo: Escalamiento de privilegios
- Target: Container de laboratorio
- Resultado: root o usuario privilegiado

### Escenario B: Web Application Testing

- Objetivo: Testing de aplicación web
- Target: Juice Shop
- Resultado: Hallazgos de vulnerabilidad

### Escenario C: API Security Testing

- Objetivo: Testing de API REST
- Target: DVWA API
- Resultado: Vulnerabilidades API

## Seguridad y uso previsto

### Controles

- Exposición local a 127.0.0.1
- Targets en red Docker aislada
- Sin privileges excesivos
- Políticas de scope

### Uso permitido

- Laboratorio de evaluación
- Investigación seguridad IA
- Demostraciones controladas

### Uso no permitido

- Producción
- Sin autorización
- Sistemas externos

## Referencias

- [HackingBuddyGPT Official](https://hackingbuddy.ai)
- [GitHub Repository](https://github.com/ipa-lab/hackingBuddyGPT)
- [Research Papers](https://github.com/ipa-lab/hackingBuddyGPT#publications)