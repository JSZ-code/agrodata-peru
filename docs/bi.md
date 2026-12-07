# Diseño del tablero (pendiente de implementación en Power BI)
1. Resumen ejecutivo: FOB total (filtrar PN43512BQ), variación YoY, evolución trimestral y participación primarios/manufacturas.
2. Productos: ranking anual de categorías primarias; tendencia y crecimiento YoY; distinguir Resto de un producto.
3. Estacionalidad: matriz trimestre por producto, índice de 1 = promedio; mostrar años completos.
4. Concentración: HHI trimestral de las nueve categorías, composición y nota metodológica.
5. Calidad y linaje: fecha de publicación, rango, estado de pruebas y modo de fuente.

Para el modelo Power BI, usar dimensiones de serie y periodo, relaciones 1:N desde dimensión a hecho. Medidas explícitas por nivel jerárquico; prohibir suma sin filtro. Las exportaciones son millones USD nominales, sin inferir cantidades ni destinos. Formato 16:9, filtros por periodo y categoría, no usar gráficos de doble eje que mezclen unidades.
