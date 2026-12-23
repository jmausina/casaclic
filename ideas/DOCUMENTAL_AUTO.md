# Documental semanal automático (Ciencia y Porqués) · desde el 21/12/2026

Proceso aprobado por Jose Miguel el 21/12/2026. Lo hace cada lunes la tarea programada «Documental del lunes».
Sirve para la serie «Tartaria: verdad contra mito» (ideas/serie_tartaria.md) y, si se pide, para otras series.

## Pasos
0. **No repetir.** Si en `ideas/fichas/pendientes/` ya hay una ficha de «Ciencia y Porqués» con `subir_desde` igual a hoy (la puede dejar la tarea del domingo), NO escribas otra ni cojas otro tema: revisa esa (pasos 4 a 7). Mira también `ideas/fichas/hechas/` por si ya se subió hoy.
1. **Tema.** Coge el primer tema sin «HECHO» de la cola de `ideas/serie_tartaria.md`. Si no queda ninguno, para y avisa.
2. **Datos.** Comprueba cada dato en fuentes serias (universidades, archivos oficiales, museos, Wikipedia con sus fuentes). Nada inventado. Sin nombrar a personas que defienden el mito.
3. **Guion.** Ficha en `ideas/fichas/pendientes/AAAA-MM-DD_cp-<tema>.json` con el mismo formato que `ideas/fichas/hechas/2026-12-21_cp-tartaria-barro-ciudades.json`:
   - 65–75 bloques × 4 frases, gancho de 5 frases → 20–24 min (voz a 165 palabras por minuto).
   - `subir_desde` = mañana (para la prueba), `privacidad` "public", `hora_publicacion` "19:00", `categoria` "27".
   - Fotos de Wikimedia: 2–3 palabras concretas por frase, en inglés, que salgan en el título del archivo (regla 33). Nunca buscar personas (regla 37).
   - **Ninguna foto se repite en todo el documental (regla 47).** Cada frase lleva su propia búsqueda, distinta de las demás, con 2–3 alternativas. Hacen falta unas 280 fotos distintas: si un tema no da para tantas, se acortan esas secciones.
   - Descripción con fuentes (enlaces) y cierre «Imágenes: Wikimedia Commons (créditos abajo). Voz generada por ordenador.» + la línea de suscripción.
   - Termina invitando a comentar. Al final, avance del siguiente tema de la cola (sin prometer días concretos).
4. **Prueba en seco** (`ideas-short.yml`, dry_run=1, forzar=1, solo=<parte del nombre>). El robot:
   - fija en la ficha el nombre de cada foto encontrada (commit «Ideas: Shorts fabricados…»; haz `git pull --rebase` después);
   - marca con «¿CARA?» las fotos con una cara (detector YuNet) y deja `<id>_control.txt` con los problemas.
5. **Revisión.** Descarga el artefacto y mira las hojas `_fotos_N.jpg`. Cambia por otra foto ya buena (`File:` exacto y sin usar en el vídeo) toda foto que no pegue, esté repetida, tenga personas, sea moderna sin sentido o falte. Si hubo cambios, otra prueba en seco (máximo 2 en total).
6. **Subida.** Quita `subir_desde` y haz push **antes de las 15:00**. El robot sube en privado y YouTube lo publica a las 19:00.
   - El robot NO sube si: faltan fotos, hay fotos repetidas, hay una posible cara en una foto sin revisar, la duración se sale de 600–2400 s o la descripción pasa de 5.000 caracteres. Entonces el flujo sale en rojo y hay que arreglarlo.
   - Los créditos van sin repetir y en una línea; si no caben, en una página propia (`creditos/<id>.html`, en jmausina.github.io/casaclic) con el enlace en la descripción.
7. **Después.** Marca el tema «HECHO» con fecha en la cola y en «Hechos» de `serie_tartaria.md`. Nota para el cuaderno en el proyecto Oficina Central. Aviso corto a Jose Miguel. A las 19:10, comprobar en YouTube que se ve publicado (regla 16).

## Prohibido
Gastar dinero, publicar en otro canal, tocar canales en pausa, borrar vídeos.
