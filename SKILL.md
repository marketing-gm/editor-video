---
name: editor-video
description: "Editor de vídeo do Grupo Mota para perfil pessoal de empreendedores: do bruto ao arquivo pronto para postar (cortes com aprovação, fala em 1.1x, dez estilos de texto, imagens de apoio, música e CTA no fim: seguir no orgânico, objetivo do anunciante no tráfego pago). Use em /editor-video, quando pedirem para editar um vídeo, Reels ou YouTube do próprio perfil, instalar ou configurar o editor, ou montar um fluxo de edição próprio."
---

# Editor de vídeo do Grupo Mota

Edita o vídeo de perfil pessoal de um empreendedor, do arquivo bruto ao arquivo pronto para postar. A pessoa não usa programa de edição: ela assiste ao vídeo pronto e pede ajustes no chat.

Fale em português simples, com frases curtas.

## Qual caminho seguir
| Situação | O que fazer |
|---|---|
| Primeira vez, ou falta algo no ambiente | Siga `INSTALAR.md` |
| Editar um vídeo | Siga as etapas abaixo |
| "Quero um fluxo só meu" ou `/editor-video personalizar` | Leia `personalizar/ROTEIRO.md` (os caminhos dele partem da pasta `personalizar/`) |

`<skill>` é a pasta deste arquivo. Se a skill foi carregada da conta da pessoa (chat ou Cowork), `<skill>` é a cópia no computador dela, em `<pasta de trabalho>/_ferramentas/editor-video`: use os scripts, perfis e fontes de lá. Se não tiver acesso à pasta, peça. A **pasta de trabalho** está em `<skill>/perfis/config.json` (padrão `~/EdicaoDeVideo`). Se esse arquivo não existir, a instalação não terminou.

| Pasta de trabalho | Conteúdo |
|---|---|
| `brutos/` | Gravações. Nunca mover, renomear nem apagar |
| `fotos/` | Fotos e vídeos próprios para as imagens de apoio |
| `musicas/` | Trilhas escolhidas pela pessoa |
| `projetos/<nome>/` | Trabalho de cada vídeo |
| `exportados/` | Vídeos prontos |
| `aprendizados.md` | Ajustes que a pessoa pediu. Leia sempre |

Tudo roda no computador da pessoa. Não envie o vídeo para a nuvem.

## Começo
1. Ache o vídeo: o que a pessoa citou ou o mais novo de `brutos/`. Se a pasta estiver vazia, peça o vídeo.
2. Confira duração, posição (em pé ou deitado) e se há áudio. Veja alguns quadros: de que lado a pessoa está e onde sobra espaço.
3. Escolha o formato e diga qual escolheu:
   - **Horizontal para o Reels:** 25 a 60 s.
   - **Vertical:** texto centralizado abaixo do rosto e zoom alternado.
   - **YouTube horizontal** (1 a 10 min): sem legenda contínua; texto grande só nos pontos principais.
4. Crie `projetos/<nome>/`. Se já existir, veja o que está pronto e continue dali.
5. Escolha o estilo em `guias/estilos.md`. Se a pessoa não disse qual, transcreva primeiro, escolha pelo conteúdo e diga em uma linha o porquê. Não caia sempre no mesmo.

6. **Pergunte antes de editar**, tudo na mesma mensagem, só o que o pedido ainda não respondeu:
   - "Este vídeo é para conteúdo orgânico ou para tráfego pago?"
   - Se for tráfego pago: "O que a pessoa deve fazer depois de ver o anúncio (chamar no WhatsApp, se inscrever, agendar, comprar) e qual botão o anúncio vai ter?"
   - "Como você quer o fundo atrás da pessoa: normal, desfoque leve, médio ou forte?"

   Espere a resposta. Nunca desfoque sem a pessoa pedir e nunca suponha que é orgânico. Enquanto espera, pode transcrever e montar a lista de cortes.

Os comandos abaixo rodam dentro de `projetos/<nome>/`, com o Python do ambiente e os scripts de `<skill>/scripts/`.

## 1. Transcrever
`transcrever.py BRUTO palavras.json`. Leia a fala inteira.
- Corrija nomes próprios só no texto que vai para a tela (`trocar`, no plano), não no `palavras.json`.
- "Nota de edição: ... fim da nota" é instrução falada. Cumpra e tire o trecho.
- Se passar de 60 s e for para o Reels, proponha o melhor trecho: frase curiosa, prova, história própria, virada e conclusão.

## 2. Cortes, com aprovação
1. `cortar.py propor palavras.json cortes.json`. Tire o que for engano: "é" do verbo ser não é hesitação, e repetição pode ser ênfase.
2. Acrescente erros, frases recomeçadas e notas faladas, editando `manter` no `cortes.json`.
3. Mantenha de 0,7 a 1,1 s de respiro depois de número ou frase forte. O resto fica apertado. Ao propor versão curta, não tire os exemplos concretos da fala: são eles que provam a ideia.
4. Mostre a lista (tempo, trecho, motivo e duração final já em 1.1x) **junto com o plano visual** e **espere a aprovação antes de cortar**. A pessoa aprova tudo de uma vez.
5. `cortar.py aplicar BRUTO cortes.json base.mp4 palavras-base.json` (`--vertical` para sair em 9:16).
6. **Velocidade 1.1x em todo vídeo.** O `aplicar` acelera imagem e fala juntas, sem mudar o tom da voz. Não acelere de novo e nunca acelere a música. `--vel 1` só se a pessoa pedir.
7. **Fundo**, conforme a resposta. Normal: não faça nada. Se a pessoa disser só "desfocado", use `medio`: o forte costuma parecer falso. Nos outros:
   - `fundo.py base.mp4 base-fundo.mp4 --nivel leve --quadros 2,8,15` (ou `medio`, `forte`). Olhe os quadros: cabelo, mãos e o que a pessoa segura precisam ficar nítidos.
   - Cadeira aparecendo atrás da pessoa: o desfoque falha no contorno dela. Se ela for escura e o fundo claro, acrescente `--cadeira` e confira as bordas em vários quadros. Em outra combinação, teste o nível leve e avise se ainda falhar.
   - Rode sem `--quadros` e use `"video": "base-fundo.mp4"` no plano. É lento, perto de 10 s por segundo de vídeo: em vídeo longo, use `--parte 1/4` a `4/4` e depois `--juntar 4`.

## 3. Plano visual
Escreva o `plano.json` (formato em `guias/plano.md`). Tempos são sempre do vídeo cortado e acelerado.

**Gancho**
- No estilo pilha, o vídeo em pé abre em preto e branco e a cor volta aos poucos no fim da frase de abertura: `"gancho_pb": {"fala": "últimas palavras do gancho", "cor_em": 2.8}`. Nos outros estilos, use quando o vídeo abre no rosto e a abertura não tem efeito próprio.
- Use os tempos do fim da fala do gancho: a cor começa a voltar cerca de 1,2 s antes de ele terminar. Não repita o efeito no meio do vídeo. Se a primeira frase não prende, proponha outra para abrir.

**Imagens de apoio**
- No estilo pilha: 20 a 35% do tempo, de 2 a 7 s cada, em quadro arredondado sobre preto.
- Entram quando a pessoa cita nome, número, lugar, o próprio passado ou uma imagem concreta ("montanha", "andar para frente"). Em opinião e conclusão, fica o rosto.
- Só material próprio, de `fotos/`, ou licenciado. Não baixe imagens de atletas, TV ou filmes.
- Faltou material próprio: use vídeo de banco gratuito, com licença para uso comercial (Pexels, Pixabay). Ache o número na busca da web e rode `broll.py baixar`, `ver` e `tratar`, que deixa o vídeo na mesma cor do principal. Guarde o endereço de cada um e informe na entrega.
- Escolha a imagem pelo sentido da frase: "andar para frente" pede estrada, "desandar" pede dominó caindo, "topo" pede montanha. Nada de aperto de mão ou gráfico genérico. De 4 a 6 por minuto, de 1,3 a 3,5 s, só enquanto a frase dura.
- Pessoa reconhecível de banco de imagens só em fala positiva, nunca em fala sobre erro, doença ou fracasso.
- Confira a cor de cada um ao lado de um quadro do vídeo: céu branco que ficou rosa ou verde precisa de `--temp` mais perto de 6500 e `--sat` menor. Texto sobre parte clara: `--pe 0.4`.

**Câmera**
- Pilha: parada, com um único zoom seco (1,13) onde começa a conclusão, até o fim.
- Vertical e YouTube: `zoom` em lista, alternando 1 e 1,08 a 1,24 nos cortes e trocas de frase. Confira se ninguém sai do quadro.

**Cor e som**
- `neutro` é o padrão: contraste de cinema, pretos sem cor e pele quente. `filme` esfria as sombras e pode parecer esverdeado; use só se a pessoa pedir. Nunca duas cores diferentes no mesmo vídeo. Fundo claro atrás do texto: `escurecer_lado` de 0,4 a 0,75.
- Música de `musicas/`, 10 a 16 dB abaixo da voz (estilo perfil: 20 a 28). Sem música, entregue sem e avise.
- `silencio`: um só, no dado ou na frase mais forte. `virada`: onde começa a lição.
- O vídeo termina na última palavra, sem vinheta.

## 4. CTA no fim
O destino do vídeo decide o CTA. Um vídeo tem só um.

### Orgânico: seguir
O vídeo termina com o perfil de quem aparece e o toque no botão Seguir: `"cta": "<apelido>"`, um arquivo de `<skill>/perfis/`.
- Saiba quem é pelo pedido, pelo nome do arquivo ou pela fala. Se não estiver claro, ou se houver mais de uma pessoa cadastrada no vídeo, pergunte. Não decida pela aparência.
- O modelo fica como está: centro-baixo, base a 75% da altura, vídeo em movimento atrás, clique em meio segundo, 1,7 s no total. Sem tela final separada nem fundo muito desfocado: fica com cara de anúncio.
- A legenda some nesse trecho. Se a última frase precisar ser lida, ou se o cartão cobrir um rosto, deixe mais imagem no fim do corte ou ajuste `cta_em`.
- Pessoa sem cadastro: peça a foto e o @ (`INSTALAR.md`, passo 5). Sem isso, entregue sem o botão e avise.

### Tráfego pago: o objetivo do anunciante
Nunca peça para seguir. O CTA leva para a ação que o anunciante disse:

```json
"cta": { "tipo": "anuncio", "titulo": "Quer um plano de\nestudo só seu?", "apoio": "Fale hoje com a nossa equipe", "acao": "Toque em Saiba mais" }
```

| Objetivo | `titulo` (exemplo de caminho) | `acao` |
|---|---|---|
| Conversa no WhatsApp | A dúvida ou o desejo que a conversa resolve | Toque em Enviar mensagem |
| Cadastro ou inscrição | O que a pessoa garante ao se inscrever | Toque em Cadastre-se |
| Visita ou reunião | O que ela vai conhecer ou decidir | Toque em Agendar |
| Venda | O resultado do produto, com a oferta real | Toque em Comprar agora |
| Site ou página | O que ela encontra lá | Toque em Saiba mais |

- `titulo`: 1 ou 2 linhas curtas, ligadas ao assunto do vídeo. Um pedido só. `apoio` é opcional e responde à principal dúvida.
- `acao` repete o nome do botão que o anúncio terá na plataforma. Se a pessoa não souber, use "Toque em Saiba mais" e avise que o botão precisa ser o mesmo.
- Só prometa preço, prazo, vaga ou garantia que o anunciante informou. Mostre o texto junto com a lista de cortes, para aprovar tudo de uma vez.
- `cor` da faixa e `logo` (PNG) são da marca, se a pessoa enviar.
- Dura 3 s, com o vídeo em movimento atrás e tudo acima dos 35% de baixo da tela, que a interface do anúncio cobre. Escolha um final em que o texto não cubra o rosto, ou deixe mais imagem no fim do corte.
- A faixa não é um botão e não recebe clique: a Meta não aceita anúncio que mostra função que não existe. Não desenhe botão falso, cursor nem tela de WhatsApp.

## 5. Conferir antes de renderizar
1. `montar.py plano.json --tempos`: resolva todos os avisos.
2. `montar.py plano.json --quadros 2,7,12,...` em 6 a 10 tempos: um por tipo de bloco, cada arte, cada apoio, o zoom e o CTA. **Olhe os quadros** (pasta `quadros/`): texto longe do rosto, legível, escrito certo, dentro da tela.
3. Corrija e repita só os quadros afetados.

## 6. Renderizar e entregar
1. `montar.py plano.json montado.mp4`. Vídeo longo: rode em segundo plano.
2. `som.py plano.json montado.mp4` (`--faixas` cria também a versão 9:16 de um horizontal). Copie o resultado para `exportados/`.
3. Confira: duração, volume perto de -14 LUFS, início e fim da fala inteiros, alguns quadros.
4. Entregue com uma linha sobre o que foi feito e só as dúvidas reais, como a grafia de um nome.

Nunca publique o vídeo. Quem posta é a pessoa.

## Ajustes
- A pessoa cita o tempo e o que quer. Mude só aquilo, confira os quadros daquele ponto e gere nova versão. Os scripts nunca sobrescrevem (`-v2`, `-v3`).
- Pedido só de som: rode apenas o `som.py`.
- Se valer para os próximos vídeos, anote em `aprendizados.md` com a data.
- A pessoa pode pedir uma etapa só: "só os cortes", "refaça as legendas", "troque a música".
- Recurso que os scripts não têm (recorte de pessoa, desenho animado, câmera que segue o rosto): escreva um script novo em `projetos/<nome>/`, teste em um trecho curto e avise. Não altere rosto nem corpo de ninguém.
