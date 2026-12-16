"""CLI do ARA 986: demo, avaliar, grafico, serve."""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .core import AVISO, avaliar, grafico_svg, resultado_demo
from .server import PORTA_PADRAO, servir


def imprimir_resultado(r: dict) -> None:
    print("ARA 986 — Políticas Públicas em Dados (mesa de gabinete)")
    print(AVISO)
    print(f"\n{r['politica']}")
    if r["custo_por_beneficiado"] is not None:
        print(
            f"custo fictício: R$ {r['custo_total']:,.0f} · beneficiados fictícios: "
            f"{r['beneficiados']} · R$ {r['custo_por_beneficiado']:,.2f} por beneficiado"
        )
    print()
    for ind in r["indicadores"]:
        t, c = ind["tratamento"], ind["controle"]
        print(f"• {ind['nome']} ({ind['unidade']})")
        print(f"    tratamento fictício: {t['antes']} → {t['depois']} (Δ {ind['variacao_tratamento']:+.2f})")
        print(f"    controle de brinquedo: {c['antes']} → {c['depois']} (Δ {ind['variacao_controle']:+.2f})")
        print(
            f"    efeito DiD: {ind['efeito_did']:+.2f} · IC95 [{ind['ic95'][0]:+.2f}, "
            f"{ind['ic95'][1]:+.2f}] · {ind['veredito']}"
        )
    resumo = r["resumo"]
    print(
        f"\nresumo do modelo: {resumo['favoraveis']} favorável(is), "
        f"{resumo['inconclusivos']} inconclusivo(s), {resumo['desfavoraveis']} desfavorável(is)."
    )
    print("carimbo: evidência simulada — incerteza à mostra, causalidade não provada.")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="ara986",
        description=(
            "ARA 986 — Políticas Públicas em Dados (mesa de gabinete). "
            "Avaliação simulada e rotulada: antes/depois, controle de "
            "brinquedo e incerteza. Não avalia política real, sem rede."
        ),
    )
    parser.add_argument("--version", action="version", version=f"ara986 {__version__}")
    sub = parser.add_subparsers(dest="comando")
    sub.add_parser("demo", help="programa fictício Bolsa Leitura (referência 2026-12-16)")
    p_avaliar = sub.add_parser("avaliar", help="avalia indicadores de um arquivo JSON")
    p_avaliar.add_argument("arquivo")
    p_grafico = sub.add_parser("grafico", help="SVG de efeito × IC95 da demo")
    p_grafico.add_argument("arquivo", nargs="?")
    p_serve = sub.add_parser("serve", help=f"mesa web em 127.0.0.1:{PORTA_PADRAO}")
    p_serve.add_argument("--porta", type=int, default=PORTA_PADRAO)

    args = parser.parse_args(argv)
    try:
        if args.comando == "demo":
            imprimir_resultado(resultado_demo())
        elif args.comando == "avaliar":
            with open(args.arquivo, encoding="utf-8") as f:
                imprimir_resultado(avaliar(json.load(f)))
        elif args.comando == "grafico":
            svg = grafico_svg()
            if args.arquivo:
                with open(args.arquivo, "w", encoding="utf-8") as f:
                    f.write(svg)
            else:
                sys.stdout.write(svg)
        elif args.comando == "serve":
            servir(args.porta)
        else:
            parser.print_help()
    except (OSError, ValueError, json.JSONDecodeError) as e:
        print(f"erro: {e}", file=sys.stderr)
        return 1
    return 0
