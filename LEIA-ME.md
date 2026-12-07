# Painel Bitcoin

Página com o preço do Bitcoin em R$ e US$, gráfico (24h, 7 dias, 30 dias e 1 ano),
status do alerta de movimento brusco (5% em 6h) e as notícias que podem mexer no preço.

- O preço vem ao vivo da CoinGecko, direto no navegador, e atualiza a cada minuto.
- As notícias e os dados de reserva são gerados pelo GitHub Actions a cada 30 min
  (`gerar_dados.py`), que também publica no GitHub Pages.
- A **carteira** não fica neste repositório: é digitada na página e salva só no aparelho.
  O botão "Copiar link com a carteira" gera um link com a quantidade no `#` do endereço
  (essa parte não é enviada ao servidor), para abrir já preenchido em outro celular.

Testar localmente:

```powershell
python gerar_dados.py
python -m http.server 8000 -d site
```

*Não é recomendação de investimento.*
