<p align="center"><img src="assets/demo.gif" alt="Carimbo de evidência simulada descendo sobre a mesa de gabinete" width="720"></p>

<p align="center"><img src="assets/logo.svg" alt="Logo ARA 986" width="110"></p>

# ARA 986 — Políticas Públicas em Dados

**Decisões de governo baseadas em evidências — com a incerteza impressa no papel, não escondida embaixo da mesa.**

Ferramenta local e privada da família ARA (9xx Inteligência & Pesquisa): avaliação simulada de uma política fictícia por **diferenças em diferenças** (antes/depois × tratamento/controle de brinquedo), com **intervalo de confiança de 95%** aproximado e custo por beneficiado. A interface é uma **mesa de gabinete com gráficos impressos inclinados, xícara, caneta e o carimbo circular de “evidência simulada”**.

> ⚠️ **SIMULAÇÃO ROTULADA:** indicadores, grupos e números são inventados para estudo. Não avalia política real, não prova causalidade e não substitui avaliação profissional nem decisão de governo.

![Print da mesa de gabinete](assets/print.png)

## O que faz

- Efeito DiD por indicador: `(tratamento depois − antes) − (controle depois − antes)`.
- Incerteza de brinquedo: erro-padrão a partir de `n` e desvio fictícios, IC95 = efeito ± 1,96·EP.
- Veredito honesto do modelo: favorável, desfavorável ou **inconclusivo quando o IC inclui zero**, respeitando indicadores em que menor é melhor (ex.: evasão).
- Custo fictício por beneficiado e resumo do dossiê.
- Determinístico, offline, só biblioteca padrão de Python.

## Demo (saída real, programa fictício Bolsa Leitura)

```text
ARA 986 — Políticas Públicas em Dados (mesa de gabinete)
SIMULAÇÃO ROTULADA: indicadores e grupos fictícios de brinquedo — não avalia política real nem prova causalidade.

Programa fictício Bolsa Leitura (cidade inventada)
custo fictício: R$ 480,000 · beneficiados fictícios: 2400 · R$ 200.00 por beneficiado

• Livros lidos por aluno/ano (livros)
    tratamento fictício: 3.2 → 5.1 (Δ +1.90)
    controle de brinquedo: 3.4 → 3.9 (Δ +0.50)
    efeito DiD: +1.40 · IC95 [+0.99, +1.81] · favorável no modelo
• Frequência escolar (%)
    tratamento fictício: 88.0 → 91.5 (Δ +3.50)
    controle de brinquedo: 88.5 → 89.2 (Δ +0.70)
    efeito DiD: +2.80 · IC95 [+1.59, +4.01] · favorável no modelo
• Evasão escolar (%)
    tratamento fictício: 6.0 → 5.2 (Δ -0.80)
    controle de brinquedo: 5.8 → 5.6 (Δ -0.20)
    efeito DiD: -0.60 · IC95 [-1.21, +0.01] · inconclusivo (IC inclui zero)
• Nota média de leitura (pontos)
    tratamento fictício: 5.4 → 5.9 (Δ +0.50)
    controle de brinquedo: 5.5 → 5.8 (Δ +0.30)
    efeito DiD: +0.20 · IC95 [-0.11, +0.51] · inconclusivo (IC inclui zero)

resumo do modelo: 2 favorável(is), 2 inconclusivo(s), 0 desfavorável(is).
carimbo: evidência simulada — incerteza à mostra, causalidade não provada.
```

![Gráfico efeito × IC95](assets/grafico.svg)

## Como rodar

Requer Python 3.10+ (só biblioteca padrão).

```sh
./bin/ara986 demo                    # programa fictício Bolsa Leitura
./bin/ara986 avaliar exemplo/politica.json
./bin/ara986 grafico assets/grafico.svg
./bin/ara986 serve                   # http://127.0.0.1:9860
make check                           # testes + gráfico byte a byte + demo + exemplo
```

Formato do arquivo: `{"politica":"...","custo_total":120000,"beneficiados":600,"indicadores":[{"nome":"Nota","unidade":"pontos","maior_melhor":true,"tratamento":{"antes":5.0,"depois":6.2,"n":300,"desvio":1.4},"controle":{"antes":5.1,"depois":5.5,"n":300,"desvio":1.5}}]}`.

## API local

- `GET /api/health` → `{"ok":true,"agente":"ara986","porta":9860,...}`
- `GET /api/demo` → resultado da demo em JSON
- `POST /api/avaliar` → mesmo formato do arquivo de exemplo

## Testes

`python3 -m unittest discover -s tests` cobre DiD calculado à mão, menor-é-melhor, inconclusivo, custo por beneficiado, validações, gráfico determinístico e servidor (health/página/demo/POST). CI em `ubuntu-24.04` roda testes, demo, exemplo e confere o `grafico.svg` byte a byte.

## Privacidade

Roda só em `127.0.0.1:9860`, sem rede externa, sem CDN, sem telemetria. Nada sai da sua máquina.

## Licença

MIT — Copyright (c) 2026 allyxzs. Veja [LICENSE](LICENSE).
