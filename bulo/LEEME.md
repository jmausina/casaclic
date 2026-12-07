# Serie «Bulo a bulo» (Ciencia y Porqués) · decidido por Jose Miguel el 07/12/2026

- **3 Shorts a la semana: lunes, miércoles y viernes a las 18:00** (hora de Madrid).
- **Domingo:** Claude prepara los 3 Shorts de la semana (investigación con fuentes, vídeo, textos) y se los manda a Jose Miguel. Él da **un solo «apruebo»** para los tres.
- Con el «apruebo», Claude pone `"aprobado": true` en las 3 fichas de `bulo/cola/`.
- **Robot** `bulo-publicar.yml`: lunes, miércoles y viernes a las 15:07 (y repetición a las 17:37) sube el Short del día programado para las 18:00 y espera a que YouTube lo procese. Nunca sube nada sin aprobar.
- Cupo de YouTube: 1 Short ≈ 1.600 unidades. Esos días hay margen (los domingos no, por el semanal de Chollos).

## Cómo hacer un Short con el kit
1. Carpeta nueva (fuera del repositorio), p. ej. `/tmp/short`. Dentro: `guion.json` = `{"frases": ["...", ...]}` (7 frases, unos 55 s) y `escenas.py` con `scene(i, lt, img, d)` (ver los ejemplos de E = mc² y muro de hielo en el proyecto).
2. Voz: `pip install piper-tts`; descargar `es_ES-sharvard-medium.onnx` y `.onnx.json` de huggingface.co/rhasspy/piper-voices (es/es_ES/sharvard/medium) a `~/voz/`. Luego `S=/tmp/short python3 bulo/kit/voz.py`.
3. Vídeo: `S=/tmp/short python3 bulo/kit/render.py` → `/tmp/short/short.mp4`. Revisar fotogramas (regla 12).
4. Copiar a `bulo/cola/AAAA-MM-DD_nombre.mp4` y crear `bulo/cola/AAAA-MM-DD_nombre.json` con: canal, video, titulo, descripcion (fuentes y créditos en una línea), tags, fecha, `"aprobado": false`, `"subido": null`.

## Voz (decidido por Jose Miguel el 07/12/2026)
- Voz de mujer (Piper es_ES-sharvard-medium, **hablante 1**), a **165 palabras por minuto**, con **0,55 s** de pausa entre frases. Son los valores por defecto del kit (variables HABLANTE, RITMO y PAUSA).
- Duración: con este ritmo los Shorts quedan en **60–70 s**. A Jose Miguel le parece bien («llega al punto de querer dar clic… ahí está la curiosidad»). No recortar para bajar del minuto.

## Temas pedidos por Jose Miguel (usar primero, en este orden)
1. «Los desiertos son restos de árboles gigantes de silicio» (pedido el 07/12/2026). Lo que dice el bulo: bosques de árboles de kilómetros de altura talados; la arena (90 % cuarzo) serían sus «residuos industriales» y los granos angulosos probarían una trituración reciente. Desmontarlo con geología: origen del cuarzo y de la arena, erosión, forma de los granos del desierto (eólicos) y ausencia de fósiles de esos «árboles».
