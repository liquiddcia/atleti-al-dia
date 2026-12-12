// api/limpiar.js
// Busca noticias repetidas sobre el mismo tema y las oculta (no las borra).
// También junta las noticias de un mismo partido (descanso, resultado y crónica): deja solo una.
// Por defecto SOLO MUESTRA lo que ocultaría (prueba en seco). Para ocultarlas de verdad:
//   /api/limpiar?aplicar=1
// Opcional: /api/limpiar?max=400  (cuántas noticias recientes revisar, por defecto 300)
// Opcional: &excluir=339,300  (ids que NO quieres ocultar aunque salgan como repetidas)
// Se llama con la cabecera Authorization: Bearer CRON_SECRET (por ejemplo desde cron-job.org).
// De cada grupo de noticias repetidas se queda la más antigua (la que ya se envió a Telegram,
// así sus enlaces compartidos siguen funcionando). Las demás se marcan como ocultas.

const supabase = require("../lib/supabase");
const { idPartidoDe } = require("../lib/noticiaPartido");

const PALABRAS_VACIAS = new Set([
  "para", "pero", "como", "tras", "ante", "sobre", "entre", "desde", "hasta", "este", "esta", "esto",
  "estos", "estas", "sus", "con", "sin", "por", "los", "las", "del", "una", "uno", "unos", "unas",
  "que", "más", "mas", "muy", "ser", "han", "hay", "dos", "tres", "ver", "así", "asi", "ya",
  "atlético", "atletico", "madrid", "atleti", "club", "colchonero", "colchoneros", "rojiblanco",
  "rojiblancos", "equipo", "partido", "liga", "noticia", "última", "ultima", "hora", "oficial",
]);

function palabrasClave(texto) {
  const limpio = String(texto || "")
    .toLowerCase()
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/[^a-z0-9ñ\s]/g, " ");
  const vacias = new Set([...PALABRAS_VACIAS].map((p) => p.normalize("NFD").replace(/[\u0300-\u036f]/g, "")));
  return new Set(limpio.split(/\s+/).filter((w) => w.length > 3 && !vacias.has(w)));
}

// Mismo criterio que el filtro de api/actualizar.js: al menos 3 palabras clave en común
// y que sean el 60 % o más del titular más corto.
// Palabras que cambian el sentido: si una noticia las tiene y la otra no, no son la misma
// (por ejemplo "Jugadora" frente a "Jugador", o el derbi de filiales frente al del primer equipo).
const DISTINTIVAS = ["jugadora", "filial", "filiales", "castilla", "juvenil", "cadete"];

function sonParecidos(a, b) {
  const A = palabrasClave(a);
  const B = palabrasClave(b);
  if (!A.size || !B.size) return false;
  for (const w of DISTINTIVAS) {
    if (A.has(w) !== B.has(w)) return false;
  }
  let comunes = 0;
  A.forEach((w) => { if (B.has(w)) comunes++; });
  return comunes >= 3 && comunes / Math.min(A.size, B.size) >= 0.6;
}

module.exports = async function handler(req, res) {
  if (req.headers.authorization !== `Bearer ${process.env.CRON_SECRET}`) {
    return res.status(401).json({ error: "No autorizado" });
  }

  try {
    const aplicar = req.query && req.query.aplicar === "1";
    const max = Math.min(parseInt(req.query && req.query.max, 10) || 300, 1000);
    const excluir = new Set(
      String((req.query && req.query.excluir) || "")
        .split(",")
        .map((x) => parseInt(x, 10))
        .filter((x) => !isNaN(x))
    );

    const { data, error } = await supabase
      .from("noticias")
      .select("id, titular, likes, categoria, titulo_original")
      .eq("oculta", false)
      .order("id", { ascending: false })
      .limit(max);
    if (error) throw error;

    // De la más antigua a la más reciente: la primera de cada tema es la que se queda
    const noticias = (data || []).slice().sort((a, b) => a.id - b.id);
    const grupos = []; // { conservar: noticia, repetidas: [noticia] }

    // Noticias del mismo partido (descanso, resultado, crónica): solo se queda una.
    // Prioridad: la crónica; si no hay, la del resultado; si no, la del descanso.
    const prioridad = (t) => (t.startsWith("cronica:") ? 0 : t.startsWith("final partido") ? 1 : 2);
    const porPartido = new Map();
    for (const n of noticias) {
      const idp = idPartidoDe(n.titulo_original);
      if (!idp || excluir.has(n.id)) continue;
      if (!porPartido.has(idp)) porPartido.set(idp, []);
      porPartido.get(idp).push(n);
    }
    const yaAgrupadas = new Set();
    for (const filas of porPartido.values()) {
      if (filas.length < 2) continue;
      filas.sort((a, b) => prioridad(a.titulo_original) - prioridad(b.titulo_original) || a.id - b.id);
      grupos.push({ conservar: filas[0], repetidas: filas.slice(1) });
      filas.forEach((f) => yaAgrupadas.add(f.id));
    }

    for (const n of noticias) {
      if (yaAgrupadas.has(n.id)) continue;
      const grupo = excluir.has(n.id)
        ? null
        : grupos.find((g) => g.conservar.categoria === n.categoria && sonParecidos(g.conservar.titular, n.titular));
      if (grupo) {
        grupo.repetidas.push(n);
      } else {
        grupos.push({ conservar: n, repetidas: [] });
      }
    }

    const conRepetidas = grupos.filter((g) => g.repetidas.length > 0);
    const idsAOcultar = conRepetidas.flatMap((g) => g.repetidas.map((x) => x.id));

    if (aplicar && idsAOcultar.length > 0) {
      const { error: errorUpdate } = await supabase
        .from("noticias")
        .update({ oculta: true })
        .in("id", idsAOcultar);
      if (errorUpdate) throw errorUpdate;
    }

    return res.status(200).json({
      ok: true,
      modo: aplicar ? "APLICADO: noticias ocultadas" : "PRUEBA EN SECO: no se ha ocultado nada (añade ?aplicar=1)",
      revisadas: noticias.length,
      gruposConRepetidas: conRepetidas.length,
      ocultadas: idsAOcultar.length,
      ids: idsAOcultar.sort((a, b) => a - b),
      detalle: conRepetidas.map((g) => ({
        conservo: `${g.conservar.id} · ${g.conservar.titular}`,
        oculto: g.repetidas.map((x) => `${x.id} · ${x.titular}`),
      })),
    });
  } catch (error) {
    console.error(error);
    return res.status(500).json({ error: error.message });
  }
};
