# Padrão de apresentação de dados — DE-06/DE-17/DE-18/DE-19

> Padrão reutilizável herdado do DE-18 F2 (apresentação executiva belíssima + dashboard
> reformulado, GO 2026-11-30 escopo A) e estendido com o exemplo DE-19 F2.
> Regra de ouro: **HTML nunca editado à mão — gerador Python stdlib é a fonte da verdade**,
> todos os números lidos de `*.json` + `SOURCES.md` por código, nada digitado.

## 1. Estrutura fixa de 8 slides (`apresentacao/index.html`)

Arquivo único standalone, offline, CSS/JS inline, sem CDN, sem fonte externa.

| # | id | Título | Conteúdo obrigatório |
|---|---|--------|----------------------|
| 1 | `s1` | Capa | badges (docs reais, termos, busca autorizada, bateria verde) + frase de valor com números reais |
| 2 | `s2` | Problema | 1 caso concreto com termo/documento real (ex. DE-19: `continent` só no restrito, `truths` só no expirado) |
| 3 | `s3` | Dados reais | tabela fonte URL + sha256 + bytes + linhas lidos de `SOURCES.md`/`corpus/*.json` por regex; acesso + licença/domínio público |
| 4 | `s4` | Método | pipeline ingestão→metadados→índice→busca/retenção→painel + convenções + diagrama `pre` espelho do `.mmd` |
| 5 | `s5` | Dashboard | 3 visuais SVG gerados por código (barras, donut/pizza, barras freq) |
| 6 | `s6` | Resultados | tabela buscas por role + tabela retenção/estado por doc + prefixos hash `[:8]` |
| 7 | `s7` | Limites + reprodução | limites honestos + 1 comando copiável + commit âncora de `.git_anchor.txt` |
| 8 | `s8` | Fechamento + links | MIT + slug do repo + como gerar (`gerar_apresentacao.py` + `gerar_dashboard.py`) |

Navegação obrigatória: setas/teclado/clique/dots + `#sN` (deep-link), tema claro/escuro,
responsivo mobile, `print-to-PDF` via `@media print` (mostra os 8 slides).

Exemplo DE-19 F2:

- capa: 6 docs reais / 1729 termos / busca autorizada / 9-9;
- problema: `continent → monroe_doctrine_1823 x2` (restrito), `truths → declaration_independence_1776 x1` (expirado);
- dados: 6 URLs `archives.gov` + hashes + bytes + linhas (medidos);
- método: `ingest.py → metadados/hashes → indice.py → busca.py/retencao.py → painel/`;
  convenção restrito=`monroe_doctrine_1823`, expirado=`declaration_independence_1776` (1900),
  vigente=`constitution_1787` (2100);
- dashboard: barras bytes/doc, donut 5 vigentes x 1 expirado, barras freq buscas exemplo;
- resultados: `slaves publico → emancipation x2`, controles negados, `qwertyxyzabc` ausente;
- limites: corpus fixo 6 docs, tokenização `[a-z]+` sem stemming, retenção simulada único não-real;
- fechamento: `portfolio/lab-document-lifecycle`, MIT Alex.

## 2. Dashboard (`painel/dashboard.html` via `painel/gerar_dashboard.py`)

- header executivo com KPIs: docs, termos, vigentes/expirados, bateria (ex. 9/9), buscas exemplo;
- mesmos 3 SVG do slide 5, melhorados: `viewBox` responsivo, `<title>` tooltips com números,
  `role="img"` + `aria-label`, CSS grid `repeat(auto-fit,minmax(...))`, 1 coluna mobile;
- seção linhagem/proveniência: tabela doc → fonte URL + sha `[:12]` + versão pipeline;
- seção buscas exemplo: tabela termo/role → resultado/motivo;
- seção retenção: tabela doc → status → motivo;
- rodapé auditoria: hashes completos, acesso (ex. 2026-12-01), commit âncora
  (lido de `.git_anchor.txt`, fallback hash curto F1), comando reprodução.

## 3. Checklist de aceite (bloqueante)

- [ ] offline: arquivo único, CSS/JS inline, sem CDN, sem fonte externa, sem `http://`;
      únicos `https://` permitidos: domínios de fonte declarados em `SOURCES.md`
      (ex. `archives.gov`) + `github.com` do repo;
- [ ] números via código: todo hash/contagem/métrica lido de `*.json` / `SOURCES.md`
      (`json`, `hashlib.sha256`, regex), `html.escape`, `sort_keys`, listas ordenadas,
      determinístico e re-rodável;
- [ ] hashes: prefixos `[:8]` nos slides, `[:12]` no dashboard, completos na auditoria/`SOURCES.md`;
      `sha256sum` + `wc -l` reproduzem;
- [ ] bateria verde: `python3 -m unittest discover -s tests -v` 9/9 (ou total do projeto)
      sem alterar `tests/`;
- [ ] diff-check: gerador re-rodado gera byte-idêntico (ou diff só de dados reais);
- [ ] mobile/print: `meta viewport`, grid colapsa para 1 coluna, `@media print` mostra tudo;
- [ ] 8 `<section`, contém números âncora (ex. `1729`), `<svg` presente,
      contém `vigente`/`expirado` e `linhagem` ou `proveniencia` no dashboard;
- [ ] `Todo open` com `encoding="utf-8", newline=""`; subprocess (se houver) com `sys.executable`,
      nunca `python3` fixo em teste/subprocess;
- [ ] guardrails: nunca commitar/push, nunca logar chave/env, nunca rede externa,
      nunca alterar `corpus/`, `SOURCES.md`, `scripts/*`, `tests/`, métricas base;
      ANTI-REWARD-HACKING: falha real → `status: erro`, nunca forjar.

## 4. Como aplicar

### DE-06 / DE-17 / DE-18 (reuso)

1. Copiar `apresentacao/gerar_apresentacao.py` + `painel/gerar_dashboard.py` como esqueleto.
2. Trocar os loaders: apontar para `metricas.json` + `corpus/*.json` (ou equivalentes
   `mdm.json`, `indice.json`) do projeto; manter SVG helpers e CSS/JS navegação.
3. Reescrever textos dos slides 1-4/6-8 com casos concretos do projeto
   (1 termo restrito/expirado, 1 controle positivo, 1 termo ausente).
4. Regenerar, validar checklist acima, ligar no `README` (seção Apresentação).

### DE-19 (referência pronta)

- `apresentacao/gerar_apresentacao.py` lê `painel/metricas.json` + `corpus/metadados.json` +
  `corpus/hashes.json` + `corpus/estado_retencao.json` + `SOURCES.md` +
  `painel/arquitetura.mmd` + `.git_anchor.txt` → `apresentacao/index.html`;
- `painel/gerar_dashboard.py` lê os mesmos + `tests/test_doc.py` (conta `def test_`)
  → `painel/dashboard.html`;
- `README §16` documenta geração e links.

## 5. Erros comuns (lições DE-18 F2 + DE-19 F1/F2)

| # | Erro | Correção |
|---|------|----------|
| 1 | Número digitado no HTML | Gerar tudo por código; colar log de leitura real em `validacao.logs` |
| 2 | CRLF quebra hash/determinismo | Todo `open(..., newline="")` leitura e escrita |
| 3 | `python3` fixo em teste/subprocess | `sys.executable` |
| 4 | CDN/fonte externa | Inline tudo; só `archives.gov` + `github.com` como `https://` |
| 5 | SVG decorativo sem números | `<title>` + `aria-label` com números reais por doc |
| 6 | Editar HTML à mão | Editar só o gerador e re-rodar |
