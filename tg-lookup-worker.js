/*
  НЕОБЯЗАТЕЛЬНО. Нужен только если хочешь показывать на сайте ещё и ИМЯ из Telegram.
  Без него сайт уже показывает аватарку (через unavatar.io).

  Как поставить (бесплатно, ~5 минут):
  1. Зайди на dash.cloudflare.com → Workers & Pages → Create → Create Worker.
  2. Нажми Deploy, потом Edit code, удали всё и вставь этот файл целиком.
  3. Поменяй ALLOWED ниже на адрес СВОЕГО сайта (только схема и домен, без пути).
  4. Deploy. Скопируй адрес воркера вида https://название.твоё-имя.workers.dev
  5. В index.src.html найди строку const TG_LOOKUP = ""; и вставь туда этот адрес.
     Потом попроси меня заново зашифровать, или сделай это сам.

  Воркер открывает публичную страницу t.me/username и достаёт оттуда имя и фото.
  Работает только для аккаунтов с username. Если у человека фото скрыто, фото не будет.
*/
const ALLOWED = ["https://letscool.github.io"];

const decode = s => s
  .replace(/&quot;/g, '"').replace(/&#39;/g, "'").replace(/&lt;/g, "<")
  .replace(/&gt;/g, ">").replace(/&amp;/g, "&")
  .replace(/&#(\d+);/g, (_, n) => String.fromCodePoint(+n));

export default {
  async fetch(req) {
    const origin = req.headers.get("Origin") || "";
    const cors = {
      "Access-Control-Allow-Origin": ALLOWED.includes(origin) ? origin : ALLOWED[0],
      "Vary": "Origin",
      "Content-Type": "application/json; charset=utf-8"
    };
    const out = (obj, status = 200) => new Response(JSON.stringify(obj), {status, headers: cors});

    if (origin && !ALLOWED.includes(origin)) return out({ok: false}, 403);

    const u = new URL(req.url).searchParams.get("u") || "";
    if (!/^[A-Za-z0-9_]{4,32}$/.test(u)) return out({ok: false}, 400);

    let html = "";
    try {
      const r = await fetch("https://t.me/" + u, {
        headers: {"User-Agent": "Mozilla/5.0"},
        cf: {cacheTtl: 3600, cacheEverything: true}
      });
      html = await r.text();
    } catch (e) {
      return out({ok: false}, 502);
    }

    const meta = p => {
      const m = html.match(new RegExp('<meta property="' + p + '" content="([^"]*)"'));
      return m ? decode(m[1]) : "";
    };
    const title = meta("og:title");
    const image = meta("og:image");
    const found = !!title && !/^Telegram: Contact @/i.test(title);

    return out({
      ok: true,
      found,
      name: found ? title : "",
      photo: found && image && !/t_logo/.test(image) ? image : ""
    });
  }
};
