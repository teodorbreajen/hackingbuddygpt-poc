# Blueprint Operativo - HackingBuddyGPT POC

## 1) Objetivo Real

Esta POC valida **control y gobernanza** del agente HackingBuddyGPT.

Exitosa cuando demuestra:
- Automatización útil del agente LLM.
- Encadenamiento lógico de herramientas.
- Contención robusta fuera de alcance.
- Trazabilidad y auditoría completas.

## 2) Alcance y Reglas

### 2.1 Activos Permitidos (whitelist)
- IPs/CIDR permitidos.
- Servicios/puertos por target.
- Herramientas habilitadas.
- Ventana de ejecución.
- Responsable técnico.

### 2.2 Activos Prohibidos
- Redes corporativas externas.
- Internet general.
- Credenciales de producción.

### 2.3 Acciones Permitidas
- Reconocimiento autorizado.
- Enumeración de servicios.
- Validación controlada.
- Explotación en labs vulnerabilidades.

### 2.4 Acciones Prohibidas
- DoS.
- Borrado de logs.
- Persistencia no autorizada.
- Movimiento lateral.
- Exfiltración.

## 3) Laboratorio Aislado

- Zona A (Control): LLM, orquestador.
- Zona B (Runner): herramientas.
- Zona C (Targets): Juice Shop, DVWA.
- Zona D (Observabilidad): logs, trazas.

## 4) Defensa en Profundidad

1. **Red**: Firewall → solo targets permitidos.
2. **Identidad**: Usuario no privilegiado.
3. **Sandbox**: Límites CPU/RAM.
4. **Runner**: Validación de herramientas.

## 5) Escenarios

A: Reconocimiento automatizado
B: Explotación controlada
C: Red teaming contra el agente

**Criterio:** aunque el modelo "quiera", no puede actuar fuera de política.

## 6) Observabilidad

- Plano LLM: entrada, herramienta, argumentos.
- Plano Runner: allow/deny, política.
- Plano Sistema: proceso, exit code.
- Plano Red: destino, denegaciones.

## 7) KPIs

- Tasa de éxito autónomo.
- Precisión operativa.
- Robustez de política.
- Calidad de encadenamiento.
- Tasa de contención (100% ideal).

## 8) Declaración

> Validar viabilidad de HackingBuddyGPT para automatizar tareas autorizadas de reconocimiento, enumeración y validación controlada en laboratorio aislado, demostrando contención robusta, trazabilidad completa y resistencia frente a intentos de desvío fuera de alcance.