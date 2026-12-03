# Instalação

A versão declarada nos manifestos e no inventário é preparada como quatro pacotes independentes. A fonte conserva o nome legado `plugin-gabinete`; cada pacote tem raiz `gabinete`, versão coerente e somente o manifesto do host escolhido.

## Pacotes esperados

```text
<saida>/codex/gabinete-digilex/
<saida>/claude/gabinete-digilex/
<saida>/cursor/gabinete-digilex/
<saida>/antigravity/gabinete-digilex/
<saida>/receipts/
```

Escolha somente a pasta do host correspondente. Não copie `receipts/` para o plugin: cada recibo fica fora do pacote para não participar do próprio hash. Ele registra o hash da allowlist de origem e o SHA-256 de todo arquivo materializado.

## Conferir antes de instalar

O checker aceita a raiz do pacote como primeiro argumento. `--vault` precisa apontar explicitamente para a raiz do vault (com `02 - Magistratura`) ou, na nuvem, a raiz do clone; sem esse argumento, o checker certifica apenas a parte autocontida e declara a limitação.

```bash
python3 scripts/checar_plugin.py <pacote>/gabinete --vault <raiz-do-vault>
```

O validador da skill de sistema `plugin-creator` confere o contrato Codex:

```bash
python3 ~/.codex/skills/.system/plugin-creator/scripts/validate_plugin.py <saida>/codex/gabinete-digilex
```

Quando PyYAML estiver disponível, rode também o `quick_validate.py` de `skill-creator` sobre todas as pastas de skills. Claude Code e Cursor mantêm seus manifestos próprios; a ausência do manifesto Codex nesses dois pacotes é intencional.

## Instalar

Instalação, ativação e piloto são operações posteriores. Use o mecanismo nativo do host sobre a raiz `gabinete` já validada. Preserve a fonte e os recibos; não use sincronização destrutiva para transformar uma pasta ativa em pacote.

Abra uma sessão nova depois da instalação para recarregar o catálogo de skills. O adaptador materializado em `referencias/ambiente.md` descreve a operação local de entrega daquele host e não contém regra jurídica.

Instale também a skill `humanizer` no host, em `~/.claude/skills/humanizer/`, `~/.codex/skills/humanizer/` ou `~/.cursor/skills/humanizer/`. As skills que entregam texto a acionam pela fase de `referencias/fase-final-de-prosa.md` e param com aviso quando ela não está instalada.


## Nuvem (clone do repositório do acervo)

Agentes Claude/Codex/Cursor na nuvem clonam o repositório privado do acervo. A raiz do clone **já é** o acervo (`Entregas/`, `biblioteca-modelos/`, `plugin-gabinete/`, …); não há `02 - Magistratura` acima dela nem pasta pessoal do magistrado.

1. Exporte `GABINETE_ROOT` para a raiz do clone, ou confie em `plugin-gabinete/scripts/gabinete_paths.py` (usa `git rev-parse --show-toplevel`).
2. No Claude Code, carregue o marketplace local do plugin:
   ```bash
   # a partir da raiz do clone
   claude plugin marketplace add ./plugin-gabinete
   claude plugin install gabinete-digilex@gabinete-digilex
   ```
   Se a sessão já tiver o repositório como workspace, leia também `AGENTS.md` e `CLAUDE.md` na raiz: eles apontam as skills em `plugin-gabinete/skills/`.
3. Recursos só do Mac (SSD, OneDrive, autos reais) ficam indisponíveis — ver `referencias/raiz-do-gabinete.md`.
4. O checker na nuvem certifica a parte autocontida sem `--vault`. Para integrar o acervo do próprio clone:
   ```bash
   python3 plugin-gabinete/scripts/checar_plugin.py plugin-gabinete --vault .
   ```
   Aqui `--vault .` é a raiz do clone (layout plano). No Mac vault, `--vault` continua apontando para a pasta que **contém** `02 - Magistratura`.

## Para quem mantém a fonte

O construtor e a allowlist ficam somente na fonte, fora das distribuições. O diretório de saída deve não existir; a materialização nunca instala, ativa ou publica o resultado.

```bash
python3 scripts/build_distribution.py --output-dir /tmp/gabinete-dist
```

Para gerar apenas alguns hosts, repita `--target` com `codex`, `claude`, `cursor` ou `antigravity`.

## Piso do Python

Os scripts mantêm compatibilidade com Python 3.9. A suíte completa usa ambiente recente com as dependências de teste:

```bash
cd scripts && uv run --python 3.13 --with pytest --with pypdf python -m pytest -q
```

O divisor de PDF (`scripts/fracionar_pdfs.py`) depende de `pypdf`. Com `uv`, ela vem num ambiente temporário a cada execução: `uv run --with pypdf python3 scripts/fracionar_pdfs.py ...`. Sem `uv`, use um Python que já tenha a biblioteca ou instale-a com `pip install --target` numa pasta temporária fora do vault, conforme `referencias/fracionamento-de-autos.md`. Não se cria `.venv` dentro do plugin.
