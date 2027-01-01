# Formato do plano.json

Fica em `projetos/<nome>/`. Caminhos de arquivo partem dessa pasta.

```json
{
  "video": "base.mp4",
  "palavras": "palavras-base.json",
  "saida": [1080, 1920],
  "cor": "neutro",
  "gancho_pb": { "fala": "já aconteceu com", "cor_em": 2.8 },
  "blocos": [
    { "y": 0.62, "linhas": [
      { "t": "Hoje eu vou contar", "e": "b" },
      { "t": "o faturamento", "e": "g", "entrada": "letras", "dx": 0.04 }
    ] }
  ],
  "apoio": [ { "arquivo": "../../fotos/loja.jpg", "fala": "primeira loja", "dur": 3, "onde": "quadro", "pb": true } ],
  "zoom": { "fala": "a lição é", "z": 1.13 },
  "musica": { "arquivo": "../../musicas/trilha.mp3", "abaixo_db": 13, "silencio": [12.4, 13.6], "virada": 31.0 },
  "cta": "apelido"
}
```

## Hora de cada item
`blocos`, `apoio`, `titulos`, `artes` e `zoom` aceitam `"fala": "trecho dito"` (o script acha a hora) ou `"em"` e `"ate"` em segundos. `dur` define a duração a partir da fala. Nos blocos, cada linha entra quando é dita; se o texto da tela for diferente da fala, use `"fala"` na linha.

## Campos
| Campo | Valores |
|---|---|
| `saida` | `[1080,1920]` ou `[1920,1080]`. Sem o campo, o tamanho do `base.mp4` |
| `cor` | `neutro` (padrão: pretos sem cor, pele quente), `filme`, `leve`, `nenhuma` |
| `gancho_pb` | começa em preto e branco. `ate` (segundos) ou `fala`: onde a cor começa a voltar; `cor_em`: segundo em que está normal (padrão: 1,2 s depois) |
| `lado_texto` | `direita` (padrão: esquerda no horizontal) |
| `escurecer_lado` | 0 a 1 |
| `sombra_texto` | 0 a 1 |
| linha `e` | `b`, `i`, `li`, `bi`, `g`, `serif`, `cond` |
| linha `entrada` | `lado`, `sobe`, `letras`, `surge`, `cai` |
| linha `escala`, `dx` | multiplica o tamanho; recuo em fração da largura |
| `legenda` | `pequena`, `azul`, `negrito`, `condensada`, `serifada`. Não use junto com `blocos` |
| `legenda_y` | altura, 0 a 1 |
| `trocar` | `{"como foi transcrito": "como escrever"}`, palavra por palavra |
| `destaque` | lista de palavras na cor do estilo |
| `apoio.onde` | `quadro` (sobre preto), `cartao`, `topo`, `cheia`. Imagem (JPG, PNG) ou vídeo (MP4, MOV), com `inicio` = segundo em que o vídeo começa |
| `titulos` | `t` (`\n` quebra linha), `y`, `e`, `caixa` (cor, ex. `"#c0182b"`) |
| `artes` | `fundo` (`papel` ou `escuro`), `texto`, `recorte` (PNG), `chave`, `chave_em` |
| `zoom` | objeto ou lista; `z`, `suave: true` para aproximar aos poucos |
| `quadro` | `faixa` (horizontal no meio de tela preta) ou `dois` (com `centros`, ex. `[0.25, 0.75]`) |
| `centro_x` | 0 a 1: onde recortar quando o formato muda |
| `cta` | Orgânico: apelido em `<skill>/perfis/`. Tráfego pago: objeto com `tipo: "anuncio"`, `titulo` (`\n` quebra linha) e `acao`; opcionais `apoio`, `cor` (ex. `"#FFD400"`), `logo` (PNG), `dur` (3 s), `base` (0,655 da altura no vertical), `seta: false` |
| `cta_em` | hora de entrada em segundos. Padrão: 1,7 s antes do fim no orgânico, 3 s no anúncio |
