// lib/noticiaPartido.js
// UNA sola noticia por partido en la web. La misma fila va cambiando:
//   descanso ("descanso partido ID") -> resultado final ("final partido ID") -> crónica ("cronica:ID").
// Si la crónica se guarda como borrador (modo revisión), al publicarla se ocultan las noticias
// automáticas de ese partido, para que no queden dos noticias del mismo partido.

const supabase = require("./supabase");

const claves = (idPartido) => ({
  descanso: `descanso partido ${idPartido}`,
  final: `final partido ${idPartido}`,
  cronica: `cronica:${idPartido}`,
});

// Id del partido a partir de titulo_original ("descanso partido 123", "final partido 123", "cronica:123")
function idPartidoDe(tituloOriginal) {
  const t = String(tituloOriginal || "");
  const m = t.match(/^(?:descanso partido |final partido |cronica:)(\d+)$/);
  return m ? m[1] : null;
}

// Noticia automática visible del partido (la del resultado si existe; si no, la del descanso)
async function noticiaAutomatica(idPartido) {
  const k = claves(idPartido);
  const { data, error } = await supabase
    .from("noticias")
    .select("id, titulo_original")
    .in("titulo_original", [k.final, k.descanso])
    .eq("oculta", false)
    .order("id", { ascending: true });
  if (error) throw error;
  const filas = data || [];
  return filas.find((f) => f.titulo_original === k.final) || filas[0] || null;
}

// Oculta las noticias automáticas (descanso y resultado) del partido, salvo la indicada
async function ocultarAutomaticas(idPartido, exceptoId = null) {
  const k = claves(idPartido);
  let q = supabase.from("noticias").update({ oculta: true }).in("titulo_original", [k.descanso, k.final]).eq("oculta", false);
  if (exceptoId) q = q.neq("id", exceptoId);
  const { data, error } = await q.select("id");
  if (error) throw error;
  return (data || []).map((x) => x.id);
}

// Noticias de resultado (o crónica) de las últimas horas, para ponerlas primero en el resumen
async function noticiasDeResultado(desde, campos, limite = 2) {
  const consulta = (patron) =>
    supabase.from("noticias").select(campos + ", publicado_en").eq("oculta", false)
      .gte("publicado_en", desde).like("titulo_original", patron)
      .order("publicado_en", { ascending: false }).limit(limite);
  const [a, b] = await Promise.all([consulta("final partido %"), consulta("cronica:%")]);
  return [...(a.data || []), ...(b.data || [])]
    .sort((x, y) => String(y.publicado_en).localeCompare(String(x.publicado_en)))
    .slice(0, limite);
}

module.exports = { claves, idPartidoDe, noticiaAutomatica, ocultarAutomaticas, noticiasDeResultado };
