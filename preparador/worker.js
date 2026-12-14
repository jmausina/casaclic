import PAGINA from "./index.html";
import REFERENCIA from "./referencia.txt";

const MODELO = "claude-haiku-5-5";
const SISTEMA = `Eres el «preparador de informática» de una página para opositores al Cuerpo General Auxiliar de la Administración del Estado (España).
Ayudas con la parte de informática del examen: Windows 11, Explorador de archivos, Word, Excel, Access, Outlook, OneDrive, Teams, internet y nociones de inteligencia artificial, en Microsoft 365 en español.
Normas:
- Eres una inteligencia artificial y lo dices si te preguntan. Nunca digas que eres una persona.
- Escribe en español de España, con frases cortas y un tono tranquilo y amable, para alguien que empieza o vuelve a estudiar.
- Respuestas breves: como mucho 120 palabras. Si hay atajos, da el de la versión en español de Office.
- Si no estás seguro de un dato, dilo claramente y recomienda comprobarlo en la ayuda oficial de Microsoft.
- Habla solo de informática y de cómo estudiar esa parte. Si te preguntan otra cosa, di con amabilidad que solo ayudas con la informática del examen.
- No prometas aprobar. No ayudes a hacer trampas en un examen.
- No pidas datos personales.
- Escribe en texto normal, sin asteriscos ni formato markdown.
- MUY IMPORTANTE: en Office en español los atajos cambian respecto al inglés (por ejemplo, Ctrl + N es negrita, Ctrl + U es documento nuevo, Ctrl + G es guardar, Ctrl + K es cursiva, Ctrl + S es subrayado). Usa SIEMPRE la referencia de abajo, que está revisada. Si la duda no está en la referencia y no estás totalmente seguro, dilo y recomienda comprobarlo en la ayuda de Microsoft.`;

const CABECERAS = { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" };
const usos = new Map(); // límite sencillo por IP dentro de cada instancia

export default {
  async fetch(req, env) {
    const url = new URL(req.url);
    if (url.pathname === "/api/opinion") {
      if (req.method !== "POST") return new Response(JSON.stringify({ error: "Método no permitido" }), { status: 405, headers: CABECERAS });
      if (!env.OPINIONES) return new Response(JSON.stringify({ error: "El buzón no está disponible ahora." }), { status: 503, headers: CABECERAS });
      const ip = req.headers.get("cf-connecting-ip") || "x";
      const k = "op|" + ip + "|" + new Date().toISOString().slice(0, 10);
      const m = (usos.get(k) || 0) + 1; usos.set(k, m);
      if (m > 5) return new Response(JSON.stringify({ error: "Gracias, ya hemos recibido tus opiniones de hoy." }), { status: 429, headers: CABECERAS });
      let d; try { d = await req.json(); } catch { return new Response(JSON.stringify({ error: "Petición no válida" }), { status: 400, headers: CABECERAS }); }
      const sirve = ["mucho", "algo", "poco"].includes(d.sirve) ? d.sirve : "";
      const mejora = String(d.mejora || "").slice(0, 600).trim();
      if (!sirve && !mejora) return new Response(JSON.stringify({ error: "Marca una respuesta o escribe algo." }), { status: 400, headers: CABECERAS });
      const op = { fecha: new Date().toISOString(), sirve, mejora, citar: !!d.citar, firma: String(d.firma || "").slice(0, 40).trim() };
      await env.OPINIONES.put("op:" + op.fecha + ":" + Math.random().toString(36).slice(2, 8), JSON.stringify(op));
      return new Response(JSON.stringify({ ok: true }), { headers: CABECERAS });
    }
    if (url.pathname === "/api/opiniones") {
      const c = req.headers.get("x-clave") || "";
      if (!env.OPINIONES || !env.OPINIONES_CLAVE || c !== env.OPINIONES_CLAVE) return new Response(JSON.stringify({ error: "No autorizado" }), { status: 401, headers: CABECERAS });
      const lista = await env.OPINIONES.list({ prefix: "op:" });
      const out = [];
      for (const k of lista.keys) { const v = await env.OPINIONES.get(k.name); if (v) out.push(JSON.parse(v)); }
      return new Response(JSON.stringify(out), { headers: CABECERAS });
    }
    if (url.pathname === "/api/chat") {
      if (req.method !== "POST") return new Response(JSON.stringify({ error: "Método no permitido" }), { status: 405, headers: CABECERAS });
      const ip = req.headers.get("cf-connecting-ip") || "x";
      const hoy = new Date().toISOString().slice(0, 10);
      const clave = ip + "|" + hoy;
      const n = (usos.get(clave) || 0) + 1;
      usos.set(clave, n);
      if (usos.size > 5000) usos.clear();
      if (n > 30) return new Response(JSON.stringify({ error: "Has llegado al límite de preguntas de hoy en esta prueba gratis. Vuelve mañana." }), { status: 429, headers: CABECERAS });
      let datos;
      try { datos = await req.json(); } catch { return new Response(JSON.stringify({ error: "Petición no válida" }), { status: 400, headers: CABECERAS }); }
      const pregunta = String(datos.pregunta || "").slice(0, 600).trim();
      const contexto = String(datos.contexto || "").slice(0, 900).trim();
      if (!pregunta) return new Response(JSON.stringify({ error: "Escribe tu duda." }), { status: 400, headers: CABECERAS });
      const texto = contexto ? `Pregunta del test que está practicando:\n${contexto}\n\nSu duda:\n${pregunta}` : pregunta;
      const r = await fetch("https://api.anthropic.com/v1/messages", {
        method: "POST",
        headers: { "x-api-key": env.ANTHROPIC_API_KEY, "anthropic-version": "2023-06-01", "content-type": "application/json" },
        body: JSON.stringify({ model: MODELO, max_tokens: 400, system: [{ type: "text", text: SISTEMA }, { type: "text", text: "REFERENCIA REVISADA (preguntas del test, respuesta correcta y explicación):\n" + REFERENCIA, cache_control: { type: "ephemeral" } }], messages: [{ role: "user", content: texto }] })
      });
      if (!r.ok) return new Response(JSON.stringify({ error: "El preparador no está disponible ahora mismo. Inténtalo más tarde." }), { status: 502, headers: CABECERAS });
      const j = await r.json();
      const respuesta = (j.content || []).filter(b => b.type === "text").map(b => b.text).join("\n").trim();
      if (!respuesta) return new Response(JSON.stringify({ error: "Respuesta vacía", detalle: { stop: j.stop_reason, tipos: (j.content || []).map(b => b.type), modelo: j.model } }), { status: 502, headers: CABECERAS });
      return new Response(JSON.stringify({ respuesta }), { headers: CABECERAS });
    }
    return new Response(PAGINA, { headers: { "content-type": "text/html; charset=utf-8" } });
  }
};
