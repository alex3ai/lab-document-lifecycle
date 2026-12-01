# Fontes — DE-19 Gestão de documentos (F1)

> Acesso: 2026-12-01. Todos os 6 documentos são domínio público federal dos EUA
> (obras do governo federal, 17 U.S.C. §105, mais documentos dos séc. XVIII/XIX).
> Sem PII. Hashes e linhas medidos por execução real em `/workspace`.

| # | doc_id | URL archives.gov | sha256 completo | linhas | bytes |
|---|---|---|---|---|---|
| 1 | `bill_of_rights_1789` | https://www.archives.gov/founding-docs/bill-of-rights-transcript | `d3df52fcc37a0fdd24ba9b63d1c14622f807a0b4631921cb583f419e023f6c78` | 21 | 5181 |
| 2 | `declaration_independence_1776` | https://www.archives.gov/founding-docs/declaration-transcript | `4996612f5d7183af918fff48573f6a38ace953ebeefb773b6cdaf2f59ffa38ca` | 104 | 9151 |
| 3 | `emancipation_proclamation_1863` | https://www.archives.gov/exhibits/featured-documents/emancipation-proclamation | `5615c796bad8928cd6b5ba2bff183dab874874d02362e4ba93baf4bf680855dd` | 14 | 4319 |
| 4 | `amendment_19_1920` | https://www.archives.gov/exhibits/featured-documents/19th-amendment | `5d0d704603aa86a0a75db0261b7616ff8e7b396b61f98a90f368eb9a11e1c923` | 4 | 622 |
| 5 | `constitution_1787` | https://www.archives.gov/founding-docs/constitution-transcript | `ae7173998351ea4da220500acbaca35a2723782dcd71227e4b4d4298f8e50a5e` | 168 | 27045 |
| 6 | `monroe_doctrine_1823` | https://www.archives.gov/exhibits/american-originals/monroe-doctrine | `c9b4275af9a0c298a0200cd0e62473022d77aebfe8b5ab55085906b67a169d6d` | 4 | 5749 |

Verificação: `sha256sum corpus_fonte/*.txt` e `wc -l corpus_fonte/*.txt`
reproduzem exatamente os valores acima (prefixos citados no briefing conferem).

## Nota honesta de extração

- Conteúdo = transcrito da página de cada URL acima (texto corrido do documento
  histórico), com boilerplate de navegação do site removido pelo orquestrador
  antes da entrega em `/workspace/corpus_fonte/`.
- Arquivos normalizados: LF, UTF-8 sem BOM.
- `monroe_doctrine_1823.txt` tem 4 parágrafos longos (4 "linhas" no `wc -l`);
  contagem de linhas não reflete parágrafos curtos — métrica parcial honesta,
  o conteúdo integral está preservado (5749 bytes, sha `c9b4275a…`).
- URLs declaradas por conhecimento do catálogo archives.gov + hashes medidos
  localmente; nenhuma rede externa foi acessada na execução (proibido pelo briefing).
  Slugs `19th-amendment` e `american-originals/monroe-doctrine` são os padrões do
  catálogo exhibits — parcial honesto: o caminho exato do exhibit pode variar
  com reorganizações do site, mas o transcrito corresponde ao documento histórico.
- Licença: domínio público federal — uso livre, sem restrição.
