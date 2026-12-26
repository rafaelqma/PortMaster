# PortMaster no goodluckOS (A33)

Camada experimental para GA36-MB A33 Gecko com goodluckOS. Não gera nem grava imagem de sistema. Ainda falta validar no console real.

## O que a publicação prepara

- O workflow baixa o manager fixado em `PMGUI_RELEASE.txt`.
- `tools/patch_goodluckos.py` adapta o manager para `/home/player/ports`, mantém os ports instalados em `/home/player/roms/ports`, detecta o A33 pelo device tree e corrige o limite de memória para não classificar 512 MB como 1 GB. O perfil omite requisitos de OpenGL e energia até esses recursos serem confirmados no console.
- O workflow cria `PortMaster-goodluckOS-overlay.zip`, com o atalho do menu e o launcher.
- Por padrão, releases e URLs de `ports.json` apontam para o próprio fork. `RELEASE_ORG`, `RELEASE_REPO` e `PORTMASTER_RELEASE_TOKEN` podem indicar um repositório de releases separado.
- `goodluckos-check.yaml` verifica a adaptação do manager e as URLs usando a versão fixada; essa checagem não publica release nem instala nada.

## Layout previsto para teste futuro

Quando a versão passar pela verificação automatizada e puder ser testada no console:

1. Extrair `PortMaster.zip` em `/home/player/ports`, criando `/home/player/ports/PortMaster`.
2. Extrair `PortMaster-goodluckOS-overlay.zip` em `/home/player`.
3. Abrir PortMaster pelo atalho do menu.

Esses passos são o layout esperado pelos arquivos atuais, ainda não uma instrução de instalação validada.

## Dependências e limites

O manager usa Python 3 e SSL. `python3.config.fragment` é apenas uma sugestão para uma futura compilação do goodluckOS; não foi aplicada nem compilada. O menu e o launcher também dependem dos caminhos `/home/player/ports` e `/home/player/roms/ports` estarem corretos nessa versão do sistema.

`armhf-candidates.txt` lista pacotes com executáveis ARM32 encontrados por inspeção estática. Isso não comprova ABI, bibliotecas, controles, vídeo ou desempenho. A memória de 512 MB e o mapeamento do gamepad ainda precisam de testes no aparelho.

Nada foi instalado nem gravado no cartão.

## Bloqueio confirmado no teste do console

A imagem goodluckOS que foi testada não inclui `python3`. O PortMaster depende do Python 3 e do módulo SSL; sem isso, a interface fecha antes de iniciar. O arquivo `python3.config.fragment` é uma sugestão de configuração do Buildroot, não instala Python na imagem já pronta. Para continuar, será necessário incluir essas opções e reconstruir o goodluckOS antes de testar o PortMaster novamente.

O gerenciador também foi ajustado para ignorar chamadas de terminal e `systemctl` que esse firmware não oferece. A mensagem de `taskset` é opcional: o PortMaster consegue continuar sem esse utilitário.
