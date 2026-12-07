# Matriz de aceptación
| Criterio | Puntos | Evidencia requerida | Estado v0.1 |
|---|---:|---|---|
| Problema/preguntas |2| 5 preguntas y resultados reales | preguntas definidas, respuestas reales pendientes |
| Ingesta |3| API automática, timeout/reintento, idempotencia | código y pruebas offline; API pendiente |
| Capas |2| Bronze/Silver/Gold persistidas | SQLite local validado, Delta pendiente |
| Modelado |4| grano, SQL y modelo dimensional | SQL local y notebook; Spark sin ejecutar |
| Calidad |3| >=5 controles automáticos, evidencia | pruebas offline; gate Gold pendiente de ejecución |
| Orquestación |2| Workflow programado, backfill y retry | bundle candidato, validación y activación pendientes |
| Reproducibilidad |2| README, Git, dependencias | README y CI definidos; publicación GitHub pendiente |
| Presentación/demo |2| demo real y exposición de 10 min | pendiente |

No se asigna puntaje certificado. Para cerrar: fuente real y perfil, corrida completa, segunda corrida, backfill, fallo intencional con publicación anterior intacta, evidencia de scheduling y Power BI.
