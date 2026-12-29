# Clockwind no goodluckOS — GA36-MB A33

A adaptação usa a versão ARM32 do LÖVE 11.5, mantém o jogo original e cria uma cópia local para o controle e a tela de 640 × 480. O pacote não contém o jogo. Não é um inicializador genérico para outros ports.

## Reinstalação

1. Use o PortMaster ARM32 com Python 3.11 e baixe Clockwind. Confira se existe `roms/ports/clockwind/gamedata/main.lua` na HOME.
2. Extraia o conteúdo de `Clockwind-A33-HOME.zip` na HOME, incluindo a pasta oculta `.local`. Se já tiver uma adaptação, preserve sua cópia e o diretório `ports/clockwind-a33/userdata`.
3. Volte ao menu e abra **Jogos → Clockwind**. O atalho usa a capa instalada pelo PortMaster em `roms/ports/clockwind/cover.png`. Se necessário, reinicie o console para atualizar os atalhos. Mantenha a internet conectada na primeira abertura para baixar as dependências ARM32 do Debian. Os arquivos são comparados com os hashes SHA-256 registrados em `deps.py`. Nenhum pacote é instalado na raiz do firmware.
4. Nas próximas aberturas o jogo usa os arquivos locais. O registro de execução fica em `ports/clockwind-a33/clockwind.log`.

## Controles

Use o direcional para andar, A para pular, B para pegar ou arremessar objetos e L/R para controlar o tempo. Start confirma, Select volta e Start + Select sai. A configuração pressupõe o layout GA36-MB Gamepad.

## Manutenção

A cópia local não acompanha automaticamente atualizações ou remoções no PortMaster. Após uma atualização, para sincronizar a cópia, execute `/home/player/ports/PortMaster/python-runtime/bin/python3 /home/player/ports/clockwind-a33/prepare.py` com o jogo fechado. A sincronização pode precisar de ajustes caso o código do jogo mude.

Para recriar o ZIP, coloque Clockwind.puppy em `.local/share/applications/` e os dois arquivos Python, gamepad.lua e launch.sh em `ports/clockwind-a33/`. Use finais de linha LF.
