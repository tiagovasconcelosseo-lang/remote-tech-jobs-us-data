# Coletor — vagas remotas tech EUA direto das empresas
- Fontes: APIs públicas sem chave de Greenhouse, Lever e Ashby (sistemas que as empresas usam).
- **500 empresas verificadas** em `companies.json` (306 Greenhouse, 162 Ashby, 32 Lever):
  cada slug foi testado na API pública e só entrou quem respondeu com vaga tech
  remota elegível EUA. Reserva verificada (840 empresas) em `companies-verified-pool.json`.
  Para refazer/atualizar: `python3 coletor/discover_companies.py` (candidatas da lista
  aberta CC BY 4.0 github.com/dougal-paw/ats-job-boards + teste direto em cada API).
- Roda a cada 15 min no GitHub Actions (grátis, ver `../hospedagem/README-HOSPEDAGEM.md`):
  `python3 coletor/collect.py` (~3,5 min p/ 500 empresas, sem IA/token).
- Filtro por regra: remoto + elegível EUA + tecnologia. Salário extraído como fato;
  descrição NÃO é copiada.
- **Regra dos 60 dias:** vaga com mais de 60 dias sai da lista automaticamente
  (contagem em `expired_removed`), além de sair quando a empresa fecha a vaga.
  Data usada: a publicada pelo ATS (Greenhouse só expõe `updated_at`).
- Gera `app/www/jobs.json` (lista) e `coletor/new.json` (vagas novas desde a última
  coleta, para alerta por habilidade). Histórico limitado a 200 coletas.
- Última coleta real (2026-12-18 noite BRT): 500/500 empresas responderam, 3.709 vagas,
  2.374 com salário (64%), 863 removidas por >60 dias, jobs.json 1,17 MB (174 KB gzip).
- Crédito da fonte no app, link direto de candidatura na empresa, remoção rápida a pedido.
