# AGRO05C — disparo periódico verificado; recuperación del auditor

Expediente AGRO05C_20261206_235339_573426_EVIDENCE.zip (27047 bytes, 20 archivos), SHA-256 cebe4fa05b634e024d47a370bbc21d49f6bd1e0b33836aea4253cb74dee21009. CRC correcto y 19/19 hashes del índice verificados. Disparo programado de prueba: 2026-12-06 23:57 America/Lima. Run 1039230564630009, trigger PERIODIC, resultado SUCCESS, 6/6 tareas y 12/12 controles Gold. Puntero previo 215850691777202; posterior 1039230564630009. El expediente acredita restauración de frecuencia mensual en PAUSED.

## Incidencia y causa
El auditor posterior rechazó el formato Base64 con CRLF de las 12 respuestas SQL. No falló el Workflow. Eliminando únicamente CR y LF y manteniendo decodificación estricta, los 12 hashes de Bronze coinciden. Reconstrucción independiente: 708 valores de 2012-T1 a 2026-T3, cero revisiones frente al Gold previo. Los 708 hashes de linaje esperados cambian porque el rango solicitado ahora es completo, en vez de dos ventanas. No se confunde cambio de payload con revisión económica.

## Recuperación
AGRO05C R2 debe auditar el run existente, sin lanzar un nuevo job, verificar Silver/Gold/BI, cuarentena y puntero, y habilitar frecuencia mensual solo después de todas las validaciones. Seis pruebas locales del auditor corregido pasaron, incluida reproducción con el ZIP real. Pendiente ejecución remota y readback del calendario UNPAUSED. No se certifica aún la reconciliación posterior completa ni la activación mensual.
