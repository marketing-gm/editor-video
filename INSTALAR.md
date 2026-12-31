# Instalação (instruções para o Claude)

Você está instalando o **Editor de vídeo do Grupo Mota** no computador de um empreendedor. Ele pode nunca ter usado um terminal. Faça você mesmo o que puder, um passo por vez, e diga em uma frase o que cada um faz.

## Regras
- Antes de instalar programas, mostre a lista do que falta e espere o "sim".
- Nunca apague nem sobrescreva arquivos da pessoa, nem uma skill que já exista com este nome sem mostrar o que muda.
- Não rode comandos com `sudo` sem explicar antes.
- A instalação só termina quando o teste do passo 6 passar. Se algo falhar, diga o quê, com o erro. Não diga que deu certo.
- Funciona no chat do Claude, no Cowork e no Claude Code. O que importa é você conseguir **rodar comandos e acessar uma pasta no computador da pessoa**. Se ainda não tiver esse acesso, peça. Não desista só porque a conversa começou no chat.
- Se não houver como acessar o computador, rode no seu próprio ambiente com os vídeos anexados à conversa. Avise antes que há limite de tamanho de arquivo e que a instalação pode não ficar guardada para a próxima vez.

## 1. Baixar a skill
**Fora do Claude Code** (chat ou Cowork): baixe o repositório em `<pasta de trabalho>/_ferramentas/editor-video` (a pasta de trabalho é a do passo 4; pergunte antes). Essa pasta é o `<skill>` deste guia: nos passos abaixo, use esse caminho no lugar de `~/.claude/skills/editor-video`. Depois gere o pacote, de dentro dela:

```bash
git archive --prefix=editor-video/ -o ../editor-video.zip HEAD
```

Peça para a pessoa enviar o `editor-video.zip` em **Personalizar > Skills > + > Enviar skill**, para o `/editor-video` ficar disponível nas próximas conversas (a execução de código precisa estar ligada).

**No Claude Code**, o destino é `~/.claude/skills/editor-video` (no Windows, `%USERPROFILE%\.claude\skills\editor-video`).

```bash
git clone https://github.com/marketing-gm/editor-video ~/.claude/skills/editor-video
```

Se já existir e for este repositório: `git -C ~/.claude/skills/editor-video pull`. Depois de atualizar, repita o `pip install` do passo 3 e o `instalar.py` do passo 4, que baixam só o que for novo.

## 2. Conferir o computador
Veja sistema, memória, espaço livre (pelo menos 10 GB), e se há `git`, Python 3.10+ e FFmpeg:

```bash
python3 --version
```

```bash
ffmpeg -version
```

No Windows, o comando costuma ser `python`.

## 3. Instalar o que falta (depois do "sim")
| Sistema | Comando |
|---|---|
| macOS | `brew install python ffmpeg git` (sem Homebrew, oriente a instalar em https://brew.sh) |
| Windows | `winget install Python.Python.3.12 Gyan.FFmpeg Git.Git` e reabrir o terminal |
| Linux (Debian/Ubuntu) | `sudo apt install python3 python3-venv ffmpeg git` |

Crie o ambiente Python dentro da skill:

```bash
python3 -m venv ~/.claude/skills/editor-video/.venv
```

```bash
~/.claude/skills/editor-video/.venv/bin/pip install -r ~/.claude/skills/editor-video/requirements.txt
```

No Windows, o Python do ambiente é `.venv\Scripts\python.exe` e o pip é `.venv\Scripts\pip.exe`.

## 4. Criar as pastas e baixar as fontes e o modelo do fundo
Pergunte onde a pessoa quer a pasta de trabalho. Sugira `~/EdicaoDeVideo` (no Mac, `~/Movies/EdicaoDeVideo`).

```bash
~/.claude/skills/editor-video/.venv/bin/python ~/.claude/skills/editor-video/scripts/instalar.py --pasta "PASTA_ESCOLHIDA"
```

Todos os itens devem aparecer como `OK`. O modelo que separa a pessoa do fundo é o [Robust Video Matting](https://github.com/PeterL1n/RobustVideoMatting) (GPL-3.0), baixado direto do autor. Depois grave `<skill>/perfis/config.json`:

```json
{ "pasta": "PASTA_ESCOLHIDA", "nome": "Nome da pessoa", "modelo_transcricao": "medium" }
```

Com menos de 8 GB de memória, use `small`. Com GPU NVIDIA e 16 GB ou mais, pode usar `large-v3`. Passe o valor em `transcrever.py --modelo`.

## 5. Conhecer a pessoa
Pergunte, uma coisa por vez:
1. **Perfil para o botão Seguir:** nome que aparece, @ e uma foto quadrada do rosto. Grave a foto em `<skill>/perfis/<apelido>.jpg` e crie `<skill>/perfis/<apelido>.json`:
   ```json
   { "nome": "Nome Sobrenome", "arroba": "@usuario", "foto": "<apelido>.jpg" }
   ```
   Se houver sócios ou outras pessoas que gravam, cadastre um arquivo para cada.
2. **Formato mais usado:** vertical, horizontal para Reels ou YouTube.
3. **Músicas e fotos:** peça para colocar em `musicas/` e `fotos/`. Avise que nenhuma música vem junto e que ela precisa ter direito de uso.
4. **Preferências** (ritmo, estilo favorito, o que nunca quer ver): anote em `aprendizados.md`.

A pasta `perfis/` é só dela: está no `.gitignore` e não vai para o GitHub.

## 6. Testar de ponta a ponta
Peça um vídeo de 20 a 60 s falando para a câmera, em `brutos/`. Rode o fluxo do `SKILL.md` inteiro. Na primeira transcrição, o modelo é baixado (precisa de internet e pode demorar).

Confira com a pessoa:
- [ ] a transcrição bate com a fala;
- [ ] os cortes não comeram o começo nem o fim de palavras;
- [ ] a voz está sincronizada com a boca;
- [ ] o texto não cobre o rosto e tem os acentos certos;
- [ ] o botão Seguir aparece com a foto e o @ certos.

## 7. Terminar
Diga, em destaque:

> Para editar, coloque o vídeo em `brutos/` e escreva para o Claude: **/editor-video**

Se o comando não aparecer na lista ao digitar `/`, peça para fechar e abrir o Claude.

## Problemas comuns
| Sintoma | O que fazer |
|---|---|
| `faster_whisper` não instala | Confira se o Python é de 64 bits; tente o Python 3.12 |
| Download do modelo ou das fontes falha | Rede ou proxy bloqueando `huggingface.co` ou `raw.githubusercontent.com` |
| Erro de CUDA na transcrição | Em `transcrever.py`, troque `device="auto"` por `device="cpu"` |
| Render lento | É normal ficar perto do tempo do vídeo ou acima. Rode em segundo plano |
