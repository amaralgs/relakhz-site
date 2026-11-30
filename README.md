# Relakhz Studios — site

Site estático do selo Relakhz Studios (`relakhz.werker.com.br`): inglês na raiz, português em `/pt/`.
Gerado por `tools/build.py` (Python, sem dependências no navegador). Desenho e plano:
`../Relakz Studios/docs/superpowers/specs/` e `.../plans/`.

## Gerar e testar
```bash
PY="../Relakz Studios/scripts/.venv/bin/python"
"$PY" tools/build.py                      # escreve as páginas, sitemap, llms.txt, assets/goals.css
"$PY" -m pytest -q -p no:cacheprovider tools/tests
node --test "tools/tests/js/*.test.mjs"   # lógica do player
python3 -m http.server 8000               # ver em http://localhost:8000
```
O catálogo vem de `../Relakz Studios/catalog_tracker.csv` (ou da variável `RELAKHZ_TRACKER`).

## Sessões de áudio
Geradas no projeto Relakz Studios, direto para cá:
`scripts/.venv/bin/python scripts/relakhz.py sessions --out-dir ../relakhz-site/assets/sessions`.
`assets/sessions/` está no `.gitignore`: **os MP3 só entram no repositório público depois da escuta aprovada**
(`HUMAN_ACTIONS.md` do Relakz Studios). Sem MP3 — ou enquanto o git ignora `assets/sessions/` —, as páginas saem no modo "em breve" (player
desabilitado). Para ver as sessões localmente: `python tools/build.py --preview-sessions` (e rode de novo sem
a flag antes de commitar; um teste vigia que as páginas só citem MP3 versionados).

## Nos lançamentos
Preencher `data/links.json` (só URLs `https://`; vazio = "em breve") e rodar `tools/build.py`.

## Publicar (passos do dono)
Criar o repositório `amaralgs/relakhz-site`, enviar, ativar Pages e HTTPS e apontar `relakhz` no DNS de
`werker.com.br` (CNAME), como nos outros subdomínios.
