# Especificação — Ciclo de vida documental (DE-19 F1)

> Repo: `lab-document-lifecycle` — piloto público DE-19 Gestão de documentos (Fase A).
> Padrão herdado do DE-18 (aceito F1+F2). Fundação F1: pipeline mínimo sobre 6 documentos reais.
> **Status: ACEITO pelo operador em 2026-12-01** (F1 fundação + F2 apresentação +
> F3 medição P/R@k; ver `../../README.md` §13 e `../padrao-apresentacao-dados.md`).
> Versão do pipeline: `1.0.0-f1`. Ano de referência simulado: `2026`.

## 1. Corpus — 6 documentos reais

Fonte primária: transcritos públicos do U.S. National Archives (archives.gov), acesso 2026-12-01.
Extração feita pelo orquestrador: transcrito da página, boilerplate de navegação removido,
arquivos em LF, UTF-8 sem BOM, sob `corpus_fonte/`.

| doc_id | Título | Ano | Arquivo fonte | Linhas* | sha256 (prefixo)* |
|---|---|---|---|---|---|
| `bill_of_rights_1789` | Bill of Rights 1789 | 1789 | `corpus_fonte/bill_of_rights_1789.txt` | 21 | `d3df52fc…` |
| `declaration_independence_1776` | Declaration of Independence 1776 | 1776 | `corpus_fonte/declaration_independence_1776.txt` | 104 | `4996612f…` |
| `emancipation_proclamation_1863` | Emancipation Proclamation 1863 | 1863 | `corpus_fonte/emancipation_proclamation_1863.txt` | 14 | `5615c796…` |
| `amendment_19_1920` | 19th Amendment 1920 | 1920 | `corpus_fonte/amendment_19_1920.txt` | 4 | `5d0d7046…` |
| `constitution_1787` | Constitution 1787 | 1787 | `corpus_fonte/constitution_1787.txt` | 168 | `ae717399…` |
| `monroe_doctrine_1823` | Monroe Doctrine 1823 | 1823 | `corpus_fonte/monroe_doctrine_1823.txt` | 4 parágrafos | `c9b4275a…` |

\* Contagens e hashes completos são medidos por execução real (ver `SOURCES.md` e
`corpus/hashes.json`); a tabela acima traz prefixos para leitura humana.

- Origem (URLs canônicas, acesso 2026-12-01): ver `SOURCES.md` (6 URLs archives.gov).
- Licença de todos os 6: domínio público federal dos EUA (obras do governo federal,
  17 U.S.C. §105, mais documentos dos séc. XVIII/XIX). Sem PII.
- Diretriz do operador: DADOS REAIS em todos os projetos; sintético só com motivo declarado.
  Aqui não há dado sintético no corpus — apenas a política de retenção é simulada (§5).

## 2. Ingestão — leitura UTF-8, sha256 por documento

`scripts/ingest.py`:

1. Lê os 6 arquivos de `corpus_fonte/*.txt` com `open(..., encoding="utf-8", newline="")`.
2. Para cada arquivo calcula:
   - `hash_sha256` — sha256 dos bytes do arquivo (lido em modo binário);
   - `bytes` — tamanho em bytes;
   - `linhas` — contagem de linhas (`splitlines`).
3. Monta o catálogo fixo (doc_id, título, ano, arquivo_fonte, fonte_url, licença,
   classe_acesso, versão do pipeline) + medidas. NENHUM número é digitado:
   todo hash/contagem vem de leitura real.
4. Gera `corpus/metadados.json` (lista de 6 objetos) e `corpus/hashes.json`
   (mapa doc_id → sha256), ambos JSON determinístico (`sort_keys=True`, `indent=2`,
   escrita com `encoding="utf-8"`, `newline=""`).

## 3. Metadados — esquema por documento

Cada entrada de `corpus/metadados.json`:

```json
{
  "doc_id": "bill_of_rights_1789",
  "titulo": "Bill of Rights 1789",
  "ano": 1789,
  "arquivo_fonte": "corpus_fonte/bill_of_rights_1789.txt",
  "fonte_url": "https://www.archives.gov/founding-docs/bill-of-rights-transcript",
  "licenca": "Domínio público federal EUA — 17 U.S.C. §105 + docs séc. XVIII/XIX",
  "hash_sha256": "<sha256 real medido>",
  "bytes": 0,
  "linhas": 0,
  "classe_acesso": "publico",
  "versao_pipeline": "1.0.0-f1"
}
```

- `classe_acesso`: 5 documentos `publico`, 1 documento `restrito`:
  `monroe_doctrine_1823` é o restrito (simula acervo sob curadoria).
- `versao_pipeline`: `1.0.0-f1` em todos (linhagem da fundação).

## 4. Índice invertido — tokenização simples

`scripts/indice.py`:

- Tokenização: `texto.lower()` + extração de `[a-z]+` (equivalente documentado de
  "lower + split" com limpeza de pontuação; números e pontuação são descartados).
- Stopwords mínimas removidas (lista fechada, documentada aqui):
  `the, of, and, to, in, a, for, on, by, with, as, at, an, or, is, are, be, it, that, this`
  (20 termos).
- Estrutura: `corpus/indice.json` — mapa `termo → {doc_id: frequencia}`.
  Frequência = contagem de ocorrências do termo no documento (após normalização).
- Exemplo real: `slaves → {emancipation_proclamation_1863: 2}`.
- Termo ausente (ex.: `qwertyxyzabc`) NÃO aparece como chave.

## 5. Busca — termo para documentos, com autorização

`scripts/busca.py` expõe `buscar(termo, role)` e CLI (`python buscar.py <termo> [--role ...]`):

- Normaliza o termo com a mesma tokenização do índice (lower + `[a-z]+`, primeira forma).
- Papéis: `publico` vê 5 documentos (`classe_acesso == "publico"`); `arquivista` vê 6.
- Retenção: documento com estado `expirado` sai da busca do papel `publico`
  (segue visível para `arquivista`); ver §6.
- Ranqueamento: documentos visíveis que contêm o termo, ordenados por frequência
  descendente (desempate por `doc_id` ascendente).
- Negada: retorna `{"resultados": [], "motivo": "<texto>"}` — lista vazia + motivo,
  SEM vazar conteúdo (nunca inclui trecho do documento).
  - Termo só em documento restrito/expirado + role `publico` → motivo de acesso negado.
  - Termo inexistente → motivo "termo não encontrado no índice".
  - Role inválida → motivo "role inválida".
- Sucesso: `{"resultados": [{"doc_id": ..., "freq": ...}], "motivo": None}`.

## 6. Retenção — política com expiração simulada

`scripts/retencao.py` (ano de referência simulado `2026`):

- Política (`reter_ate_ano`, simulada — único dado não-real do exercício):
  - `declaration_independence_1776`: `reter_ate_ano = 1900` → `expirado`;
  - `constitution_1787`: `reter_ate_ano = 2100` → `vigente`;
  - demais: sem `reter_ate_ano` → `vigente` (sem expiração).
- Regra: `expirado` se `reter_ate_ano is not None and 2026 > reter_ate_ano`,
  senão `vigente`.
- Saída `corpus/estado_retencao.json`: lista com
  `{doc_id, reter_ate_ano, ano_referencia, status, motivo}`.
- Efeito: o expirado sai da busca pública, mas segue listado no relatório/painel
  com o motivo (ex.: "documento expirado pela política: reter_ate_ano 1900 < 2026").

## 7. Linhagem — por documento

Cada documento carrega linhagem em `corpus/metadados.json`:

- `fonte_url` — URL archives.gov do transcrito (ver `SOURCES.md`);
- `hash_sha256` — sha256 real do arquivo ingerido;
- `versao_pipeline` — `1.0.0-f1`.

A bateria verifica que todo `doc_id` tem fonte + hash íntegro (releitura do arquivo).

## 8. Bateria e reprodução

- Bateria: `tests/test_doc.py` (stdlib `unittest`, ≥7 testes):
  ingestão conta 6; hashes íntegros por releitura; índice contém `slaves`;
  índice não contém termo ausente; busca autorizada retorna o doc;
  busca `publico` no restrito retorna vazio + motivo sem conteúdo;
  retenção expira o simulado e preserva o vigente; linhagem fonte+hash;
  determinismo (2 ingestões = mesmo sha).
- Reprodução (1 comando): `python3 scripts/ingest.py && python3 scripts/indice.py && python3 scripts/retencao.py && python3 painel/gerar_painel.py && python3 -m unittest discover -s tests -v`.
- Todo script/teste usa `open(..., encoding="utf-8", newline="")` e `sys.executable`
  em qualquer subprocess (nunca `python3` fixo).
