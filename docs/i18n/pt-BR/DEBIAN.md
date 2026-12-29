# Notas de uso do Debian

[Início em português](../README.pt-BR.md) · [Índice da documentação](INDEX.md)

Este guia pressupõe que o Android inicia de forma confiável e que o Droidspaces passa nas verificações obrigatórias. As seções podem ser consultadas separadamente. **Confira primeiro onde executar cada comando.** `mi9` é um exemplo de nome. Troque `PHONE_LAN_IP`, `DEBIAN_NAT_IP`, `LINUX_USER` e outros campos de exemplo pelos valores locais.

## 1. Reduzir as variáveis na primeira inicialização

**No aplicativo Droidspaces do Android**, siga as [instruções oficiais](https://www.droidspaces.org/docs/installation-android.html) para autorizar o root, verificar o serviço de fundo e reiniciar quando necessário. Crie um rootfs correspondente à arquitetura do aparelho. Usamos apenas um Debian 13 ARM64, com XFCE e TigerVNC no Debian e AVNC no telefone.

| Opção | Escolha | Motivo |
| --- | --- | --- |
| Contêiner e nome do host | Ambos `mi9` | Facilitar o reconhecimento de serviços e perfis de conexão |
| Rede | NAT, depois endereço fixo do contêiner | Testar DNS e acesso de saída antes de adicionar conexões de entrada |
| Armazenamento | Imagem esparsa ext4 de 8 GiB no armazenamento interno | Distinguir a capacidade do uso real e reservar espaço para Docker |
| Execução | Contêiner privilegiado padrão, SELinux Enforcing | Execute só software confiável. O conjunto completo não foi testado sem privilégios. |
| Armazenamento Android e acesso geral ao hardware | Ambos desligados | Na etapa gráfica, permitir acesso apenas à GPU |
| Hierarquia de recursos | cgroup v1 neste caso | Escolher conforme o hospedeiro e a versão do systemd |
| Início automático | Desativado até estabilizar | Confirmar que iniciar, parar e voltar a entrar é repetível |

A seguir há **trechos de uma configuração da versão 7.6.0**. Preserve o restante de `container.config`, inclusive caminhos e endereços gerados. Dê preferência ao aplicativo ou à CLI da mesma versão. Cada rootfs pode incluir programas diferentes.

```ini
net_mode=nat
use_sparse_image=1
sparse_image_size_gb=8
force_cgroupv1=1
enable_android_storage=0
enable_hw_access=0
selinux_permissive=0
```

Depois de conferir os controladores v1 cpu, cpuset, memory e freezer realmente disponíveis, apontamos `env_file` para um arquivo de ambiente com `SYSTEMD_CGROUP_ENABLE_LEGACY_FORCE=1` em uma linha própria. Salve o trabalho e reinicie o contêiner depois de gravar a configuração. Este ambiente usa systemd 257. As [notas do systemd 258](https://github.com/systemd/systemd/releases/tag/v258) documentam a remoção do suporte à hierarquia antiga.

**Dentro do Debian**, use estas verificações somente leitura. No shell do próprio Android, o PID 1 seria o init do Android.

```sh
cat /etc/os-release
dpkg --print-architecture
ps -p 1 -o comm=
systemd --version | head -n 1
systemctl is-system-running
systemctl --failed --no-pager
cat /proc/1/cgroup
findmnt -t cgroup,cgroup2
df -h /
ip -4 -br addr show dev eth0
ip -4 route show default
getent hosts deb.debian.org
```

Vimos `arm64`, `systemd`, `running` e 0 unidades com falha. Diferencie o endereço de `eth0` do contêiner do endereço de `docker0` criado depois pelo Docker. Se SSH ou VNC falhar, confira primeiro o endereço atribuído aqui.

## 2. Escolher os repositórios para a sua rede

**Como root do Debian**, confira os arquivos ativos em `/etc/apt/sources.list` e `/etc/apt/sources.list.d/`. Nosso rootfs usava `debian.sources` no formato deb822. Veja o [manual de sources.list do Debian](https://manpages.debian.org/trixie/apt/sources.list.5.en.html).

1. Verifique versão, arquitetura e arquivo da chave de assinatura. Guarde uma cópia dos originais fora do diretório dos repositórios. Preserve componentes, `Signed-By` e entradas de segurança.
2. Compare **a mesma versão, arquitetura e arquivo**. Meça o tempo de transferência do pacote e confira a data de `InRelease`. Deixe o APT validar assinaturas e hashes de pacotes. O ping isolado diz pouco.
3. Usamos o [espelho Debian da Tsinghua, com instruções em chinês](https://mirrors.tuna.tsinghua.edu.cn/help/debian/) para o repositório principal e `trixie-updates` e o Debian oficial para as atualizações de segurança. Escolha conforme sua conexão.
4. Aguarde o fim de outras instalações, atualize os índices e confira a origem dos pacotes candidatos. O exemplo não atualiza pacotes instalados.

```sh
apt-get -o APT::Update::Error-Mode=any update
apt-cache policy hardinfo2 fastfetch
apt-get --simulate install hardinfo fastfetch
```

Os pares de URIs abaixo se aplicam apenas ao Debian 13. Evite misturar versões.

| Distribuições | URIs |
| --- | --- |
| `trixie trixie-updates` | `https://mirrors.tuna.tsinghua.edu.cn/debian` |
| `trixie-security` | `https://deb.debian.org/debian-security` |

A instalação original ainda estava baixando arquivos. Depois de confirmar que o dpkg ainda não tinha iniciado a extração e obter autorização, interrompemos a transferência, esperamos a liberação do bloqueio e removemos só o arquivo incompleto. Os 20 pacotes completos ficaram intactos. A rotina `docker-clean` deste rootfs apagaria o cache ao atualizar o índice. Excluímos essa rotina apenas nessa atualização e mantivemos a limpeza normal depois. **Nunca remova manualmente os arquivos de bloqueio do APT nem corte a alimentação durante a configuração pelo dpkg.**

## 3. Testar primeiro os serviços em segundo plano

**No terminal do Debian**, confira os programas instalados e suas versões antes de escolher pacotes. Preste atenção especial ao Mesa e às dependências do desktop em um rootfs com drivers gráficos personalizados.

| Finalidade | Pacote ou comando | Verificação mínima |
| --- | --- | --- |
| SSH | `openssh-server` | Entrada de um usuário comum com sua chave e terminal UTF-8 |
| Interface gráfica | `xfce4-session`, `tigervnc-standalone-server`, `fonts-wqy-microhei` | Desktop visível, entrada funcionando e títulos em chinês legíveis |
| Java | `openjdk-21-jre-headless` | Um aplicativo responde a várias solicitações seguidas |
| Docker | `docker.io` | Tarefas ARM64, persistência de volume e porta publicada em loopback |
| Informações do sistema | `hardinfo`, `fastfetch` | `硬件信息` (“Informações de hardware”) no menu, kernel e CPU visíveis no terminal |

```sh
java -version
systemctl is-active ssh
systemctl is-active docker
systemctl --failed --no-pager
```

**Use um terminal que já tenha privilégios de administração do Docker no Debian** para a próxima consulta. Ela não baixa imagens. Se uma conta comum não tiver acesso ao socket, fale com o administrador e mantenha as permissões restritas.

```sh
docker version
docker info --format '{{.Architecture}} {{.Driver}} {{.CgroupDriver}} {{.CgroupVersion}}'
```

Obtivemos `aarch64 overlay2 cgroupfs 1`. Para separar o acesso ao registro do suporte à execução, criamos uma imagem local descartável com um BusyBox estático ARM64 verificado. A primeira tarefa gravou um marcador em um volume nomeado. A segunda o leu de volta. Por fim, um serviço HTTP temporário usou uma ponte com porta publicada apenas no loopback do Debian. Removemos somente os recursos do nosso teste. Veja as [opções de execução do Docker](https://docs.docker.com/engine/containers/run/).

O serviço Java também escutava só no loopback. O cliente conferiu a arquitetura, a versão principal do Java e a sequência de requisições para detectar falhas e reinícios depois de uma primeira resposta correta.

## 4. Usar o endereço certo para acessar o mesmo desktop

Esta seção descreve o telefone de desenvolvimento. Para o modelo atual, consulte as [instruções de implantação](DEPLOY.md) com servidor restrito ao loopback e porta `15901` no cliente.

| Endereço | Acessível a partir de | Uso neste teste |
| --- | --- | --- |
| `PHONE_LAN_IP` | Dispositivos da rede doméstica com rota até o telefone | O computador se conecta à porta SSH encaminhada pelo telefone |
| `DEBIAN_NAT_IP` | Android e processos com rota para o contêiner | Destino do AVNC e do encaminhamento VNC feito pelo servidor SSH |
| `127.0.0.1` | Hospedeiro ou namespace de rede atual | O visualizador VNC do computador se conecta à porta local aberta pelo SSH |

**No Droidspaces e em um terminal administrativo do Debian**, fixamos o endereço NAT e definimos `port_forwards=2222:22/tcp`. Limite o acesso à rede local confiável e às conexões necessárias do telefone. Crie uma conta comum e adicione a chave pública ao `authorized_keys` dessa conta. Confira se uma nova sessão funciona antes de tornar a política mais restrita. Mantenha um terminal administrativo disponível no telefone. O login remoto de root estava desativado.

**No computador**, crie uma chave dedicada seguindo as [orientações do OpenSSH para Windows](https://learn.microsoft.com/en-us/windows-server/administration/openssh/openssh_keymanagement). Verifique se já existe um alias do mesmo nome antes de acrescentar uma seção de host a `.ssh/config` na pasta pessoal. `mi9_ed25519` é um exemplo de nome para a chave privada. Mantenha a chave privada no cliente e cadastre apenas a pública no servidor.

```sshconfig
Host mi9
    HostName PHONE_LAN_IP
    Port 2222
    User LINUX_USER
    IdentityFile ~/.ssh/mi9_ed25519
    IdentitiesOnly yes
    ServerAliveInterval 30
```

No primeiro acesso, compare a impressão digital da chave do servidor com a do mesmo algoritmo obtida de forma independente no telefone. Para Ed25519, execute `ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub` no terminal administrativo do Debian. Se a impressão mudar, confira o endereço, o histórico de reinstalações e a identidade do servidor.

```sh
ssh mi9
```

No FinalShell, crie uma sessão SSH com o endereço do telefone, a porta encaminhada e o usuário comum do Debian. Selecione autenticação por chave pública e importe a chave do cliente no campo da chave privada. Os nomes no FinalShell e os aliases do OpenSSH são independentes. Veja o [exemplo do FinalShell em chinês](https://docs.dmit.io/zh/guide/instance/connect/finalshell).

### Verificar primeiro onde o VNC escuta

**No terminal do Debian**, usamos a sessão XFCE de uma conta comum e a tela `:1` do TigerVNC com a porta `5901` explícita. O serviço escutava apenas no endereço interno. Limitamos as origens ao gateway do telefone e ao caminho de loopback local, com autenticação VNC separada. Nunca exponha essa porta no roteador.

```sh
ss -ltn | grep -E ':(22|5901)[[:space:]]'
pgrep -x Xtigervnc
pgrep -x xfce4-session
pgrep -x xfwm4
```

- **Telefone** — O AVNC conecta diretamente a `DEBIAN_NAT_IP` na porta `5901`. Use senhas diferentes para o desktop remoto e a conta Debian.
- **Computador** — Confirme que o servidor SSH permite o encaminhamento local para a porta `5901` nesse endereço do contêiner. Substitua `DEBIAN_NAT_IP`, deixe o túnel abaixo funcionando em outro terminal do computador e conecte o visualizador VNC a `127.0.0.1` na porta padrão 5900. O servidor SSH se conecta ao destino. Se o VNC escutar só no endereço interno, o loopback do contêiner não poderá substituí-lo.

```sh
ssh -N -T -o ExitOnForwardFailure=yes -L 127.0.0.1:5900:DEBIAN_NAT_IP:5901 mi9
```

Fechar o visualizador, encerrar o túnel SSH, sair do XFCE e parar o Debian são ações separadas. Para manter o trabalho aberto, desconecte só o visualizador. Sair da sessão XFCE encerra os aplicativos gráficos. Serviços administrados separadamente pelo systemd podem continuar rodando.

## 5. Diagnosticar caracteres chineses ausentes

**Em um terminal de usuário comum dentro do XFCE**, confira primeiro a configuração regional e a seleção das fontes. Identifique o processo que desenha cada parte da janela e se ele já tinha iniciado antes da instalação das fontes.

```sh
locale
fc-list :lang=zh family | head
fc-match 'sans-serif:lang=zh-cn'
fc-match 'monospace:lang=zh-cn'
xfconf-query -c xsettings -p /Gtk/FontName
xfconf-query -c xfwm4 -p /general/title_font
```

Usamos `zh_CN.UTF-8`, WenQuanYi Micro Hei 10, a variante monoespaçada de tamanho 10 e títulos em negrito de tamanho 9. Quando a seleção da fonte funcionar, reabra o aplicativo afetado e depois atualize o componente correspondente do desktop. Se precisar reabrir toda a sessão XFCE, salve o trabalho antes. Teste a mesma palavra no título, no corpo da janela e no terminal. A entrada de texto em chinês exige configuração separada.

## 6. Separar a tela virtual da aceleração dos aplicativos

**Use as configurações do Droidspaces, os serviços Debian e um terminal do desktop.** Ativamos `enable_gpu_mode=1` e mantivemos `enable_hw_access=0`. Confira se a conta do desktop pertence a um grupo com acesso ao dispositivo da GPU. Abra uma nova sessão após alterar os grupos. Evite dispositivos graváveis por todos. Veja o [guia de tela e GPU do Droidspaces](https://www.droidspaces.org/docs/graphics-and-audio.html).

**Primeiro, obtenha uma tela funcional.** Somente o processo Xtigervnc recebeu `LIBGL_ALWAYS_SOFTWARE=1` e `GALLIUM_DRIVER=llvmpipe`, com `-rendernode ""`. [Nesta versão do TigerVNC](https://manpages.debian.org/trixie/tigervnc-standalone-server/Xtigervnc.1.en.html), um caminho vazio desativa a escolha automática do nó de renderização DRI3. Preserve os demais parâmetros de autenticação, endereço de escuta e sessão.

**Em seguida, examine a pilha gráfica no terminal do desktop da conta comum.** Este rootfs tem Mesa com suporte a KGSL. As versões no banco de pacotes podem divergir do driver carregado. Confira `apt-mark showhold`, os arquivos ICD, as permissões do dispositivo e o renderizador antes de considerar mudanças de pacotes.

```sh
id
ls -l /dev/kgsl-3d0
ls /usr/share/vulkan/icd.d/
apt-mark showhold
glxinfo -B
```

**No terceiro passo, faça testes só em processos filhos desse terminal.** O nome do arquivo ICD Vulkan abaixo é específico desta compilação. Se faltar, confira primeiro a compilação do driver e os caminhos de instalação. Variáveis de ambiente não fornecem um backend KGSL que falte à instalação Debian padrão.

```sh
(
    unset LIBGL_ALWAYS_SOFTWARE
    export MESA_LOADER_DRIVER_OVERRIDE=zink
    export GALLIUM_DRIVER=zink
    export LIBGL_KOPPER_DRI2=true
    export VK_DRIVER_FILES=/usr/share/vulkan/icd.d/freedreno_icd.aarch64.json
    export MESA_VK_WSI_DEBUG=sw
    glxinfo -B
)
```

[Mesa Zink](https://docs.mesa3d.org/drivers/zink.html) mapeia OpenGL para Vulkan e o [Turnip](https://docs.mesa3d.org/drivers/freedreno.html) processa Vulkan na Adreno. A apresentação por memória compartilhada pode coexistir com o desenho pela GPU. Testamos estes parâmetros em um driver identificado como `Mesa 27.0.0-devel`. Outras versões podem interpretar as opções de forma diferente.

**Por fim, descarte a renderização por software e os quadros vazios.** Antes de iniciar o XFCE, consultamos o renderizador com tempo limite. Em caso de falha, mantínhamos o modo por software para deixar o desktop utilizável. Quando funcionava, o XFCE e os novos aplicativos herdavam as variáveis. Estas amostras RGB vieram da sessão da conta comum após uma reinicialização do telefone.

| Quadro | Leitura OpenGL | Leitura da janela X11 | Fundo |
| --- | --- | --- | --- |
| 1 | (55, 209, 166) | (55, 209, 166) | (20, 37, 57) |
| 2 | (243, 157, 59) | (243, 157, 59) | (20, 37, 57) |

Para repetir, desenhe em sequência dois triângulos de cores diferentes em uma janela pequena. Depois de enviar cada desenho, colete uma amostra dentro da forma e outra no fundo. Compare `glReadPixels` com as leituras do sistema de janelas. Registre o renderizador, `Accelerated` e o descritor KGSL aberto por esse processo. Uma consulta Vulkan nativa também identificou Turnip Adreno 640. Codificação de vídeo, qualidade de imagem na rede e taxa de quadros do VNC precisam de avaliação separada.

## 7. Ativar o início automático por último

`run_at_boot=1` inicia o contêiner após a partida do Android. SSH, Docker e desktop ainda exigem configuração própria de inicialização no Debian. Nosso desktop rodava como serviço de um usuário comum com diretório de execução e arquivo de autorização X próprios. Aguardava até cerca de 45 segundos para `eth0` obter o IPv4 esperado e a rota padrão, com número de tentativas limitado. `mi9-desktop` é o nome do nosso serviço. Uma instalação nova do projeto de origem não o cria automaticamente.

No teste final, paramos o contêiner normalmente e depois reiniciamos o telefone de forma normal. Conferimos se o identificador de boot mudou, se o Droidspaces registrou o início automático e se o SSH funcionou do computador sem abrir manualmente o contêiner. Depois verificamos serviços, exibição VNC e GPU. Confirmamos a disponibilidade após o primeiro desbloqueio. O funcionamento sem intervenção antes desse desbloqueio ainda não foi verificado.

---

Próximo · [Aceitação por etapas e solução de problemas](CHECKLIST.md)

[Início em português](../README.pt-BR.md) · [Índice da documentação](INDEX.md)
