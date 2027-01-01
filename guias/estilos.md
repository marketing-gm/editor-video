# Os dez estilos

Um estilo por vídeo e no máximo uma cor de destaque. O conteúdo decide.

| Estilo | Quando usar | Como fazer no plano |
|---|---|---|
| **Pilha** | Horizontal no Reels; ideia forte com prova e história. Preferido para horizontais | `blocos` em pilha, só branco, apoio em quadro arredondado, um zoom |
| **Colagem** | Explicar conceito, lição, livro | `legenda: pequena` e `artes` com marca-texto amarelo |
| **Perfil** | Contar a história de outra pessoa, ou defender uma tese em partes | `legenda: azul` com `destaque`, apoio com `onde: topo` ou `cheia`, troca a cada 2 s. Ver "Perfil, em detalhe" |
| **Empresa** | História de empresa, nomes e valores | `legenda: azul`, apoio com `onde: topo` |
| **Perguntas** | Perguntas e respostas curtas | `legenda: negrito`; a melhor resposta abre o vídeo |
| **Dois quadros** | Entrevista com duas pessoas | `quadro: dois`, pergunta fixa em `titulos` com caixa vermelha |
| **Faixa** | Trecho de podcast horizontal | `saida` vertical, `quadro: faixa`, legenda na barra preta, chamada para o episódio no fim |
| **Uma ideia** | Uma frase forte, 15 a 25 s | Manchete serifada nos primeiros 5 s, `legenda: condensada`, palavra-chave enorme |
| **História de vida** | Família, trajetória, emoção | `legenda: serifada` com dourado, fotos com `onde: cartao` |
| **Livros** | Indicação de livro, produto ou lista | `legenda: negrito`, capas com `onde: cartao`, uma por citação |

## Pilha (texto)
- A fala inteira na tela, em blocos de cerca de 5 palavras e 1,5 s. Cada bloco é uma pilha de 1 a 4 linhas.
- Cada linha é um pedaço natural da frase. Não separe artigo do substantivo.
- Só uma linha grande (`g`) por bloco, na palavra que carrega o sentido: número, verbo forte ou contraste. Bloco de passagem não tem `g`.
- Varie: `b` na maioria, `i` ou `li` para comentário, `bi` para ênfase. Não repita a mesma combinação em blocos seguidos.
- Entradas: `lado` é a mais usada; `sobe` e `letras` nas linhas de apoio; `surge` às vezes; `cai` no máximo duas vezes por vídeo.
- Mude a altura (`y`) entre blocos, de 0,10 a 0,55 no horizontal, e o recuo (`dx`) entre linhas.
- No vídeo em pé, abre em preto e branco e volta à cor no fim do gancho (`gancho_pb`).
- Só branco. Sem emoji, caixa ou cor. Nunca sobre o rosto. Pessoa à esquerda: `"lado_texto": "direita"`.

## Legendas (outros estilos)
- Marque de 1 a 2 palavras fortes por frase em `destaque`.
- Fundo ou roupa clara: `"sombra_texto": 0.8`.
- `titulos` e legenda em alturas diferentes, nunca um sobre o outro nem sobre o rosto.

## Perfil, em detalhe
- Legenda de 1 a 4 palavras com a palavra forte em azul na mesma linha; 4 a 5 frases fortes em azul serifado grande, com a imagem escurecida; tela dividida, com apoio em cima, rosto embaixo e legenda em faixa azul na emenda; música 20 dB abaixo.
- Apoio em tela cheia: escuro, com moldura preta macia.
- A frase forte escurecida e a faixa azul na emenda não estão prontas nos scripts: escreva um script próprio em `projetos/<nome>/` e teste em um trecho curto.

## Artes de colagem
- 4 a 6 artes por 30 s, de 1,2 a 2 s cada, 20 a 40% do vídeo. Alterne papel e escuro.
- O texto pequeno repete a fala e a palavra-chave aparece na hora em que é dita (`chave_em`).
- O recorte sai do próprio vídeo ou das fotos (PNG sem fundo). Não altere rosto nem corpo e não ponha na mão da pessoa algo que ela não segurou.
- Abraço, piada, emoção e despedida ficam no vídeo real.
