# Bot NBA

Bot interativo para fãs da NBA usando `discord.py` e a API `balldontlie`.

## Por que `balldontlie`

- Cobre `teams`, `players`, `games`, `stats` e `standings` em um único provedor.
- Tem documentação oficial atualizada.
- Permite cair para dados recentes quando médias de temporada não estiverem disponíveis no plano da conta.

## Estrutura

```text
src/
  bot.py
  config.py
  commands/
  services/
  utils/
```

## Requisitos

- Python 3.11+
- Token do Discord
- Chave da API `balldontlie`

## Configuração

Crie um arquivo `.env` na raiz:

```env
DISCORD_TOKEN=seu_token_do_discord
BALLDONTLIE_API_KEY=sua_chave_balldontlie
DISCORD_GUILD_ID=opcional_para_sync_rapido
```

## Instalação

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Execução

```bash
python -m src.bot
```

## Comandos

- `/time [nome]`
- `/jogador [nome]`
- `/jogos [data]`
- `/estatisticas [jogador] [temporada]`
- `/ranking`
- `/quiz`

## Tratamento de erros

- jogador não encontrado
- time não encontrado
- API fora do ar
- data inválida
- token ausente

## Observações

- `/estatisticas` tenta médias de temporada primeiro e faz fallback para últimos jogos.
- `/ranking` depende da disponibilidade da rota na sua conta da API.
