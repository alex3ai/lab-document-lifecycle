# lab-document-lifecycle

![status](https://img.shields.io/badge/status-F1%2BF2%2BF3%20aceito-blue)
![corpus](https://img.shields.io/badge/corpus-6%20docs%20reais-green)
![tests](https://img.shields.io/badge/tests-15%20ok-brightgreen)
![license](https://img.shields.io/badge/license-MIT-lightgrey)

> Ciclo de vida documental mínimo e auditável sobre 6 transcritos reais do
> National Archives (EUA): ingestão com hash, metadados com linhagem, índice
> invertido com 1729 termos, busca com autorização por papel, retenção com
> expiração simulada, medição precision/recall@k, apresentação executiva e
> dashboard — tudo em Python stdlib, sem rede, com números sempre gerados por código.

## 1. Charter + disclaimer

- Charter: piloto público DE-19 Gestão de documentos e conteúdo não estruturado,
  Fase A — pipeline de ciclo de vida documental sobre documentos reais.
- Vínculo DE-19: este repo é a entrega F1 (fundação) + F2 (apresentação) + F3
  (medição P/R@k) do DE-19, no padrão herdado do DE-18, sem ID numérica no nome.
- Status: **ACEITO pelo operador em 2026-12-01** (DoD integralmente coberto,
  auditoria própria sem pendências abertas).
- Disclaimer: acervo histórico em domínio público; a política de retenção é
  simulada para o exercício (anos 1900/2100); sem PII; sem rede externa na execução.

## 2. O que é

Cada documento do acervo percorre 5 etapas, todas registradas e reproduzíveis:

1. **Ingestão** — o txt do `corpus_fonte/` é lido e tem seu sha256 medido; nada
   entra no pipeline sem hash.
2. **Metadados + linhagem** — cada doc ganha `doc_id`, título, ano, fonte URL,
   licença, bytes, linhas, classe de acesso (`publico`/`restrito`), hash e versão
   do pipeline. Dá para responder "de onde veio este documento?" em 1 clique.
3. **Índice invertido** — 1729 termos (`[a-z]+`, stopwords mínimas listadas) com
   postagens termo → {doc: frequência}.
4. **Busca autorizada** — `buscar(termo, role)`: `publico` enxerga 5 docs,
   `arquivista` enxerga 6. Negada retorna **vazio + motivo, sem vazar conteúdo**.
   Exemplo: `continent` só existe no doc restrito → público recebe negação,
   arquivista recebe `monroe_doctrine_1823 x2`.
5. **Retenção** — política por `reter_ate_ano`: `declaration` (1900) sai da busca
   pública mas segue listada no relatório com o motivo; `constitution` (2100)
   segue vigente. O painel fecha o ciclo com resumo, métricas, slides e dashboard.

### Teste rápido (2 comandos, saída real)

```bash
$ python3 scripts/busca.py slaves --role publico
{
  "motivo": null,
  "resultados": [{ "doc_id": "emancipation_proclamation_1863", "freq": 2 }]
}

$ python3 scripts/busca.py continent --role publico
{
  "motivo": "acesso negado para role publico: 2 ocorrência(s) em documento(s) restrito(s) ou expirado(s); conteúdo omitido",
  "resultados": []
}
```

### Matriz de autorização (quem vê o quê)

| documento | classe | expirado? | `publico` | `arquivista` |
|---|---|---|---|---|
| `bill_of_rights_1789` | publico | não | vê | vê |
| `declaration_independence_1776` | publico | **sim (1900)** | **negado** | vê |
| `emancipation_proclamation_1863` | publico | não | vê | vê |
| `amendment_19_1920` | publico | não | vê | vê |
| `constitution_1787` | publico | não | vê | vê |
| `monroe_doctrine_1823` | **restrito** | não | **negado** | vê |

## 3. Para quem

- **Curadores e arquivistas** — precisam de ciclo de vida mínimo auditável: todo
  número do painel aponta até fonte + hash + versão do pipeline.
- **Estudantes do acervo fundador dos EUA** — 6 documentos históricos reais com
  linhagem completa, prontos para consulta por papel.
- **Operador/orquestrador** — valida cada fase por bateria verde + regen
  byte-idêntica antes de aceitar; o padrão (8 slides + dashboard + checklist) é
  reutilizável em DE-06/DE-17/DE-18/DE-19 (ver `docs/padrao-apresentacao-dados.md`).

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
  G --> H[Apresentacao 8 slides e dashboard]
```

Ver `painel/arquitetura.mmd`. Especificação: `docs/spec/doc-lifecycle.md`.

## 5. Fontes

6 transcritos archives.gov, acesso 2026-12-01, domínio público federal
(17 U.S.C. §105 + docs séc. XVIII/XIX). Hashes e linhas medidos por execução
real; detalhes em `SOURCES.md`:

| doc_id | ano | linhas | bytes | sha256[:8] | classe |
|---|---|---|---|---|---|
| `bill_of_rights_1789` | 1789 | 21 | 5181 | `d3df52fc` | publico |
| `declaration_independence_1776` | 1776 | 104 | 9151 | `4996612f` | publico (expirado simulado) |
| `emancipation_proclamation_1863` | 1863 | 14 | 4319 | `5615c796` | publico |
| `amendment_19_1920` | 1920 | 4 | 622 | `5d0d7046` | publico |
| `constitution_1787` | 1787 | 168 | 27045 | `ae717399` | publico (vigente até 2100) |
| `monroe_doctrine_1823` | 1823 | 4 parágrafos | 5749 | `c9b4275a` | **restrito** |

Nota: `monroe_doctrine_1823.txt` tem 4 parágrafos longos (4 "linhas" no `wc -l`) —
contagem parcial honesta, conteúdo integral preservado.

## 6. Fluxo

1. `scripts/ingest.py` — lê `corpus_fonte/*.txt` → gera `corpus/metadados.json`
   (6 docs, 13 campos cada) + `corpus/hashes.json` (doc → sha256).
2. `scripts/indice.py` — lê o corpus → gera `corpus/indice.json`
   (1729 termos; termo → {doc_id: frequência}).
3. `scripts/retencao.py` — aplica a política (`reter_ate_ano`, referência 2026) →
   gera `corpus/estado_retencao.json` (5 vigentes, 1 expirado).
4. `scripts/busca.py` — serve `buscar(termo, role)`: filtra por classe de acesso
   + estado de retenção, ranqueia por frequência; negação = vazio + motivo.
5. `scripts/avaliar_prk.py` (F3) — cruza gabarito × busca por role × k={1,3,5} →
   gera `painel/gabarito_prk.json` + `painel/prk.json` (36 células + 6 médias).
6. `painel/gerar_painel.py` — gera `painel/resumo.md` + `painel/metricas.json`.
7. `apresentacao/gerar_apresentacao.py` + `painel/gerar_dashboard.py` (F2) —
   geram `apresentacao/index.html` (8 slides) + `painel/dashboard.html`
   (sempre sobrescritos pelos geradores; HTML nunca editado à mão).

## 7. Bateria

15 testes stdlib `unittest` (`tests/test_doc.py` 9 + `tests/test_prk.py` 6):

- **F1 (9):** ingestão conta 6 docs; hashes íntegros por releitura; índice contém
  `slaves → emancipation x2` e não contém termo ausente; busca autorizada retorna
  o doc; busca `publico` no restrito (`continent`) e no expirado (`truths`) retorna
  vazio + motivo sem vazar conteúdo; retenção expira o simulado (1900) e preserva
  o vigente (2100); linhagem fonte+hash+versão de cada doc; determinismo
  (2 ingestões = mesmo sha).
- **F3 (6):** gabarito tem 6 queries com relevantes derivados do índice real;
  1 célula conferida por recomputação independente; thresholds pré-fixados
  (arquivista P@1=R@5=1.00; público P@1=1.00 sobre avaliadas, R@5≥0.50);
  determinismo (2 avaliações = mesmo `prk.json`); médias com denominadores
  explícitos (`n_avaliadas`/`n_total`; público avalia 4/6 — 2 negações).

Roda com: `python3 -m unittest discover -s tests -v` → `Ran 15 tests OK`.

## 8. Resultados

Medidos por execução real em 2026-12-01 (regen byte-idêntica no PC):

- `bill_of_rights_1789`: sha `d3df52fc…`, 21 linhas, 5181 bytes.
- `declaration_independence_1776`: sha `4996612f…`, 104 linhas, 9151 bytes — expirado.
- `emancipation_proclamation_1863`: sha `5615c796…`, 14 linhas, 4319 bytes.
- `amendment_19_1920`: sha `5d0d7046…`, 4 linhas, 622 bytes.
- `constitution_1787`: sha `ae717399…`, 168 linhas, 27045 bytes — vigente até 2100.
- `monroe_doctrine_1823`: sha `c9b4275a…`, 4 parágrafos, 5749 bytes — restrito.
- Índice: 1729 termos. Exemplo: `slaves → emancipation_proclamation_1863 x2`.
- Bateria: 9/9 (F1) + 6/6 P/R@k (F3) = **15/15 OK**.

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

**Como ler:** cada linha fixa role + k e mostra a média sobre as queries. O
arquivista recupera tudo (índice exato) — R@5=1.00. O público paga o preço da
autorização — 2 queries negadas (R=0), por isso R@5=0.5333 ≥ 0.50. P@1=1.00 nos
dois papéis: o topo do ranking nunca erra.

Thresholds pré-fixados (contrato): arquivista P@1=1.00, R@5=1.00; público P@1=1.00 (sobre avaliadas), R@5>=0.50 — todos atendidos. Gerar: `python3 scripts/avaliar_prk.py`; testar: `python3 -m unittest discover -s tests -v`.

Limites honestos: busca lexical exata ([a-z]+, sem stemming); recall total do arquivista por construção (índice exato recupera tudo); público paga o preço da autorização — continent (restrito) e truths (expirado) retornam vazio com sem_resultados=true, P@k null, R@k 0.0; precisão média do público exclui nulls (denominador n_avaliadas explícito). Caso exploratório fora do contrato (medido pelo orquestrador, 2026-12-01): query `states` com 6 relevantes excede k_max=5 — arquivista R@5=5/6≈0.8333, público R@5=4/6≈0.6667; recall top-k é limitado por k por construção, não é defeito da busca.

## 9. Painel

- `painel/resumo.md`: documentos, estado de retenção, buscas de exemplo.
- `painel/metricas.json`: `n_docs=6`, `n_termos=1729`, `n_expirados=1`,
  `n_vigentes=5`, buscas de exemplo e estado completo.
- `painel/dashboard.html`: dashboard executivo completo — KPIs, 3 SVG gerados por
  código (bytes por doc, donut 5 vigentes × 1 expirado, frequência das buscas),
  tabelas de linhagem/proveniência, buscas exemplo, retenção e rodapé de auditoria
  (hashes completos + commit âncora + comando de reprodução).
- Gerar: `python3 painel/gerar_painel.py` e `python3 painel/gerar_dashboard.py`
  (o gerador é a fonte da verdade).

## 10. Estrutura

```text
corpus_fonte/      6 txt reais
docs/spec/         doc-lifecycle.md
docs/              padrao-apresentacao-dados.md
scripts/           ingest.py indice.py busca.py retencao.py avaliar_prk.py
corpus/            metadados.json hashes.json indice.json estado_retencao.json
tests/             test_doc.py test_prk.py
painel/            gerar_painel.py gerar_dashboard.py arquitetura.mmd
                   resumo.md metricas.json dashboard.html
                   gabarito_prk.json prk.json
apresentacao/      gerar_apresentacao.py index.html
SOURCES.md README.md
```

(`resultado.json`/`progresso.log` vivem nos outputs do Prime, fora do git.)

### Dicionário dos dados (`corpus/` + `painel/`)

| arquivo | conteúdo | chave |
|---|---|---|
| `corpus/metadados.json` | 6 objetos com `doc_id, titulo, ano, arquivo_fonte, fonte_url, licenca, hash_sha256, bytes, linhas, classe_acesso, versao_pipeline` | `doc_id` |
| `corpus/hashes.json` | mapa `doc_id → sha256` (releitura dos bytes) | `doc_id` |
| `corpus/indice.json` | mapa `termo → {doc_id: frequência}` (1729 termos) | termo |
| `corpus/estado_retencao.json` | lista `{doc_id, reter_ate_ano, ano_referencia, status, motivo}` | `doc_id` |
| `painel/metricas.json` | `n_docs, n_termos, n_expirados, n_vigentes` + buscas de exemplo + estado | — |
| `painel/gabarito_prk.json` | `{queries: [{termo, relevantes[]}], metodo, substituicao}` | `termo` |
| `painel/prk.json` | `{tabela: [{termo, role, k, retornados, hits_topk, precision_at_k, recall_at_k, sem_resultados}], medias[], ks[]}` | (termo, role, k) |

## 11. Reprodução — 1 comando

```bash
python3 scripts/ingest.py && python3 scripts/indice.py && python3 scripts/retencao.py && python3 scripts/avaliar_prk.py && python3 painel/gerar_painel.py && python3 apresentacao/gerar_apresentacao.py && python3 painel/gerar_dashboard.py && python3 -m unittest discover -s tests -v
```

Requer só Python 3.11+ stdlib. Saída esperada: `Ran 15 tests OK`, HTML
byte-idêntico (geradores determinísticos). Todo `open` usa
`encoding="utf-8", newline=""`; subprocess usa `sys.executable`.

## 12. Limites

- Corpus fixo de 6 docs; tokenização só `[a-z]+`, sem stemming.
- 1 doc restrito (`monroe_doctrine_1823`) e 1 doc expirado simulado (`declaration…`).
- Retenção simulada (anos 1900/2100, referência 2026) — único dado não-real.
- Recall top-k limitado por k (caso `states`: 6 relevantes > k_max=5).
- Sem OCR, sem rede, sem persistência além de JSON; custo de LLM não auditável
  nesta entrega (`tokens_consumidos=0`).

### Perguntas frequentes

- **Por que o R@k do público é baixo (0.53)?** Por desenho: 2 das 6 queries
  (`continent` no restrito, `truths` no expirado) são negadas ao público (R=0).
  O threshold R@5≥0.50 quantifica exatamente esse preço da autorização.
- **Por que `states` ficou fora do gabarito?** Tem 6 relevantes e k_max=5, então
  R@5 seria ≤5/6 por construção. Está documentado e medido como caso
  exploratório (arq 5/6, pub 4/6) — não é defeito da busca.
- **A âncora do rodapé muda a cada commit?** Sim, de propósito: o gerador lê
  `.git_anchor.txt` (workspace Prime) ou `git rev-parse --short HEAD` (PC),
  então o rodapé sempre aponta o commit que gerou aquele HTML.
- **Posso adicionar documentos?** Sim: dropped txt em `corpus_fonte/` + rode o
  §11. Mas `monroe` restrito, anos 1900/2100 e o gabarito P/R@k presumem os 6
  docs atuais — revise convenções e thresholds antes.

## 13. Histórico

- 2026-12-01 F1 (`8442ce3`): fundação — ingestão, índice, busca autorizada,
  retenção, painel, bateria 9/9, hashes reais.
- 2026-12-01 F2 (`f806658`): apresentação — 8 slides offline + dashboard
  reformulado + padrão reutilizável DE-06/17/18/19.
- 2026-12-01 F3 (`8616320`): medição — P/R@k com thresholds pré-fixados,
  bateria 15/15.
- 2026-12-01 (`aebd4ef`): nota honesta do caso `states` + **ACEITE formal** do DE-19.

## 14. MIT

MIT License, holder Alex (ver `LICENSE`).

## 15. Apêndice — contrato de entrega

- `resultado.json`: contrato §9 de cada briefing (status, arquivos_tocados lista,
  validacao + logs colados).
- `progresso.log`: append por etapa.
- Lessons em `/state/lessons_learned_<task_id>.md`;
  `done_<task_id>.json` em `/state/` (sempre, inclusive em falha).

## 16. Apresentação

- Executiva offline: `apresentacao/index.html` — 8 slides standalone (arquivo único,
  CSS/JS inline, sem CDN): capa, problema (`continent` restrito / `truths` expirado),
  dados reais (6 archives.gov + hashes), método, dashboard (3 SVG por código),
  resultados, limites+reprodução, fechamento MIT. Navegação por setas/teclado/
  clique, tema claro/escuro, responsivo, imprime em PDF.
  Online (GitHub Pages): https://alex3ai.github.io/lab-document-lifecycle/apresentacao/
- Dashboard regenerável: `painel/dashboard.html` — KPIs (6 docs, 1729 termos,
  5 vigentes/1 expirado, bateria 15/15), mesmos 3 SVG, linhagem/proveniência,
  buscas exemplo, retenção, rodapé auditoria.
  Online (GitHub Pages): https://alex3ai.github.io/lab-document-lifecycle/painel/dashboard.html
- Padrão: `docs/padrao-apresentacao-dados.md`.
- Gerar (fonte da verdade, HTML nunca editado à mão):

```bash
python3 apresentacao/gerar_apresentacao.py
python3 painel/gerar_dashboard.py
```
