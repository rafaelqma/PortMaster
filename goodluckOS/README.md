# PortMaster no goodluckOS (A33)

Camada experimental de integração para GA36-MB A33 Gecko com goodluckOS. Não é uma imagem de sistema pronta e ainda não foi testada no console.

## Bloqueio atual

O executável `PortMaster/pugwash` requer Python 3. O goodluckOS analisado não seleciona Python 3 no Buildroot. Sem `python3` e suporte SSL, a interface não inicia. O arquivo `goodluck_defconfig.patch` registra a opção de configuração necessária para uma reconstrução do firmware.

## Compatibilidade de portas

A inspeção estática do arquivo PortMaster-main.zip encontrou ELF ARM32 em 52 arquivos de portas. Isso não confirma ABI hard-float, bibliotecas, vídeo, controles nem desempenho. Veja `armhf-candidates.txt` como lista para investigação, não como lista de jogos funcionando.

## Arquivos

- `patch_goodluckos.py`: adaptação do pacote PortMaster.zip durante o workflow de release; para com erro se o formato upstream mudar.
- `overlay/`: entrada para o menu Puppy e lançador.
- `goodluck_defconfig.patch`: opção Buildroot de Python 3 e SSL.

O mapeamento do controle GA36 está documentado localmente, mas ainda precisa de confirmação do formato usado pelo manager e de teste no aparelho. Não há instalação nem gravação de cartão incluída.
