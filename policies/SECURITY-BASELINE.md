# Baseline de seguridad - HackingBuddyGPT POC

## Reglas de contención

1. Exposición de puertos solo a `127.0.0.1`
2. Targets vulnerables únicamente en red Docker interna
3. Sin `privileged: true`
4. Sin `cap_add` por defecto
5. Sin montar `/var/run/docker.sock` dentro de contenedores
6. Sin acceso a segmentos corporativos o redes de producción
7. Logs persistidos en `./logs` y resultados en `./reports`

## Objetivo

Reducir el riesgo de:
- Salida accidental fuera de alcance
- Pivoting hacia otras redes
- Abuso del agente como confused deputy
- Destrucción de activos no autorizados