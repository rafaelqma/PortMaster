# PortMaster no goodluckOS — GA36-MB A33 Gecko

## Beta 1

Na lista de jogos, aperte **X → Atributos → ARM32** para filtrar. A etiqueta verde indica suporte declarado pelo catálogo ou teste bem-sucedido no GA36-MB A33 (Clockwind, Dino Love2D e 2048). O jogo pode precisar de dados, controles ou bibliotecas adicionais. A quantidade varia conforme o catálogo. **A** abre a ficha e carrega a imagem salva no cartão. **B** volta e libera a textura. A sincronização do catálogo ainda pode baixar pacotes de imagens.

## Atalhos automáticos na versão portátil

Instale o jogo pelo PortMaster, saia do gerenciador e abra **Jogos**. A versão portátil cria atalhos para formatos reconhecidos e usa a capa ou uma captura do próprio jogo. Remover um jogo pelo gerenciador remove o atalho gerado. Atalhos manuais como o do [Clockwind](clockwind/README.md) têm prioridade.

- **Dino Love2D** foi testado com o LÖVE 11.5 ARM32 compartilhado. O adaptador reconhece scripts LÖVE 11.5 com um arquivo `.love` ou pasta com `main.lua` na raiz ou em `gamedata`. Na ausência do motor do Clockwind, a primeira execução precisa de internet para obter as dependências do Debian. A adaptação requer espaço adicional para uma cópia local do jogo.
- **2048** foi testado com o RetroArch do sistema. O adaptador identifica um núcleo libretro ARM32 independente, sem ROM externa. O 2048 Plus tem outro formato e não foi validado.
- **Start + Select** sai nos dois jogos testados. O mapeamento de teclado é parcial e controles nativos têm prioridade. Bibliotecas externas, dados compactados em outros formatos e etapas adicionais do script original podem exigir adaptações específicas.

Os dados auxiliares e registros ficam em `~/.local/share/pm-games/<id>/`. A desinstalação preserva essa pasta, inclusive a cópia adaptada do LÖVE. Para refazer os atalhos após uma instalação manual, execute `/home/player/ports/PortMaster/python-runtime/bin/python3 -B /home/player/ports/PortMaster/goodluck_games.py sync`. O menu é atualizado ao voltar ao launcher.

O pacote experimental `PortMaster-A33-HOME.zip` inclui o gerenciador e o Python 3.11 para ARMv7 hard-float. Ele usa as bibliotecas SDL2, SDL2_image, SDL2_ttf e SDL2_mixer do firmware. O alvo é o [goodluckOS usado no teste original](https://github.com/CodeZombie/goodluckOS/tree/c05132d3c43670576475a74f5a4245b8402623e4), com o menu Puppy que lê `.local/share/applications/*.puppy`.

## Testar no console

1. Desligue o aparelho e faça uma cópia de segurança do cartão. Se possível, use uma cópia para o teste. Reserve pelo menos 200 MB livres na partição HOME para a extração das fontes e das bibliotecas.
2. Na raiz de HOME, guarde fora do cartão qualquer pasta `ports/PortMaster` e arquivo `.local/share/applications/PortMaster.puppy` existentes. Mantenha `roms/ports` e as demais pastas como estão.
3. Extraia **o conteúdo** de `PortMaster-A33-HOME.zip` na raiz de HOME, incluindo a pasta oculta `.local`. Se baixou um artefato do Actions, primeiro abra o ZIP externo para localizar o ZIP de mesmo nome. Confira os caminhos abaixo. Não use o gravador de imagens nem o App Installer.
4. Ejete o cartão com segurança. No Puppy, abra **Applications → PortMaster**. Na primeira abertura, aguarde a extração das fontes. Verifique se o menu aparece, se o direcional e os botões respondem e se o app abre novamente depois de sair. Sem internet, o catálogo inicial pode ficar vazio.

Caminhos esperados na partição HOME, que o console monta em `/home/player`:

```text
.local/share/applications/PortMaster.puppy
ports/PortMaster/goodluck-launch.sh
ports/PortMaster/python-runtime/bin/python3
ports/PortMaster/pugwash
```

Se o atalho não aparecer, confira a pasta oculta e a versão do Puppy. Se o app fechar, guarde **antes de abrir de novo** os arquivos `ports/PortMaster/goodluck-launch.log` e `ports/PortMaster/pugwash.txt`, se existirem. O primeiro é regravado a cada abertura. Informe também a versão do goodluckOS. Um erro de arquivo inexistente para um Python que está no cartão pode indicar ausência do carregador `/lib/ld-linux-armhf.so.3`.

Para desfazer, retire apenas a nova pasta `ports/PortMaster` e o novo atalho `.local/share/applications/PortMaster.puppy`. Restaure as cópias anteriores nos mesmos caminhos. Preserve `roms/ports`.

## Escopo e limites

O atalho chama `pugwash` diretamente com o Python local. A distribuição portátil omite os utilitários ARM64, dispensa os comandos de terminal e systemd do inicializador original e desativa a verificação automática de atualização do gerenciador. A instalação automática do script Bash não é executada. O catálogo do HarbourMaster mantém as fontes originais e pode incluir títulos incompatíveis.

O perfil A33 usa 640 × 480 e a faixa de memória de 512 MB. O arquivo `armhf-candidates.txt` lista 52 pacotes identificados por análise estática. A compatibilidade de jogos, bibliotecas auxiliares, rede, vídeo, controles e desempenho requer testes no aparelho.

## Reproduzir a compilação

Na raiz do repositório, em um computador com Python 3.10 ou mais recente:

```sh
python3 tools/build_goodluckos.py --cache /tmp/pm-cache --output PortMaster-A33-HOME.zip --release-repo rafaelqma/PortMaster
```

O script confere os SHA-256 do [PortMaster-GUI 8.6.1_0556](https://github.com/PortsMaster/PortMaster-GUI/releases/tag/8.6.1_0556) e do [CPython portátil da Astral](https://github.com/astral-sh/python-build-standalone/releases/tag/20261215) antes de adaptar o gerenciador. Ao atualizar a versão, revise os hashes e o formato dos arquivos. O cache mantém o ZIP original intacto.

O workflow `goodluckos-portable.yaml` executa duas inicializações em QEMU Cortex-A7 com SDL virtual e identificação simulada do firmware. Testa a extração inicial, o perfil A33, a criação do gerenciador offline e um quadro do menu. Esse ambiente usa bibliotecas ARM do Debian, sem reproduzir o hardware do console.

O workflow `goodluckos-check.yaml` verifica separadamente os caminhos, o perfil e as URLs do fork. Os dois ZIPs gerados por ele não incluem o Python. A alternativa `goodluckos-python-runtime.yaml` usa Buildroot e lê `python3.config.fragment` para incluir SSL, zlib e lzma. O pacote portátil independe dessa compilação.
