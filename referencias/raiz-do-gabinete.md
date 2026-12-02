# Raiz do gabinete (`GABINETE_ROOT`)

Todos os caminhos operacionais deste plugin são relativos à raiz do acervo de magistratura.

## O que é a raiz

| Ambiente | Raiz |
|---|---|
| Override explícito | `$GABINETE_ROOT` |
| Clone de repositório do acervo (Claude/Codex/Cursor na nuvem) | raiz do repositório (`git rev-parse --show-toplevel`) |
| Máquina do magistrado | caminho gravado em `~/.config/gabinete/raiz` pela skill `gabinete-configurar` |

A resolução mora em `../scripts/gabinete_paths.py`. Skills e scripts devem preferir caminhos relativos a essa raiz: `Entregas/<CNJ>/`, `biblioteca-modelos/`, `legislacao/`, `assessores-ia/`, `jurisprudencia/`, `plugin-gabinete/`.

A forma legada `02 - Magistratura/…` só faz sentido quando o diretório de trabalho é a raiz do vault (pai de `02 - Magistratura`). No clone da nuvem essa pasta intermediária **não existe**.

## Indisponível na nuvem

Trate como ausente e continue com o que o repositório trouxer; não invente caminho local:

- sessão autenticada do PJe no navegador (`gabinete-pje-preparar`);
- pasta temporária em volume local (SSD externo);
- OneDrive, Gabinete/Secretaria espelhados e `PDFdivididor10` local;
- autos, inventários e peças em `Entregas/` (a pasta versiona só o `README.md`);
- backups e worktrees no SSD.

Na nuvem, use o temporário do sistema (`tempfile.gettempdir()` / `$TMPDIR`) para scratch, grave entregas em `Entregas/<CNJ>/` dentro do clone quando o fluxo pedir arquivo, e declare a limitação se o material do processo não tiver sido anexado à sessão.

## Instalação na nuvem

Ver `../docs/INSTALACAO.md`, seção `## Nuvem (clone do repositório do acervo)`.
