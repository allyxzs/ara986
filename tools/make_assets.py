#!/usr/bin/env python3
"""Gera assets/print.png e assets/demo.gif (PIL): mesa de gabinete com
gráficos impressos e carimbo de evidência simulada descendo."""
import os

from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
ASSETS = os.path.join(RAIZ, "assets")


def fonte(tamanho):
    for caminho in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if os.path.exists(caminho):
            return ImageFont.truetype(caminho, tamanho)
    return ImageFont.load_default()


def cena(carimbo_y, alfa):
    img = Image.new("RGB", (960, 600), (74, 53, 32))
    d = ImageDraw.Draw(img, "RGBA")
    for x in range(0, 960, 96):
        d.line([x, 0, x - 30, 600], fill=(95, 64, 40), width=5)
    # papel principal com gráfico de barras antes/depois
    d.rectangle([70, 150, 620, 520], fill=(253, 250, 242))
    d.text((96, 172), "Bolsa Leitura (fictício)", font=fonte(26), fill=(58, 47, 34))
    d.text((96, 208), "antes/depois × controle de brinquedo", font=fonte(17), fill=(122, 106, 82))
    barras = [("trat. antes", 3.2, (168, 154, 125)), ("trat. depois", 5.1, (46, 125, 79)),
              ("contr. antes", 3.4, (203, 191, 160)), ("contr. depois", 3.9, (49, 89, 127))]
    for i, (rotulo, valor, cor) in enumerate(barras):
        x = 120 + i * 122
        topo = 470 - int(valor * 38)
        d.rectangle([x, topo, x + 72, 470], fill=cor)
        d.text((x - 6, 478), rotulo, font=fonte(14), fill=(58, 47, 34))
    d.line([100, 470, 590, 470], fill=(58, 47, 34), width=3)
    # papel lateral
    d.rectangle([660, 250, 900, 500], fill=(246, 236, 215))
    d.text((684, 272), "resumo", font=fonte(22), fill=(58, 47, 34))
    for i, linha in enumerate(["efeito DiD +1,40", "IC95 [+1,00, +1,80]", "R$ 200/beneficiado"]):
        d.text((684, 316 + i * 40), linha, font=fonte(18), fill=(58, 47, 34))
    # xícara
    d.ellipse([660, 70, 756, 166], fill=(253, 250, 242), outline=(203, 191, 160), width=4)
    d.ellipse([682, 92, 734, 144], fill=(74, 44, 20))
    # carimbo circular
    cx, cy, raio = 790, carimbo_y, 86
    d.ellipse([cx - raio, cy - raio, cx + raio, cy + raio],
              outline=(179, 57, 46, alfa), width=6)
    d.ellipse([cx - raio + 14, cy - raio + 14, cx + raio - 14, cy + raio - 14],
              outline=(179, 57, 46, alfa), width=2)
    for i, linha in enumerate(["EVIDÊNCIA", "SIMULADA", "ARA 986"]):
        larg = d.textlength(linha, font=fonte(20))
        d.text((cx - larg / 2, cy - 36 + i * 26), linha, font=fonte(20),
               fill=(179, 57, 46, alfa))
    d.rectangle([36, 26, 600, 108], fill=(253, 250, 242))
    d.text((54, 40), "ARA 986 — Políticas Públicas em Dados", font=fonte(27), fill=(58, 47, 34))
    d.text((54, 76), "mesa de gabinete · SIMULAÇÃO ROTULADA", font=fonte(17), fill=(122, 106, 82))
    return img


def main():
    os.makedirs(ASSETS, exist_ok=True)
    cena(430, 220).save(os.path.join(ASSETS, "print.png"))
    quadros = [cena(y, a) for y, a in
               [(240, 0), (300, 0), (360, 60), (410, 150), (430, 220), (430, 220)]]
    quadros[0].save(os.path.join(ASSETS, "demo.gif"), save_all=True,
                    append_images=quadros[1:], duration=300, loop=0)
    print("assets gerados: print.png, demo.gif")


if __name__ == "__main__":
    main()
