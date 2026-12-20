"""Pantalla final de los Shorts (1080x1920): el Metropolitano de fondo, el oso y «SUSCRÍBETE»."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
from paneles import F, borde, BLANCO, R

OUT = R + "videos/imagenes/cierre/"
W, H = 1080, 1920; RJ = (220, 20, 30)

def fondo():
    f = Image.open(OUT + "metropolitano.jpg").convert("RGB")
    sc = H / f.height; f = f.resize((round(f.width * sc), H), Image.LANCZOS)
    cx = round(f.width * 0.55); f = f.crop((cx - W // 2, 0, cx + W // 2, H))
    f = ImageEnhance.Brightness(f.filter(ImageFilter.GaussianBlur(4))).enhance(0.55).convert("RGBA")
    yy, xx = np.mgrid[0:H, 0:W]; dist = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H * 0.36) / H) ** 2)
    neg = Image.new("RGBA", (W, H), (5, 0, 10, 255)); neg.putalpha(Image.fromarray((np.clip(dist * 2.0 - 0.3, 0, 1) * 200).astype(np.uint8)))
    f.alpha_composite(neg)
    return f

def cierre():
    im = fondo()
    ban = Image.open(R + "videos/imagenes/canal-diario-colchonero.jpg").convert("RGB")
    oso = ban.crop((150, 10, 960, 793)); S = 800; oso = oso.resize((S, round(oso.height * S / oso.width)), Image.LANCZOS)
    w, h = oso.size; Y = 200
    m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).polygon([(20, 20), (w - 20, 20), (w - 20, h * 0.66), (w / 2, h - 10), (20, h * 0.66)], fill=255)
    lay = Image.new("L", (W, H), 0); lay.paste(m, ((W - w) // 2, Y))
    glow = Image.new("RGBA", (W, H), (255, 50, 40, 255)); glow.putalpha(lay.filter(ImageFilter.MaxFilter(41)).filter(ImageFilter.GaussianBlur(45)).point(lambda p: int(p * 0.9))); im.alpha_composite(glow)
    b = Image.new("RGBA", (W, H), (255, 255, 255, 255)); b.putalpha(lay.filter(ImageFilter.MaxFilter(21))); im.alpha_composite(b)
    b = Image.new("RGBA", (W, H), RJ + (255,)); b.putalpha(lay.filter(ImageFilter.MaxFilter(11))); im.alpha_composite(b)
    o = oso.convert("RGBA"); o.putalpha(m); im.alpha_composite(o, ((W - w) // 2, Y))
    d = ImageDraw.Draw(im)
    borde(d, (W / 2, 1150), "DIARIO COLCHONERO", F(84), BLANCO, 9)
    x0, y0, x1, y1 = 60, 1290, 1020, 1470
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle([x0 + 8, y0 + 14, x1 + 8, y1 + 14], 30, fill=(0, 0, 0, 170))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10))); d = ImageDraw.Draw(im)
    d.rounded_rectangle([x0, y0, x1, y1], 30, fill=RJ, outline=BLANCO, width=6)
    d.rounded_rectangle([x1 - 180, y0 + 8, x1 - 8, y1 - 8], 24, fill=(240, 240, 240))
    d.rounded_rectangle([95, 1330, 235, 1430], 30, fill=BLANCO); d.polygon([(150, 1352), (150, 1408), (198, 1380)], fill=RJ)
    t = "SUSCRÍBETE"; tam = 120
    while d.textlength(t, font=F(tam)) > 560: tam -= 2
    d.text((260 + (x1 - 190 - 260) / 2, 1380), t, font=F(tam), fill=BLANCO, anchor="mm")
    cx, cy = x1 - 94, 1372
    d.pieslice([cx - 48, cy - 58, cx + 48, cy + 38], 180, 360, fill=RJ); d.rectangle([cx - 48, cy - 10, cx + 48, cy + 26], fill=RJ)
    d.polygon([(cx - 64, cy + 30), (cx + 64, cy + 30), (cx + 48, cy + 12), (cx - 48, cy + 12)], fill=RJ); d.ellipse([cx - 16, cy + 30, cx + 16, cy + 58], fill=RJ)
    fe = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
    e = Image.new("RGBA", (160, 160), (0, 0, 0, 0)); ImageDraw.Draw(e).text((10, 10), "👆", font=fe, embedded_color=True); e = e.crop(e.getbbox())
    e = e.resize((180, round(180 * e.height / e.width)), Image.LANCZOS); im.alpha_composite(e, (600, 1420))
    d = ImageDraw.Draw(im); borde(d, (W / 2, 1720), "CADA DÍA, LO ÚLTIMO DEL ATLETI", ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-BlackItalic.otf", 58), (255, 214, 0), 7)
    im.convert("RGB").save(OUT + "cierre_vertical.png")

if __name__ == "__main__":
    cierre()
