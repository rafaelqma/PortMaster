# PortMaster no goodluckOS (A33)

Camada experimental para GA36-MB A33 Gecko com goodluckOS. Estes arquivos não formam uma imagem nem um instalador, e ainda não foram testados no console.

## Arquivos publicados

- `overlay/.local/share/applications/PortMaster.puppy`: entrada proposta para o menu Puppy.
- `overlay/ports/PortMaster/goodluck-launch.sh`: define caminhos esperados do goodluckOS e tenta iniciar `PortMaster.sh` em `/home/player/ports/PortMaster`.
- `python3.config.fragment`: opções sugeridas para incluir Python 3 e SSL ao reconstruir o goodluckOS. O fragmento não foi aplicado nem compilado.
- `armhf-candidates.txt`: 52 pacotes com ELF ARM32 encontrados numa inspeção estática. Isso não confirma ABI compatível, bibliotecas, controles ou desempenho.
- `../tools/patch_goodluckos.py`: tentativa experimental de adaptar caminhos dentro de um ZIP do manager.

## O que falta

O workflow `.github/workflows/release.yaml` deste repositório monta releases de ports. Ele não baixa `PortMaster.zip`; por isso o patcher ainda não está conectado ao workflow e não produz um manager adaptado. Será necessário obter a origem exata do pacote do manager e confirmar seu layout antes de ligar essa etapa.

Também falta confirmar que o formato `.puppy`, os diretórios `/home/player/ports` e `/home/player/roms/ports`, e os requisitos Python correspondem ao goodluckOS instalado. Depois será preciso testar o menu, o manager e cada port candidato no aparelho.

Nada aqui foi instalado ou gravado no cartão.
