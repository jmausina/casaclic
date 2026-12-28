# Buscador de ideas virales (versión propia de Jose Miguel)

## Cómo funciona
> **28/12/2026 (Jose Miguel, MANDA SOBRE LA LÍNEA SIGUIENTE):** vuelven los Shorts de Belleza Ancestral con voz de robot: 2 a la semana, martes y jueves a las 19:00 ("subir_desde" = ese día, "aprobado": true). Temas nuevos y distintos a los ya hechos (mira ideas/fichas/hechas/*_ba-*), sin promesas de salud y siempre con aviso de prueba en la piel. El vídeo largo de Belleza Ancestral con voz de robot SIGUE PARADO.
> **23/12/2026 (Jose Miguel):** Belleza Ancestral ya NO lleva Shorts ni vídeo largo hechos por esta tarea. Sus vídeos se hacen con la voz de Jose Miguel desde el chat (fichas con "voz_propia": true). No escribas fichas de Belleza Ancestral aquí. CasaClic y EAB siguen en pausa en YouTube.

1. **Domingo, 07:10 (Madrid):** el flujo `ideas-buscar.yml` busca en YouTube con los filtros de `ideas/config.json` y guarda `ideas/resultados/AAAA-MM-DD_ideas.{json,csv,md}`. Usa ~1.200 unidades del cupo de CasaClic (el que sobra antes de que se reinicie a las 9:00).
2. **Domingo, 10:37:** tarea programada de Claude. Lee los resultados, los pasa a una hoja de Google, elige **4 ideas** y escribe 4 fichas en `ideas/fichas/pendientes/`: 2 sin fecha (se suben el domingo) y 2 con `"subir_desde": "<fecha del miércoles>"` (el flujo se lanza **todos los días a las 11:20** y sube lo que toque ese día).
   **Objetivo: 4 Shorts a la semana, de 1 minuto cada uno, + 1 vídeo largo a la semana para Belleza Ancestral.**
   La 5.ª ficha es el **vídeo largo** (`"formato": "largo"`, horizontal 1280x720) con `"subir_desde": "<viernes>"`: se sube solo ese día a las 11:20 y se publica a las 19:00.
3. Al subir una ficha, el flujo `ideas-short.yml` fabrica el Short (voz Piper, fotos de Wikimedia, música propia) y lo sube. **Desde el 16/11 se publican solos** (decisión de Jose Miguel): cada ficha lleva `"privacidad": "public"` y `"hora_publicacion": "19:00"` → YouTube lo publica a las 19:00 de ese día (si ya ha pasado, al momento).

## Filtros (config.json)
`idioma`, `pais`, `idioma_estricto`, `periodo_dias`, `visitas_min/max`, `duracion_min/max_seg`, `formato` (todos/cortos/largos), `suscriptores_min/max`, `outlier_min`, `visitas_dia_min`, `interaccion_min_pct`, `rpm_min_usd`, `orden` (outlier/visitas/visitas_dia/interaccion). Cada búsqueda puede llevar sus propios `filtros` y `excluir`.

- **Outlier** = visitas del vídeo ÷ mediana de los últimos vídeos de su canal. ×10 = 10 veces más de lo normal.
- **RPM / ingresos**: estimación orientativa por nicho (AIR Media-Tech 2026, medianas en USD; cortos 3–14 % del largo). Cambio USD→EUR del BCE. Nunca son ingresos reales.

## Reglas para escribir una ficha (Claude)
- Idea propia inspirada en la tendencia. **Nunca copiar** título, guion ni imágenes del vídeo original.
- **Nada de promesas de salud** ni curas («hace crecer el pelo en zonas calvas», «quita el dolor»…). Solo cosas ciertas y prudentes.
- **Duración: 55–65 s** (Jose Miguel quiere vídeos de 1 minuto). Unas 11–13 escenas de 12–15 palabras cada una (~150 palabras en total). Primera escena = gancho fuerte. Última escena la pone el campo `cierre`.
- `imagen`: lista de 2–3 búsquedas en inglés, concretas («sliced banana», «banana slices»).
- Siempre `"privacidad": "public"` y `"hora_publicacion": "19:00"`.
- Descripción con el enlace del producto del canal:
  - CasaClic Oficial → `https://hotm.io/n7G5jK`
  - Belleza Ancestral → `https://go.hotmart.com/M108343227O`
- Canales con token en GitHub: «CasaClic Oficial» (`YT_REFRESH_TOKEN`), «Chollos de Belleza» (`YT_CHOLLOS_REFRESH_TOKEN`). «Belleza Ancestral» (`YT_BELLEZA_REFRESH_TOKEN`, puesto el 16/11). Reparto semanal: 2 Shorts para Belleza Ancestral y 2 para CasaClic Oficial (uno de cada el domingo y uno de cada el miércoles).
- Ejemplo de ficha: `ideas/fichas/hechas/2026-11-16_helado-platano-v2.json` (o `pendientes/` si aún no se ha subido).

## Vídeo largo semanal (Belleza Ancestral)
- Tema: la mejor idea de «Belleza natural» que dé para 8–10 minutos (puede juntar varias ideas de la semana). Mismo estilo del canal: belleza ancestral de distintas culturas, tono tranquilo, datos ciertos, sin promesas de salud.
- **8–10 minutos**: unas 1.100–1.300 palabras. En vez de `escenas`, usa `secciones`: 25–35 secciones de 3–4 frases (máx. ~18 palabras por frase), cada una con su `rotulo` y su `imagen` (lista de 2–3 búsquedas en inglés muy concretas: «rice water bowl», «rhassoul clay powder»).
- La descripción empieza SIEMPRE por: `📖 Recetario de Belleza Ancestral (40 recetas): https://go.hotmart.com/M108343227O`
- Campos: `"canal": "Belleza Ancestral"`, `"formato": "largo"`, `"privacidad": "public"`, `"hora_publicacion": "19:00"`, `"subir_desde": "<viernes AAAA-MM-DD>"`, `"categoria": "26"`.
- Ejemplo mínimo de la forma: `{"secciones": [{"rotulo": "Japón: el agua de arroz", "imagen": ["rice water bowl", "rice grains"], "frases": ["…", "…", "…"]}], "cierre": "…"}`

## Canal «Ciencia y Porqués» (educación, desde el 16/11)
- Canal UCkRqpRmYjLu9bPtxaKTqHBg (@cienciayporques), cuenta de Google «Jose Miguel Ausina Juan». Secreto `YT_CIENCIA_REFRESH_TOKEN`.
- Ideas: búsqueda «Educación y ciencia (inglés)» de config.json: vídeos en inglés, ≥300.000 visitas en 12 meses, 20–40 min.
- **Regla de oro:** del vídeo en inglés solo se coge el TEMA. El guion se escribe desde cero en español, con estructura propia y datos comprobados. Nunca traducir su guion, ni usar sus imágenes, audio o título traducido literalmente.
- **2 vídeos largos a la semana (decisión de Jose Miguel: desde el 14/12, lunes y jueves; antes, martes y jueves)**, **20–30 min** cada uno (unas 2.900–4.300 palabras, 80–110 secciones de 3–4 frases), `"formato": "largo"`, `"canal": "Ciencia y Porqués"`, `"categoria": "27"` (Educación), público a las 19:00, `"subir_desde"`: el lunes y el jueves de la semana siguiente. En la descripción: «documentales nuevos los lunes y jueves».
- **Lunes = Tartaria, y NO lo hace esta tarea (decisión de Jose Miguel, 23/12/2026).** El documental del lunes (serie Tartaria) lo prepara solo la tarea «Documental del lunes (Tartaria)», siguiendo `ideas/DOCUMENTAL_AUTO.md`. Aquí el domingo solo se escribe la ficha del **jueves**. No escribas ninguna ficha de Tartaria ni con `subir_desde` en lunes.
- **Ninguna foto se repite en un documental (regla 47, 23/12/2026)**: cada frase con su propia búsqueda; el robot no sube si hay repetidas. Después del gancho va sola la cabecera de la serie.
- **Estilo documental (obligatorio desde el 29/11):** `"estilo": "documental"`. Jose Miguel quiere que parezca un documental bien narrado: **una foto por frase**, a pantalla completa, con movimiento suave y fundidos; subtítulo pequeño abajo y rótulo de capítulo.
  - Cada frase es un objeto: `{"texto": "…", "imagen": ["q1", "q2", "q3"]}`. Las búsquedas muestran **exactamente lo que dice esa frase** (el objeto, el lugar o el hecho), en inglés, 2–4 palabras concretas, pensadas como títulos reales de Wikimedia Commons (el robot exige que todas las palabras de 3+ letras salgan en el título). Frases seguidas → fotos distintas. Nada de retratos de personas reales ni marcas.
  - `"gancho"`: 4–5 frases al principio (25–30 s) con lo más llamativo del vídeo y una pregunta para que la gente se quede. Solo datos que ya están en el guion.
  - `"evitar"`: lista de títulos de Wikimedia (`"File:…"`) que no se deben usar (fotos que no pegan, vistas en la revisión).
  - **Revisión antes de subir:** prueba en seco (`dry_run=1`, `forzar=1`, `solo=<nombre>`). El artefacto trae la «hoja de fotos» (`*_fotos_N.jpg`, todas las fotos numeradas). Las que no pegan se cambian (búsqueda nueva o `evitar`) y se repite. Solo entonces se deja la ficha con su fecha.
- Descripción: resumen propio + «Imágenes: Wikimedia Commons (créditos abajo). Voz generada por ordenador.» Sin enlaces de venta por ahora.
- Nada de temas de salud con consejos médicos ni de inversión con recomendaciones.

## Cupo de YouTube (10.000 unidades/día, proyecto CasaClic)
Cada subida gasta ~1.600. Máximo **2 Shorts nuevos por día** (por eso se reparten: 2 el domingo y 2 el miércoles) desde aquí para no dejar sin cupo a los robots de CasaClic y Chollos.
