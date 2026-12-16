"""ARA 986 — Políticas Públicas em Dados (mesa de gabinete).

Núcleo: avaliação simulada e rotulada de uma política fictícia pelo
método de diferenças em diferenças (antes/depois × tratamento/controle
de brinquedo), com incerteza aproximada (erro-padrão a partir de n e
desvio fictícios) e custo por unidade de efeito.

SIMULAÇÃO ROTULADA: indicadores, grupos e números são inventados para
estudo. Não avalia política real, não prova causalidade e não
substitui avaliação profissional nem decisão de governo.
"""

from __future__ import annotations

import html
import math

AVISO = (
    "SIMULAÇÃO ROTULADA: indicadores e grupos fictícios de brinquedo — "
    "não avalia política real nem prova causalidade."
)


def _arredonda(v: float) -> float:
    return round(v + 0.0, 4)


def validar(entrada: dict) -> None:
    if not isinstance(entrada, dict):
        raise ValueError("entrada deve ser um objeto JSON")
    indicadores = entrada.get("indicadores")
    if not indicadores or not isinstance(indicadores, list):
        raise ValueError("nenhum indicador na entrada")
    nomes = set()
    for ind in indicadores:
        nome = ind.get("nome")
        if not nome:
            raise ValueError("indicador sem nome")
        if nome in nomes:
            raise ValueError(f"indicador duplicado: {nome}")
        nomes.add(nome)
        for grupo in ("tratamento", "controle"):
            g = ind.get(grupo)
            if not isinstance(g, dict):
                raise ValueError(f"{nome}: grupo {grupo} ausente")
            for campo in ("antes", "depois", "n", "desvio"):
                if not isinstance(g.get(campo), (int, float)):
                    raise ValueError(f"{nome}/{grupo}: {campo} deve ser número")
            if g["n"] <= 1:
                raise ValueError(f"{nome}/{grupo}: n deve ser maior que 1")
            if g["desvio"] < 0:
                raise ValueError(f"{nome}/{grupo}: desvio negativo")
    custo = entrada.get("custo_total", 0)
    if not isinstance(custo, (int, float)) or custo < 0:
        raise ValueError("custo_total deve ser número não negativo")


def avaliar_indicador(ind: dict) -> dict:
    """Diferenças em diferenças + incerteza de brinquedo.

    efeito = (trat.depois − trat.antes) − (controle.depois − controle.antes)
    EP ≈ sqrt(2·desvio_t²/n_t + 2·desvio_c²/n_c)  (antes e depois
    tratados como amostras independentes — simplificação didática).
    IC95 ≈ efeito ± 1,96·EP.
    """
    t, c = ind["tratamento"], ind["controle"]
    variacao_t = t["depois"] - t["antes"]
    variacao_c = c["depois"] - c["antes"]
    efeito = variacao_t - variacao_c
    ep = math.sqrt(2 * t["desvio"] ** 2 / t["n"] + 2 * c["desvio"] ** 2 / c["n"])
    margem = 1.96 * ep
    maior_melhor = bool(ind.get("maior_melhor", True))
    favoravel = efeito > 0 if maior_melhor else efeito < 0
    ic_inclui_zero = (efeito - margem) <= 0 <= (efeito + margem)
    if ic_inclui_zero:
        veredito = "inconclusivo (IC inclui zero)"
    elif favoravel:
        veredito = "favorável no modelo"
    else:
        veredito = "desfavorável no modelo"
    return {
        "nome": ind["nome"],
        "unidade": ind.get("unidade", ""),
        "maior_melhor": maior_melhor,
        "tratamento": dict(t),
        "controle": dict(c),
        "variacao_tratamento": _arredonda(variacao_t),
        "variacao_controle": _arredonda(variacao_c),
        "efeito_did": _arredonda(efeito),
        "erro_padrao": _arredonda(ep),
        "ic95": [_arredonda(efeito - margem), _arredonda(efeito + margem)],
        "veredito": veredito,
    }


def avaliar(entrada: dict) -> dict:
    validar(entrada)
    indicadores = [avaliar_indicador(ind) for ind in entrada["indicadores"]]
    custo = float(entrada.get("custo_total", 0))
    beneficiados = entrada.get("beneficiados", 0)
    custo_por_beneficiado = None
    if isinstance(beneficiados, (int, float)) and beneficiados > 0 and custo > 0:
        custo_por_beneficiado = _arredonda(custo / beneficiados)
    favoraveis = sum(1 for i in indicadores if i["veredito"] == "favorável no modelo")
    inconclusivos = sum(1 for i in indicadores if i["veredito"].startswith("inconclusivo"))
    return {
        "aviso": AVISO,
        "simulacao": True,
        "politica": entrada.get("politica", "Política fictícia"),
        "indicadores": indicadores,
        "custo_total": custo,
        "beneficiados": beneficiados,
        "custo_por_beneficiado": custo_por_beneficiado,
        "resumo": {
            "favoraveis": favoraveis,
            "inconclusivos": inconclusivos,
            "desfavoraveis": len(indicadores) - favoraveis - inconclusivos,
        },
    }


# Demo fixa e determinística: programa fictício "Bolsa Leitura" numa
# cidade inventada, referência 2026-12-16.
ENTRADA_DEMO = {
    "politica": "Programa fictício Bolsa Leitura (cidade inventada)",
    "custo_total": 480000,
    "beneficiados": 2400,
    "indicadores": [
        {
            "nome": "Livros lidos por aluno/ano",
            "unidade": "livros",
            "maior_melhor": True,
            "tratamento": {"antes": 3.2, "depois": 5.1, "n": 400, "desvio": 2.0},
            "controle": {"antes": 3.4, "depois": 3.9, "n": 380, "desvio": 2.1},
        },
        {
            "nome": "Frequência escolar",
            "unidade": "%",
            "maior_melhor": True,
            "tratamento": {"antes": 88.0, "depois": 91.5, "n": 400, "desvio": 6.0},
            "controle": {"antes": 88.5, "depois": 89.2, "n": 380, "desvio": 6.2},
        },
        {
            "nome": "Evasão escolar",
            "unidade": "%",
            "maior_melhor": False,
            "tratamento": {"antes": 6.0, "depois": 5.2, "n": 400, "desvio": 3.0},
            "controle": {"antes": 5.8, "depois": 5.6, "n": 380, "desvio": 3.1},
        },
        {
            "nome": "Nota média de leitura",
            "unidade": "pontos",
            "maior_melhor": True,
            "tratamento": {"antes": 5.4, "depois": 5.9, "n": 400, "desvio": 1.5},
            "controle": {"antes": 5.5, "depois": 5.8, "n": 380, "desvio": 1.6},
        },
    ],
}


def resultado_demo() -> dict:
    return avaliar(ENTRADA_DEMO)


def grafico_svg() -> str:
    """Efeito DiD com IC95 por indicador (determinístico)."""
    r = resultado_demo()
    linhas = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="880" height="520" viewBox="0 0 880 520">',
        '<rect width="100%" height="100%" fill="#f3ead8"/>',
        '<text x="36" y="42" font-family="Georgia,serif" font-size="24" fill="#3a2f22">'
        "ARA 986 — efeito estimado × incerteza (simulação)</text>",
        '<text x="36" y="66" font-family="sans-serif" font-size="13" fill="#7a6a52">'
        "diferenças em diferenças de brinquedo · barra = IC95 · ponto = efeito</text>",
    ]
    y = 120
    for ind in r["indicadores"]:
        lo, hi = ind["ic95"]
        escala = 90.0 / max(abs(lo), abs(hi), 0.001)
        cx = 560
        x_lo, x_hi = cx + lo * escala, cx + hi * escala
        x_ef = cx + ind["efeito_did"] * escala
        cor = "#2e7d4f" if ind["veredito"] == "favorável no modelo" else "#a67c00"
        if ind["veredito"] == "desfavorável no modelo":
            cor = "#b3392e"
        linhas.append(
            f'<text x="36" y="{y + 5}" font-family="sans-serif" font-size="14" '
            f'fill="#3a2f22">{html.escape(ind["nome"])}</text>'
        )
        linhas.append(f'<line x1="{cx}" y1="{y - 16}" x2="{cx}" y2="{y + 16}" stroke="#3a2f22"/>')
        linhas.append(
            f'<line x1="{x_lo:.1f}" y1="{y}" x2="{x_hi:.1f}" y2="{y}" '
            f'stroke="{cor}" stroke-width="7"/>'
        )
        linhas.append(f'<circle cx="{x_ef:.1f}" cy="{y}" r="7" fill="#3a2f22"/>')
        linhas.append(
            f'<text x="700" y="{y + 5}" font-family="sans-serif" font-size="13" '
            f'fill="#3a2f22">{ind["efeito_did"]:+.2f} [{lo:+.2f}, {hi:+.2f}]</text>'
        )
        y += 76
    linhas.append(
        '<text x="36" y="500" font-family="sans-serif" font-size="12" fill="#7a6a52">'
        "simulação rotulada — não avalia política real</text>"
    )
    linhas.append("</svg>")
    return "\n".join(linhas) + "\n"
