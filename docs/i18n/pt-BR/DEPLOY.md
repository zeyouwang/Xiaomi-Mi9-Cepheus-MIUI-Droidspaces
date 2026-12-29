# Preparar a implantação no seu aparelho

[Início em português](../README.pt-BR.md) · [Índice da documentação](INDEX.md)

A preparação do boot e a configuração do Debian são independentes. Se o Debian já funciona, comece pela seção 2. Substitua `LINUX_USER`, `PHONE_LAN_IP` e os caminhos de exemplo. As ferramentas não conectam um telefone, não alteram partições nem concedem acesso root por conta própria.

## 1. Preparar os arquivos de boot no computador Linux

Confirme que você tem um Xiaomi Mi 9 `cepheus` com MIUI da China continental `V12.5.6.0.RFACNXM`. O telefone de desenvolvimento usava bootloader desbloqueado e Magisk 31.1. Outros sistemas, cabeçalhos de boot, versões ou ramdisks alterados exigem verificação separada. Faça backup dos dados pessoais, guarde o boot de fábrica da mesma versão e o boot com Magisk que inicia o telefone hoje. Prepare um meio de recuperação funcional por USB. Guarde as cópias fora da árvore de código e dos anexos públicos.

Siga primeiro o [procedimento de compilação a partir do código](SOURCE.md). Os comandos abaixo só geram arquivos locais. O último argumento deve ser uma pasta privada nova, fora do pacote.

```bash
python3 -I tests/boot.py "$OUT/dist"
python3 -I deploy/prepare-boot.py "$OUT/dist" "$HOME/private/own-magisk.img" "$HOME/private/cepheus-trial"
```

O script confere o hash do kernel, o cabeçalho v1, as páginas de 4096 bytes, os campos de versão do sistema operacional, os padrões dos parâmetros de boot e a convenção de initramfs do Magisk. Preserva o ramdisk e a linha de comando do modelo. Renomeia a única ocorrência do parâmetro `skip_initramfs` no novo kernel para `want_initramfs` e recalcula o identificador do cabeçalho para gerar `trial.img`. A aceitação do modelo não comprova a identidade do telefone nem a procedência do ramdisk. Se houver recusa, reveja o firmware e o modelo.

Somente para estudar o formato da partição, adicione `--with-footer` com uma pasta de saída nova. Essa opção também gera `boot-unsigned.img` de 128 MiB, preservando a ordem das propriedades do firmware. A ferramenta AOSP fornecida grava e confere um rodapé SHA-256. O algoritmo é NONE e não há assinatura do fabricante. As verificações internas atestam a consistência dos dados. Guarde os dois arquivos em local privado, fora da distribuição do código.

**Quando parar** — Não prossiga com operações em partições se houver dúvida sobre a recuperação, se o telefone ou firmware for diferente, se faltar o backup original ou se o kernel em uso ainda não tiver sido identificado. Este kit não contém comandos para gravação automática, alteração de vbmeta ou escrita em dtbo. No terminal Android, primeiro confirme que `uname -r` mostra `4.14.190-perf-mi9ds`. Em seguida examine `cat /proc/modules`, `cat /proc/mounts`, `getenforce`, avisos de inicialização e logs dos drivers. A tela inicial da MIUI não identifica o kernel ativo. Registre separadamente leitor de digitais, brilho, chamadas e dados móveis, Wi-Fi, Bluetooth, gravação e reprodução, carga e repouso. Marque o que não foi testado.

## 2. Configurar o Debian no Droidspaces

No Android, conclua as autorizações e verificações do serviço de fundo do Droidspaces. A configuração de referência usava a versão 7.6.0, um único Debian 13 ARM64, systemd, NAT e imagem dedicada. Confira a inicialização do Android e do contêiner, o DNS e o acesso aos pacotes antes de ativar o início automático. No aplicativo, encaminhe a porta TCP 2222 para a porta 22 do contêiner somente para origens confiáveis. Deixe a 5901 sem mapeamento. Para a GPU, habilite `enable_gpu_mode` e mantenha o acesso geral ao hardware desligado. O driver Mesa em uso precisa suportar KGSL. Os pacotes da distribuição podem não incluir esse suporte.

Em um terminal administrativo do Debian, confirme que existe uma conta comum e verifique o serviço SSH. Analise os pacotes Mesa instalados, as versões retidas e as mudanças propostas pelo gerenciador de pacotes. Instale só as dependências em falta. A lista abaixo traz nomes comuns em uma instalação nova.

```bash
dpkg --print-architecture
systemctl is-system-running
apt-mark showhold
apt update
apt install openssh-server xfce4 dbus-x11 tigervnc-standalone-server tigervnc-tools xauth x11-utils x11-xserver-utils fonts-noto-cjk fontconfig mesa-utils python3 iproute2
fc-cache -f
```

No Debian, use a conta comum do desktop para criar uma senha exclusiva do VNC. Nunca reutilize senhas do SSH ou do sistema.

```bash
umask 077
mkdir -p "$HOME/.config/mi9-vnc"
tigervncpasswd "$HOME/.config/mi9-vnc/passwd"
```

Coloque `deploy/debian` em uma pasta controlada pelo administrador dentro do contêiner. Revise os arquivos e execute os comandos abaixo como root do contêiner. O instalador requer Droidspaces com NAT, ARM64, systemd e uma conta comum. Se já existirem arquivos de mesmo nome, ele vai parar. Compare primeiro os arquivos de desktop existentes. Evite reinstalar sobre uma configuração funcional.

```bash
cd deploy/debian
bash install.sh LINUX_USER
systemctl cat mi9-desktop.service
systemctl start mi9-desktop.service
sh check.sh
```

Depois de confirmar que o desktop funciona, o administrador do contêiner pode habilitá-lo com `systemctl enable mi9-desktop.service`. O Droidspaces controla separadamente a inicialização do contêiner após a partida do Android. Para desligar o desktop e desabilitar seu início automático, use `systemctl disable --now mi9-desktop.service`. Em caso de erro, comece por `journalctl -u mi9-desktop.service -b`. Se os títulos das janelas ainda mostrarem quadrados após trocar as fontes, salve o trabalho e reabra a sessão completa do XFCE.

## 3. Usar SSH pelo computador

Confirme que o nome do arquivo de destino está livre no computador e crie uma chave exclusiva.

```bash
ssh-keygen -t ed25519 -f ~/.ssh/mi9_lab_ed25519
```

Acrescente apenas a linha do arquivo `.pub` ao `~/.ssh/authorized_keys` da conta comum do contêiner. Essa conta deve ser a proprietária do diretório e do arquivo, com permissões 700 e 600, respectivamente. Antes de iniciar o SSH, confira `sshd -t`, a impressão digital da chave do servidor, as contas permitidas e os métodos de autenticação. Compare a impressão digital ao entrar. O servidor SSH deve permitir encaminhamento local para `127.0.0.1:5901`. O kit preserva a política de autenticação existente.

Copie `deploy/ssh-config.example` para seu diretório pessoal no computador. Substitua os campos de host e usuário e incorpore o conteúdo ao `~/.ssh/config`. Mantenha a conexão `ssh mi9-lab` aberta. No visualizador VNC do computador, use `127.0.0.1` e a porta `15901`. No Xshell, use o endereço do telefone na rede local, porta 2222, nome do usuário comum e chave privada. Adicione o mesmo encaminhamento local. No modelo desta versão o VNC só escuta na interface de loopback do contêiner. O AVNC no telefone também precisa de um túnel local. A conexão direta ao endereço do contêiner usada no telefone de desenvolvimento não faz parte deste modelo.

Como usuário comum, execute `mi9-gpu` para identificar o renderizador e `mi9-gpu-check` para testar brevemente um shader e a leitura de pixels. Só confirme a renderização por hardware se houver acesso ao KGSL, driver Mesa compatível e renderizador Adreno 640. Use `mi9-software glxinfo -B` como referência por software. A exibição do servidor VNC sempre ocorre por software e os aplicativos voltam automaticamente ao modo por software se a detecção falhar. Nunca conceda acesso de escrita a todos no dispositivo da GPU.

---

Próximo · [Pacotes da versão e seus arquivos de origem](TOOLS.md)

[Início em português](../README.pt-BR.md) · [Índice da documentação](INDEX.md)
