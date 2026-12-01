# lab-document-lifecycle

![status](https://img.shields.io/badge/status-F1%20funda%C3%A7%C3%A3o-blue)
![corpus](https://img.shields.io/badge/corpus-6%20docs%20reais-green)
![tests](https://img.shields.io/badge/tests-9%20ok-brightgreen)
![license](https://img.shields.io/badge/license-MIT-lightgrey)

## 1. Charter + disclaimer

- Charter: piloto público DE-19 Gestão de documentos, Fase A proposto — pipeline
  mínimo de ciclo de vida documental sobre 6 documentos reais do National Archives.
- Vínculo DE-19: este repo é a fundação F1 do DE-19, padrão herdado do DE-18
  (aceito F1+F2), sem ID numérica no nome.
- Disclaimer: acervo histórico em domínio público; a política de retenção é
  simulada para o exercício; sem PII; sem rede externa na execução.

## 2. O que é

Pipeline documental: ingestão com sha256, metadados com linhagem, índice
invertido, busca com autorização por papel, retenção com expiração simulada
e painel de resumo. Tudo em Python stdlib, dados reais, números medidos.

## 3. Para quem

- Curadores e arquivistas que precisam de ciclo de vida mínimo auditável.
- Estudantes do acervo fundador dos EUA.
- Operador/orquestrador que valida F1 antes de fases seguintes.

## 4. Arquitetura

```mermaid
flowchart LR
  A[Corpus fonte archives] --> B[Ingestao com hash]
  B --> C[Metadados e hashes]
  C --> D[Indice invertido]
  D --> E[Busca com autorizacao]
  C --> F[Retencao com expiracao]
  F --> E
  E --> G[Painel resumo e metricas]
  F --> G
```

Ver `painel/arquitetura.mmd`. Especificação: `docs/spec/doc-lifecycle.md`.

## 5. Fontes

6 transcritos archives.gov, acesso 2026-12-01, domínio público federal
(17 U.S.C. §105 + docs séc. XVIII/XIX). Detalhes + sha256 em `SOURCES.md`:

- Bill of Rights — `bill-of-rights-transcript`
- Declaration — `declaration-transcript`
- Emancipation — `emancipation-proclamation`
- 19th Amendment — `19th-amendment`
- Constitution — `constitution-transcript`
- Monroe Doctrine — `monroe-doctrine`

## 6. Fluxo

1. `scripts/ingest.py` lê `corpus_fonte/` e gera `corpus/metadados.json` + `corpus/hashes.json`.
2. `scripts/indice.py` gera `corpus/indice.json` (termo → doc:freq, stopwords removidas).
3. `scripts/retencao.py` gera `corpus/estado_retencao.json` (1 expirado, 5 vigentes).
4. `scripts/busca.py` serve `buscar(termo, role)` — `publico` vê 5, `arquivista` vê 6.
5. `painel/gerar_painel.py` gera `painel/resumo.md` + `painel/metricas.json`.

## 7. Bateria

`tests/test_doc.py` — 9 testes stdlib `unittest`:

- ingestão conta 6 docs; hashes íntegros por releitura;
- índice contém `slaves → emancipation` e não contém termo ausente;
- busca autorizada retorna o doc; busca `publico` no restrito retorna vazio + motivo;
- retenção expira o simulado e preserva o vigente; linhagem fonte+hash;
- determinismo (2 ingestões = mesmo sha).

Roda com: `python3 -m unittest discover -s tests -v`.

## 8. Resultados

Medidos por execução real em 2026-12-01:

- `bill_of_rights_1789`: sha `d3df52fc…`, 21 linhas, 5181 bytes.
- `declaration_independence_1776`: sha `4996612f…`, 104 linhas, 9151 bytes — expirado.
- `emancipation_proclamation_1863`: sha `5615c796…`, 14 linhas, 4319 bytes.
- `amendment_19_1920`: sha `5d0d7046…`, 4 linhas, 622 bytes.
- `constitution_1787`: sha `ae717399…`, 168 linhas, 27045 bytes — vigente até 2100.
- `monroe_doctrine_1823`: sha `c9b4275a…`, 4 parágrafos, 5749 bytes — restrito.
- Índice: 1729 termos. Exemplo: `slaves → emancipation_proclamation_1863 x2`.
- Bateria: 9/9 OK (F1) + 6/6 P/R@k (F3) = 15/15 OK.

### Precisão/Recall@k — F3 medido (lido de `painel/prk.json`)

Gabarito `painel/gabarito_prk.json`: 6 queries (slaves/continent/truths âncoras unívocas + people/government/law multi-relevantes medidas do índice; states com 6 docs preterido por exceder k_max=5, ver campo substituicao). Relevância = postagens reais do índice.

| role | k | P@k médio | R@k médio | n_avaliadas/n_total |
|---|---|---|---|---|
| arquivista | 1 | 1.0000 | 0.6500 | 6/6 |
| arquivista | 3 | 0.6111 | 0.8667 | 6/6 |
| arquivista | 5 | 0.5000 | 1.0000 | 6/6 |
| publico | 1 | 1.0000 | 0.3167 | 4/6 |
| publico | 3 | 0.7500 | 0.5333 | 4/6 |
| publico | 5 | 0.4500 | 0.5333 | 4/6 |

Thresholds pré-fixados (contrato): arquivista P@1=1.00, R@5=1.00; público P@1=1.00 (sobre avaliadas), R@5>=0.50 — todos atendidos. Gerar: `python3 scripts/avaliar_prk.py`; testar: `python3 -m unittest discover -s tests -v`.

Limites honestos: busca lexical exata ([a-z]+, sem stemming); recall total do arquivista por construção (índice exato recupera tudo); público paga o preço da autorização — continent (restrito) e truths (expirado) retornam vazio com sem_resultados=true, P@k null, R@k 0.0; precisão média do público exclui nulls (denominador n_avaliadas explícito). Caso exploratório fora do contrato (medido pelo orquestrador, 2026-12-01): query `states` com 6 relevantes excede k_max=5 — arquivista R@5=5/6≈0.8333, público R@5=4/6≈0.6667; recall top-k é limitado por k por construção, não é defeito da busca.

## 9. Painel

- `painel/resumo.md`: documentos, estado de retenção, buscas de exemplo.
- `painel/metricas.json`: `n_docs=6`, `n_termos=1729`, `n_expirados=1`,
  `n_vigentes=5`, buscas de exemplo e estado completo.
- Gerar: `python3 painel/gerar_painel.py`.

## 10. Estrutura

```text
corpus_fonte/      6 txt reais
docs/spec/         doc-lifecycle.md
scripts/           ingest.py indice.py busca.py retencao.py
corpus/            metadados.json hashes.json indice.json estado_retencao.json
tests/             test_doc.py
painel/            gerar_painel.py arquitetura.mmd resumo.md metricas.json
SOURCES.md README.md resultado.json progresso.log
```

## 11. Reprodução — 1 comando

```bash
python3 scripts/ingest.py && python3 scripts/indice.py && python3 scripts/retencao.py && python3 painel/gerar_painel.py && python3 -m unittest discover -s tests -v
```

Requer só Python 3.11+ stdlib. Todo `open` usa `encoding="utf-8", newline=""`;
subprocess usa `sys.executable`.

## 12. Limites

- Corpus fixo de 6 docs; tokenização só `[a-z]+`, sem stemming.
- 1 doc restrito (`monroe_doctrine_1823`) e 1 doc expirado simulado (`declaration…`).
- Retenção simulada (anos 1900/2100, referência 2026) — único dado não-real.
- Sem OCR, sem rede, sem persistência além de JSON.

## 13. Histórico

- 2026-12-01: F1 fundação — ingestão, índice, busca autorizada, retenção,
  painel, bateria 9/9, hashes reais (este commit).

## 14. MIT

MIT License, holder Alex (ver `LICENSE`).

## 15. Apêndice — contrato de entrega

- `resultado.json`: contrato §9 do briefing (status, arquivos_tocados lista,
  validacao + logs colados).
- `progresso.log`: append por etapa.
- Lessons em `/state/lessons_learned_20261201_de19_f1_doc.md`;
  `done_20261201_de19_f1_doc.json` em `/state/`.

## 16. Apresentação

- Executiva offline: `apresentacao/index.html` — 8 slides standalone (arquivo único,
  CSS/JS inline, sem CDN): capa, problema (`continent` restrito / `truths` expirado),
  dados reais (6 archives.gov + hashes), método, dashboard (3 SVG por código),
  resultados, limites+reprodução, fechamento MIT.
- Dashboard regenerável: `painel/dashboard.html` — KPIs (6 docs, 1729 termos,
  5 vigentes/1 expirado, 9/9 bateria), mesmos 3 SVG, linhagem/proveniência,
  buscas exemplo, retenção, rodapé auditoria.
- Padrão: `docs/padrao-apresentacao-dados.md`.
- Gerar (fonte da verdade, HTML nunca editado à mão):

```bash
python3 apresentacao/gerar_apresentacao.py
python3 painel/gerar_dashboard.py
```
