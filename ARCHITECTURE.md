# AI Avatar — arquitetura

Objetivo: um backend que mantém um avatar de IA com um **rosto sintético
fixo** (nunca a imagem real do usuário), aprende voz e estilo de fala a
partir de vídeos de referência, e gera novos vídeos falados com esse mesmo
avatar — evoluindo para geração autônoma de vídeos.

## Por que integrar um provider de terceiros em vez de treinar um modelo próprio

Gerar um rosto sintético consistente + sincronia labial + clonagem de voz do
zero é um projeto de meses (modelos de difusão com preservação de
identidade, talking-head synthesis, TTS, GPUs, datasets). Providers
comerciais (HeyGen, D-ID, Synthesia) já resolvem isso via API. Por isso o
código usa uma interface `AvatarProvider` plugável — `providers/heygen.py`
é a implementação de referência, mas trocar de provider é isolado a um
arquivo.

## Como a consistência do rosto é garantida

O rosto é gerado **uma única vez**, a partir de uma descrição textual (não
de uma foto do usuário — `provider.create_synthetic_face(description)`).
O `avatar_id` retornado é persistido em `.avatar_state.json`
(`ai_avatar/state.py`). Toda chamada de geração de vídeo posterior reutiliza
esse `avatar_id`; o caminho de código que cria um rosto novo só roda se o
arquivo de estado ainda não existir (`ensure_avatar`). O mesmo vale para a
voz clonada (`voice_id`).

## "Aprender com vídeos"

Como o rosto nunca deve vir do usuário, "aprender" aqui significa extrair
**voz** (para clonagem) e **estilo/tópicos de fala** (via transcrição) dos
vídeos de referência — não treinar um modelo de rosto sobre eles. Isso é
feito em `ai_avatar/ingest.py`: extrai o áudio do vídeo (`ffmpeg`) e
transcreve (interface plugável, implementação de referência via API de
transcrição). O texto transcrito fica no estado como corpus de estilo.

## Fluxo

1. `POST /avatar/setup` — cria (ou reutiliza, se já existir) o rosto
   sintético e, se um áudio de referência for enviado, a voz clonada.
2. `POST /avatar/ingest` — recebe um vídeo de referência, extrai áudio +
   transcrição, acumula no corpus de estilo do avatar.
3. `POST /avatar/generate` — gera um vídeo novo a partir de um roteiro,
   sempre com o `avatar_id`/`voice_id` persistidos.
4. `GET /avatar/status` — estado atual do avatar e job de geração.

## Roteiro para autonomia total

Com transcrições suficientes ingeridas, roteiros de novos vídeos podem ser
rascunhados automaticamente (ex.: um LLM usando o corpus de estilo como
referência) e enviados direto para `/avatar/generate` — fechando o loop até
"a IA cria os vídeos sozinha". Isso não está implementado ainda porque
depende de haver vídeos de referência reais (ver próximos passos).

## Próximos passos / o que falta para rodar de verdade

- Conta e API key no provider escolhido (`HEYGEN_API_KEY` no `.env`).
- **Os endpoints em `providers/heygen.py` seguem o formato conhecido da API
  v2 da HeyGen, mas não puderam ser confirmados contra a documentação atual
  nesta sessão (acesso de rede bloqueado para domínios externos).
  Confirme os paths/payloads exatos em https://docs.heygen.com antes de
  usar em produção.**
- `ffmpeg` instalado no ambiente que rodar `ingest.py`.
- Vídeos de referência reais para ingestão (ainda não fornecidos).
- Definir a descrição textual do rosto sintético (idade, estilo, etc.) —
  hoje é um parâmetro de entrada do `/avatar/setup`, não fixo no código.
