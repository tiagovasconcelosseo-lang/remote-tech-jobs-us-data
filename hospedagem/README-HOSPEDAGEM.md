# Hospedagem grátis — coletor a cada 15 min (GitHub Actions + Pages)

Sem servidor e sem custo: o GitHub roda `coletor/collect.py` a cada 15 minutos
e publica o `jobs.json` pronto. O app só baixa a lista pronta (com cache
limitado) — nenhuma coleta pesada no celular, nenhum token de IA na operação.

## Arquivos já prontos neste pacote
- `.github/workflows/collect-jobs.yml` — o agendamento (cron `*/15`) + publicação.
- `hospedagem/index.html` — página simples da branch de dados (crédito das fontes).
- `coletor/collect.py` + `coletor/companies.json` — o coletor e as empresas verificadas.

## Passo a passo (uma vez só, ~5 min)
1. Criar um repositório **público** no GitHub (ex.: `remote-tech-jobs-us`) e subir
   esta pasta inteira como raiz do repo.
   - Por que público: em repo público os minutos do GitHub Actions são ilimitados
     e grátis. Em repo privado a cota grátis (2.000 min/mês) não aguenta rodar a
     cada 15 min. A lista de vagas é pública de qualquer forma; nenhum dado
     pessoal ou chave vai no repo.
2. No repo: **Settings → Actions → General → Workflow permissions** →
   marcar **Read and write permissions** → Save. (É o que permite publicar a lista.)
3. Aba **Actions** → workflow **Coletar vagas (15 min)** → **Run workflow**
   (primeira coleta manual; cria a branch `data` com `jobs.json`, `new.json`,
   `history.json`). Conferir o resumo da execução: empresas ok, vagas, removidas
   por mais de 60 dias.
4. **Settings → Pages** → Source: **Deploy from a branch** → Branch: **`data`**,
   pasta **`/ (root)`** → Save.
5. URL final da lista (trocar USUARIO e REPO):
   - `https://USUARIO.github.io/REPO/jobs.json` ← o app baixa esta
   - alternativa sem Pages: `https://raw.githubusercontent.com/USUARIO/REPO/data/jobs.json`

## Como o app deve baixar (leve)
- Baixar `jobs.json` no máximo 1x a cada 15–30 min, com `If-None-Match`/ETag
  (o Pages responde 304 sem baixar de novo se nada mudou).
- Guardar só a última lista boa em cache (1 arquivo, poucos MB; comprimido
  via gzip do Pages é bem menor) e usar a lista embutida no app como reserva
  se estiver offline.
- `new.json` traz as vagas novas desde a coleta anterior (base p/ alerta por
  habilidade, sem custo de servidor).

## Regras que já estão no coletor
- Vaga com **mais de 60 dias sai sozinha** da lista (contagem em
  `expired_removed` no `jobs.json` e no resumo da execução), além de sair
  quando a empresa fecha a vaga.
- Se uma coleta vier vazia/quebrada, o workflow **não publica** por cima da
  lista boa anterior.
- Histórico limitado às últimas 200 coletas (arquivo leve).

## Avisos honestos
- O cron do GitHub pode atrasar alguns minutos em horário de pico; 15 min é o
  intervalo pedido, não garantia de relógio.
- Em repo público sem nenhuma atividade por 60 dias o GitHub pode pausar os
  agendamentos; como a branch `data` recebe commit a cada coleta com mudança,
  na prática segue rodando — vale conferir a aba Actions de vez em quando.
- Atualizar a lista de empresas de tempos em tempos:
  `python3 coletor/discover_companies.py` (testa cada slug na API pública e
  só mantém quem responde com vaga tech remota EUA).
