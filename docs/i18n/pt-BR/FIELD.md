# Debian e Docker ao lado da MIUI em um Xiaomi Mi 9

[Início em português](../README.pt-BR.md) · [Índice da documentação](INDEX.md)

Um Mi 9 com 6 GB de RAM continua iniciando na MIUI para uso diário. Abra o AVNC no telefone para voltar ao desktop XFCE em chinês. Em um computador conectado ao Wi-Fi de casa, use SSH para programar e rodar serviços. O Debian continua funcionando quando o visualizador se desconecta. Aplicativos OpenGL compatíveis podem usar a Adreno 640.

A maior parte do trabalho veio antes da primeira inicialização do Debian. Faltavam namespaces de PID e IPC no kernel de fábrica. A troca do kernel rompeu a compatibilidade com os drivers originais. Mesmo após carregar os drivers, o Android ainda alertava sobre um problema interno ao ligar. **Manter as filas de mensagens POSIX e os namespaces de IPC enquanto desativávamos o System V IPC** atendeu tanto à matriz de compatibilidade da MIUI desse telefone quanto aos aplicativos Linux testados.

> **Escopo** — Estas notas de engenharia descrevem o telefone de desenvolvimento. O RC1 tem [código e patches](SOURCE.md), [instruções de instalação](MAGISK.md) e [resultados de testes](STATUS.md) próprios. Se o seu contêiner já inicia, vá direto às [notas do Debian](DEBIAN.md).

| Item | Ambiente |
| --- | --- |
| Telefone | Mi 9 padrão, `cepheus`, Snapdragon 855 / SM8150, Adreno 640, 6 GB de RAM |
| Android | MIUI da China continental `V12.5.6.0.RFACNXM`, Android 11, bootloader desbloqueado, Magisk 31.1, SELinux Enforcing |
| Kernel | Original `4.14.180-perf-gb24d113`, depois uma compilação personalizada de `4.14.190-perf` com sufixo pessoal, ARM64, sem GKI |
| Linux | Droidspaces 7.6.0, um contêiner Debian 13.8 ARM64, systemd 257.13, imagem esparsa ext4 de 8 GiB |
| Programas testados | XFCE 4.20, TigerVNC 1.15, OpenSSH, OpenJDK 21, Docker 26.1.5, HardInfo 2, Fastfetch |
| Datas | 27 a 29 de dezembro de 2026, horário de Pequim. Um telefone, várias rodadas de testes no computador, duas inicializações temporárias e uma gravação persistente em `boot`. |

## Por onde começar

- **Reaproveitar um telefone antigo** — [Decida se precisa trocar o kernel](#preflight). As ferramentas existentes podem atender ao uso em linha de comando.
- **Adaptar um kernel** — Leia sobre [drivers carregados no início](#drivers) e o [aviso de inicialização](#vintf). Em outra adaptação, entender a sequência ajuda mais do que copiar só a configuração final.
- **Já tem um contêiner rodando** — Veja [serviços, desktop e gráficos](#userspace), depois consulte [os resultados dos testes de aceitação](#verification).

### Onde cada parte é executada

```mermaid
flowchart TD
    K["Um kernel Linux 4.14 ARM64 compartilhado"] --> A["MIUI 12.5 / Android 11"]
    K --> M["Volume somente leitura com módulos compatíveis"]
    M --> I["O init da MIUI carrega os drivers nos momentos originais"]
    A --> D["O Magisk inicia o serviço de fundo do Droidspaces"]
    D --> C["Contêiner Debian 13 ARM64 · systemd como PID 1"]
    C --> T["XFCE + TigerVNC"]
    C --> S["OpenSSH"]
    C --> J["Java 21 / Docker"]
    V["AVNC no telefone"] -->|"Rede do contêiner"| T
    P["Computador"] -->|"Wi-Fi doméstico / SSH"| S
    S -->|"Encaminhamento local de portas"| T
    T --> G["Aplicativos OpenGL acessam a Adreno 640 com Zink e Turnip"]
```

Android e Debian compartilham o kernel. Na inicialização, a MIUI mantém o controle da tela, das chamadas e dos aplicativos de uso diário. O Droidspaces prepara processos, montagens e rede para o Debian. No computador, o WSL 2 compila o kernel e o QEMU permite comparações controladas. Ambos podem ficar desligados no uso diário.

<a id="preflight"></a>

## 1. Decidir se é preciso trocar o kernel

Queríamos preservar a MIUI e ter gerenciamento de pacotes, SSH, Java e, às vezes, Docker. Cada objetivo exige recursos diferentes do kernel.

| Objetivo | Experimente primeiro | Como decidir o próximo passo |
| --- | --- | --- |
| Ferramentas de linha de comando, scripts e serviços pequenos | Termux ou chroot em um ambiente onde já tenha os privilégios necessários | O aplicativo precisa de PID 1, montagens ou rede independentes? |
| Distribuição completa, systemd e serviços independentes | Verificar o kernel atual pelo Droidspaces e testar um ambiente de usuário ARM64 compatível | Distinguir opções de compilação ausentes, permissões em execução e configurações do contêiner. |
| Docker dentro do contêiner | Testar cgroups, overlay2, rede em ponte e publicação de portas | A existência de `docker` ou de um daemon ativo não prova que a carga real funcione. |
| Acesso direto do Linux ao rádio ou à câmera | Investigar drivers, firmware, HAL do Android e permissões dos dispositivos | Trocar o rootfs mantém os drivers do kernel do sistema hospedeiro. |

### Primeiras verificações somente leitura

Em um terminal Android autorizado, execute os comandos a seguir. Outra opção é entrar pelo computador com `adb shell`. Alguns arquivos exigem root. Diferencie erro de permissão de recurso ausente. Nenhum destes comandos altera partições.

```sh
getprop ro.product.device
getprop ro.build.version.incremental
uname -r
su -c 'ls -1 /proc/1/ns'
su -c 'cat /proc/cgroups'
su -c 'grep -E "cgroup| /data " /proc/mounts'
su -c 'cat /proc/modules | cut -d " " -f1'
su -c 'zcat /proc/config.gz' | grep -E '^(# )?CONFIG_(NAMESPACES|PID_NS|IPC_NS|SYSVIPC|POSIX_MQUEUE|USER_NS|VETH|OVERLAY_FS|MODULES|MODVERSIONS)(=| )'
```

Se `/proc/config.gz` estiver indisponível, procure uma configuração que corresponda à compilação ativa ou confira a incorporada à sua própria imagem boot. Registre separadamente as opções ausentes e as linhas explícitas `# CONFIG_… is not set`.

O Magisk já concedia root, mas `/proc/1/ns` mostrava apenas `cgroup`, `mnt`, `net` e `uts`. A compilação de fábrica desativava explicitamente `PID_NS`, `SYSVIPC` e `POSIX_MQUEUE` e omitia `IPC_NS`. Trocar o gerenciador de root não mudaria essas opções. O kernel original já tinha `VETH`, `BRIDGE`, `OVERLAY_FS` e `UTS_NS`.

**Compilamos um kernel** porque queríamos systemd independente e Docker aninhado, e este firmware não tinha recursos essenciais. Se seu telefone passa nas [verificações de kernel do Droidspaces](https://www.droidspaces.org/docs/kernel-configuration.html) e executa sua carga real de trabalho, pode pular a parte do kernel abaixo.

## 2. Conferir a compilação antes de adicionar recursos de contêiner

Não encontramos código público e tabela de versões de símbolos que correspondessem exatamente a esta versão chinesa do Android 11. Partimos de um [commit específico do SM8150 de kmou424](https://github.com/kmou424/android_kernel_xiaomi_sm8150/tree/073dc077f092daafa947b85fd87b0a5516339098), com Ubuntu 22.04 no WSL 2, Clang 14, LLD 14 e ferramentas de compilação cruzada para ARM64. Primeiro compilamos `cepheus_defconfig` para separar as diferenças em relação ao original das mudanças destinadas aos contêineres.

Três descobertas mudaram a abordagem.

1. **Uma referência parecida pode gerar uma compilação bem diferente.** Só 7 opções diferiam entre a configuração de referência de fábrica e este telefone. Depois de resolver a configuração para a compilação, a diferença foi de 230 opções contando a união das chaves, inclusive ausências. Os primeiros ajustes de compatibilidade reduziram o total para 92. Era uma etapa intermediária, anterior à inclusão dos recursos de contêiner.
2. **O kernel pode informar a configuração errada.** A árvore de código selecionava a referência de outro aparelho para `cepheus`. Passamos a incorporar o `KCONFIG_CONFIG` desta compilação, extraímos a configuração do resultado e a comparamos byte a byte com o `.config` de saída. Assim obtivemos uma referência confiável para identificar o kernel em execução no telefone.
3. **Uma sobreposição aplicada com sucesso pode esconder descrições de hardware ausentes.** A primeira compilação incorporava a sobreposição de fábrica, mas faltavam um nó Trusty e uma reserva XBL de 1 MiB. Após recuperá-los, quatro árvores base intermediárias corresponderam byte a byte às de fábrica. A versão final acrescentou um descritor de montagem do volume de módulos. A igualdade exata só vale para as árvores intermediárias.

Outras correções cobriram uma definição duplicada de `yylloc` no DTC antigo, empacotamento com Python 3 e um objeto de estado do SELinux que, após a troca do vinculador, caiu no limite do intervalo zerado da BSS. Asserções durante a vinculação e uma conferência dos intervalos de símbolos verificaram a última correção. Queríamos saber o que o sistema realmente lia da compilação ao rodar.

<a id="drivers"></a>

## 3. Por que mantivemos drivers carregáveis após descartar os módulos de fábrica

O sistema original tinha 29 módulos ativos após a inicialização e 34 arquivos em disco. Com `CONFIG_MODVERSIONS` habilitado, todos os 34 módulos antigos tinham uma versão de `module_layout` diferente da esperada pelo kernel candidato. Restaurar o nome antigo da versão não alinharia essas interfaces. A [documentação do Kbuild](https://docs.kernel.org/kbuild/modules.html) explica as tabelas de versões de símbolos.

O momento do carregamento foi igualmente importante. Rastreamos as solicitações no firmware real.

| Gatilho na MIUI | O que acontece | Restrição |
| --- | --- | --- |
| `early-init` | 23 solicitações de áudio, 22 nomes distintos, 26 módulos contando dependências | O conjunto completo precisa estar acessível antes da primeira solicitação. |
| `post-fs` | Carrega exFAT | Uma substituição que aguarde o armazenamento normal do usuário chega tarde demais. |
| Propriedade de prontidão do controlador USB | Solicita `qca_cld3_wlan.ko`, chamado `wlan` em execução | Mantenha o driver modular e deixe a MIUI escolher o momento. |
| Mudança de propriedade da rede | Módulos RMNET podem ser descarregados e recarregados | Testar apenas o primeiro carregamento deixa esse caminho sem cobertura. |

Incorporar os drivers ao kernel alterou o momento da inicialização. Sobreposições do Magisk por arquivo sofreram recusas de acesso com a política original, e as montagens normais de módulos chegavam após as primeiras solicitações de áudio. As [notas sobre o Mi 9 Pro 5G crux, em chinês](https://github.com/Zihao-Wu/android_kernel_xiaomi_crux/blob/v3.1.1/crux-droidspaces/README.md) ajudaram a manter a WLAN modular e a conferir o kernel realmente em uso após uma inicialização de teste. A solução de Wi-Fi daquele telefone tratava de um único módulo.

### Disponibilizar arquivos compatíveis nos momentos previstos pela MIUI

Compilamos kernel e módulos com a mesma configuração final e agrupamos **34 módulos e 4 índices** em um volume ext4 somente leitura. O kernel leva o volume compactado e prepara um mapeamento separado, somente leitura, com verificação de integridade. Só depois de validar a árvore de dispositivos, os dados e o mapeamento é que a montagem inicial do Android torna o volume visível em `/vendor/lib/modules`. A MIUI mantém o init e o carregador existentes.

O mecanismo exige alterações no kernel, na árvore de dispositivos e no empacotamento. Copiar arquivos para o telefone não basta para reproduzi-lo. A partição vendor original permanece intacta e o diretório montado mostra os novos módulos durante a execução. Uma falha de montagem pode expor drivers antigos incompatíveis. **A recuperação automática não é garantida.**

Escolhemos os [fontes WLAN da MiCode](https://github.com/MiCode/vendor_qcom_opensource_wlan/tree/31ccc834535a82eaa9ef7134a8ee1d9eeafe8129) e mantivemos `CONFIG_QCA_CLD_WLAN=m`. O ramo vinha de outro telefone, mas a versão `5.2.022.3Y` correspondia à referência. Conferimos 429 importações e os caminhos de busca da configuração. Depois testamos Wi-Fi, SSH e downloads de pacotes. Os dados de calibração e os endereços de hardware vieram do próprio aparelho.

Verifique separadamente se um módulo pode ser carregado e quando fica disponível. Para o primeiro ponto, examine versões de símbolos, dependências, aliases e permissões. Para o segundo, parta da primeira solicitação e refaça o caminho até a origem.

## 4. Isolar os problemas no computador e reservar os testes de hardware para o telefone

Fizemos dois experimentos em QEMU ARM64 e incluímos controles com falhas.

| Experimento | Método | O que conseguimos avaliar |
| --- | --- | --- |
| Início da MIUI | Init, vendor e política da mesma versão, quatro árvores de dispositivos e dados de usuário vazios. Mantivemos controles com o sistema original e com Magisk. | Visibilidade do volume, solicitações de áudio e exFAT. Todos os grupos pararam à espera do Keymaster. |
| Carga de trabalho Linux | CLI ARM64 oficial do Droidspaces executando Debian, desktop, Java, SSH e Docker aninhado | PID 1, serviços, volumes persistentes e dependência de chamadas de sistema desativadas |
| Controles com falhas | Reutilizar módulos incompatíveis ou deixar incompletas as condições para a nova montagem | Capacidade das verificações de detectar erros. Com os drivers antigos, as 23 solicitações de áudio acusaram erro de versão. |

Nas quatro últimas repetições da etapa inicial, a montagem ficou pronta cerca de **15,3 a 15,9 segundos simulados** antes do carregamento do áudio. As quatro carregaram os 26 módulos de áudio e o exFAT. O QEMU não tem o hardware de segurança deste telefone. Assim, não pudemos validar o desbloqueio dos dados do usuário, a tela inicial da MIUI, o rádio ou o consumo de energia. A ordem se manteve, mas o intervalo real no aparelho continua desconhecido.

### O que aprendemos sobre o RTIC

Tanto a imagem de fábrica quanto a imagem Magisk funcional tinham os registros Qualcomm RTIC correspondentes. Não tínhamos as mesmas ferramentas e entradas do fabricante para a nossa compilação. Não geramos novas medições nem reutilizamos as antigas. Duas inicializações temporárias e a inicialização normal posterior funcionaram neste aparelho desbloqueado. Isso só demonstra que não houve bloqueio de inicialização nesses testes. A equivalência da proteção de integridade em execução e o comportamento em outros aparelhos ou bootloaders continuam sem comprovação.

<a id="vintf"></a>

## 5. Rastrear um aviso de inicialização até uma opção de configuração

Na primeira inicialização temporária, a MIUI abriu com Wi-Fi e serviços de áudio funcionando. Ainda assim o Android informou um problema interno do aparelho. Esta linha de log foi mais útil que o alerta genérico.

```text
Vendor interface is incompatible, error=1
```

O manifesto do aparelho selecionava o nível 3 da matriz de compatibilidade do framework. Pelas regras correspondentes do Linux 4.14, 192 dos 193 requisitos aplicáveis ao kernel passaram. O único conflito era `CONFIG_SYSVIPC`. O firmware exigia a opção desativada e nós a tínhamos habilitado para os contêineres. Veja as [regras de compatibilidade VINTF do Android](https://source.android.com/docs/core/architecture/vintf/match-rules).

Também queríamos um sufixo personalizado para o kernel. Para isolar as duas mudanças, resolvemos quatro configurações e as comparamos com os mesmos manifestos da MIUI.

| Configuração | Sufixo original | Sufixo personalizado |
| --- | --- | --- |
| `CONFIG_SYSVIPC=y` | 192/193, conflito offline e aviso no primeiro teste físico | 192/193, conflito offline |
| `CONFIG_SYSVIPC=n` | 193/193, aprovado offline | 193/193, aprovado offline e sem aviso no segundo teste físico |

O Kconfig resolveu as quatro combinações. Só fizemos compilação completa e inicialização temporária para o sufixo original com SysV ligado e o personalizado com SysV desligado. No início, 39 arquivos XML deixavam incompleta a parte do framework e a verificação geral retornava `-19`. Obtivemos os dados faltantes do firmware completo correspondente e executamos o libvintf do Android 11 com 14 arquivos do sistema e 36 de vendor/ODM. A configuração de fábrica passou nos mesmos testes. Os 193 itens cobrem apenas os requisitos do kernel. Não equivalem a uma pontuação CTS ou VTS.

### Namespaces de IPC sem System V IPC

As [dependências do Kconfig](https://github.com/torvalds/linux/blob/v4.14/init/Kconfig#L835-L844) do Linux 4.14 aceitam SYSVIPC ou POSIX_MQUEUE para fornecer o mecanismo de IPC necessário ao IPC_NS. Chegamos à combinação abaixo.

```text
CONFIG_NAMESPACES=y
CONFIG_PID_NS=y
CONFIG_IPC_NS=y
CONFIG_POSIX_MQUEUE=y
# CONFIG_SYSVIPC is not set
```

Uma chamada de memória compartilhada System V retornou `ENOSYS` no QEMU. Em outro controle, processos pai e filho em namespaces de IPC distintos trocaram mensagens de forma independente em filas POSIX de nomes idênticos. Em seguida iniciamos o Debian e os serviços desejados. **Aplicativos que dependem de memória compartilhada, semáforos ou filas de mensagens SysV ainda podem falhar.** Reavalie essa escolha se seu firmware permitir SYSVIPC ou se suas aplicações exigirem esse recurso.

Depois de resolver as dependências, mudar apenas o sufixo e o IPC resultou em quatro mudanças de configuração. Dos 3.243 símbolos importados pelos módulos, 1.664 tiveram o checksum de versão alterado entre os testes. Por isso também geramos de novo o volume de drivers.

## 6. Identificar o kernel ativo no aparelho

Guardamos separadamente o `boot` de fábrica da mesma versão e o `boot` Magisk em funcionamento. No computador conferimos os arquivos, a versão do firmware, o tamanho da partição e a identificação por Fastboot via USB. Os backups atendem a objetivos de recuperação diferentes. Não ensaiamos a gravação de uma restauração no telefone. O ADB sem fio pode ficar indisponível após uma falha de inicialização.

1. **Duas inicializações temporárias.** Em cada teste confirmamos a identidade do aparelho e a autorização, iniciamos uma vez com a imagem de teste e comparamos `uname -r`, `/proc/config.gz` e `/sys/kernel/notes` com a compilação correspondente. A resposta `OKAY` do Fastboot por si só diz pouco sobre o kernel ativo.
2. **Testes de hardware para o dia a dia.** Verificamos o desbloqueio dos dados, Magisk, SELinux, Wi-Fi, placas de som, módulos ativos e logs de compatibilidade. O primeiro aviso apareceu depois que a tela inicial já estava disponível.
3. **Instalação persistente em separado.** Após o segundo teste, conferimos o corpo da imagem testada, o cabeçalho, o ramdisk anterior e os metadados do rodapé da partição. Fizemos uma gravação em `boot` desse telefone e duas releituras completas que coincidiram. Os hashes de `dtbo` e `vbmeta` não mudaram. A imagem de teste, o kernel `Image-dtb` e a imagem da partição completa têm três finalidades distintas.

Este aparelho usava partição boot de 128 MiB e cabeçalho v1. Não presuma os mesmos parâmetros em outros aparelhos. A imagem personalizada não tem assinatura Xiaomi. O Android pode escrever nos dados do usuário durante uma inicialização temporária. Se você não consegue recuperar o telefone por conta própria, limite-se às verificações somente leitura e aos testes no computador.

<a id="userspace"></a>

## 7. Iniciar o Debian sozinho antes de adicionar o desktop

O telefone usava o [Droidspaces 7.6.0](https://github.com/ravindu644/Droidspaces-OSS/releases/tag/v7.6.0) e seu [sistema de arquivos raiz ARM64](https://github.com/Droidspaces/Droidspaces-rootfs-builder). Mantivemos o Magisk, seguimos o [procedimento oficial de instalação](https://www.droidspaces.org/docs/installation-android.html) do serviço de fundo e importamos um único sistema Debian. Os demais clientes instalados no telefone não criaram um segundo sistema.

Começamos com NAT e uma imagem esparsa ext4 de 8 GiB. Início automático, compartilhamento do armazenamento Android e acesso ao hardware ficaram desativados. Após confirmar o systemd como PID 1, testamos repositórios de pacotes, Java e Docker. Só depois de estabilizar o desktop adicionamos encaminhamento SSH, acesso exclusivo à GPU e início automático. Imagens esparsas crescem com a escrita. Monitore o espaço livre no Debian e no Android conforme as imagens Docker se acumulam.

### Um kernel antigo diante de um espaço de usuário mais novo

A MIUI oferecia vários controladores cgroup v1 e uma montagem v2 em `/dev/cg2_bpf` sem um conjunto completo de controladores utilizáveis. O Android precisava dos nomes originais de cpuset. O kernel preservou os arquivos sem prefixo e forneceu aliases com prefixo. Com `force_cgroupv1=1`, o Droidspaces passou `SYSTEMD_CGROUP_ENABLE_LEGACY_FORCE=1` antes de iniciar o systemd.

[O systemd 258 removeu o suporte ao cgroup v1](https://github.com/systemd/systemd/releases/tag/v258). Verifique a versão do systemd da imagem e a hierarquia do hospedeiro antes de trocar de imagem. Um `export` em um shell aberto mais tarde não muda o PID 1 já em execução.

### Testes dos serviços

- **Java** — Um serviço Java 21 restrito ao loopback retornou três respostas corretas com contagens de 1 a 3. Encerramos o serviço ao fim do teste.
- **Docker** — As tarefas ARM64 usaram `overlay2` e `cgroupfs` v1. Compartilhamos um volume entre tarefas e enviamos solicitações HTTP por uma ponte para uma porta publicada apenas no loopback. Depois da limpeza, as quantidades de tarefas, imagens e volumes temporários voltaram a zero. Outros modos de rede e orquestração exigem testes próprios.
- **Início automático** — Após uma reinicialização normal, o Droidspaces registrou 1 contêiner iniciado e 0 falhas. SSH, Docker e desktop iniciaram com 0 unidades systemd em falha. Em uma ocasião, a primeira conexão SSH expirou e outra funcionou segundos depois. Além de `network-online.target`, o serviço do desktop aguarda um endereço e uma rota padrão.

## 8. Três problemas distintos no desktop

### Os títulos das janelas ainda mostram quadrados

Instalar `fonts-wqy-microhei` resolveu o conteúdo das janelas, mas os títulos ainda mostravam quadrados com dígitos hexadecimais. O processo que desenha os títulos, `xfwm4`, já estava rodando antes da instalação. Atualizar ícones e painéis deixou esse processo em execução. Definimos WenQuanYi Micro Hei tanto para a interface quanto para os títulos, salvamos o trabalho e reabrimos a sessão inteira do XFCE. Uma janela com `传感器查看器` (“Visualizador de sensores”) no corpo e no título confirmou a exibição de caracteres chineses. Não testamos separadamente um método de entrada em chinês.

### Acessar o mesmo desktop no telefone e no computador

No telefone de desenvolvimento, o AVNC acessava a porta `5901` no endereço interno do Debian. O computador só precisava da porta SSH do telefone na rede local. Usamos `2222 → 22`, uma chave pública dedicada a uma conta comum, restrições de origem e desativamos o acesso por senha e o login remoto de root. O cliente VNC do computador usava um túnel SSH com escuta local em `127.0.0.1`. Mantivemos a porta `5901` fora da rede doméstica. No [modelo da versão publicada](DEPLOY.md), o servidor escuta apenas no loopback.

Em `ssh mi9`, `mi9` é um apelido local do OpenSSH que reúne endereço, porta, usuário e caminho da chave. O FinalShell pode armazenar uma sessão própria com o mesmo nome. Para uso normal via Wi-Fi, não é necessário USB nem ADB sem fio. Atualize o endereço se o IP do telefone mudar e verifique a impressão digital do servidor por uma via independente no primeiro acesso ou após uma alteração.

### Comprovar que a GPU realmente desenha

Ao liberar a GPU para o contêiner, o Xtigervnc inicialmente selecionou de forma automática um nó de renderização e demorou a abrir a porta. Separamos a exibição virtual da renderização dos aplicativos.

| Etapa | Método | Evidência |
| --- | --- | --- |
| Tela virtual | Iniciar Xtigervnc com `-rendernode ""` e exibição por software | A porta `5901` fica em escuta e o desktop aparece tanto no AVNC quanto no computador. |
| Gráficos dos aplicativos | Mesa com suporte a KGSL usa Zink para traduzir OpenGL em Vulkan e Turnip para acessar a Adreno 640 | `Accelerated: yes`, renderizador com `Turnip Adreno (TM) 640` e processo abrindo `/dev/kgsl-3d0`. |
| Pixels | Desenhar triângulos de duas cores diferentes no mesmo desktop | `glReadPixels` e `XGetImage` do X11 coincidem no mesmo ponto dos dois quadros. |

A existência do dispositivo não prova que o aplicativo usou a GPU. Um triângulo visível também poderia ter sido renderizado por software. Conferimos o renderizador e o resultado exibido e repetimos os dois quadros após uma reinicialização na sessão XFCE real. **A evidência cobre aplicativos OpenGL.** A codificação do VNC por hardware, a decodificação de vídeo do navegador e a compatibilidade com todos os aplicativos ainda não foram testadas.

## 9. Problemas no uso diário

O download de 27,5 MB para `hardinfo` e `fastfetch` ainda não tinha terminado após vários minutos. Comparamos espelhos no mesmo telefone com o mesmo pacote ARM64. Tsinghua e Alibaba entregaram o arquivo correto. Naquele momento, o índice de atualizações comuns da Tsinghua estava mais próximo do oficial. Mudamos o repositório principal e o de atualizações comuns para HTTPS da Tsinghua e mantivemos o HTTPS oficial do Debian para atualizações de segurança. O espelho de segurança estava cerca de quatro horas atrasado, em linha com o [aviso de sincronização da Tsinghua, em chinês](https://mirrors.tuna.tsinghua.edu.cn/help/debian/).

O rootfs tinha uma rotina automática de limpeza do cache. Confirmamos que a instalação ainda estava na fase de download, esperamos a liberação do bloqueio após a interrupção e removemos apenas o pacote parcial. Excluímos temporariamente a rotina de limpeza na atualização do índice, conferimos que 20 pacotes completos permaneceram inalterados e baixamos só os 20,7 MB restantes. O APT registrou cerca de dois segundos para essa transferência. A extração e a configuração levaram mais algumas dezenas de segundos. A velocidade reflete as condições daquela rede naquele momento.

No Debian 13, `hardinfo` é um pacote de transição. Execute `hardinfo2` ou escolha `硬件信息` (“Informações de hardware”) no menu em chinês. O `fastfetch` indicou o SM8150 de oito núcleos e o kernel personalizado. O kernel compartilhado e as permissões do contêiner determinam o que as ferramentas conseguem ver.

<a id="verification"></a>

## 10. O que o experimento demonstrou

| Verificação | Situação | Escopo |
| --- | --- | --- |
| Coexistência | Testada | Tela inicial e desbloqueio da MIUI, Magisk e SELinux Enforcing |
| Drivers compatíveis | Testados | 34 módulos e 4 índices verificados. 29 ativos no telefone. Placa de som e serviço de áudio presentes. Alguns caminhos de áudio ainda sem teste. |
| Telefone e computador | Testados | AVNC, túnel VNC no computador, SSH por Wi-Fi, SSH de contingência por USB e SFTP por Wi-Fi |
| Desktop e gráficos | Testados | Títulos em chinês, desktop 1280 × 720, renderização OpenGL e leitura de pixels em dois quadros |
| Serviços e reinício | Testados | Requisições Java, tarefas e ponte Docker, início automático do contêiner e dos serviços após uma reinicialização completa normal |
| Rede móvel | Relato posterior do proprietário | Sem SIM no primeiro teste. Depois o proprietário confirmou SIM, chamadas e dados móveis funcionando. Sem medições independentes. |
| Uso prolongado | Relato do proprietário | Temperatura, consumo e estabilidade diária relatados como normais. Sem série temporal, duração uniforme ou ensaio de recuperação após OTA. |
| Segurança equivalente e recuperação | Sem comprovação | Sem assinatura do fabricante, dados RTIC correspondentes, execução completa de CTS/VTS ou restauração gravada no aparelho físico |

O Droidspaces 7.6.0 também pode alterar o limite de processos em segundo plano e os modos de inatividade leve e profunda do Android ao iniciar. Restauramos as configurações anteriores após o teste. Elas podem mudar de novo na próxima inicialização. Android e o contêiner privilegiado padrão compartilham o kernel. Mesmo com SELinux Enforcing, evite depender desse ambiente para isolar tarefas não confiáveis.

**Para adaptar outro aparelho**, registre o que falta no sistema de fábrica, quando o Android precisa de cada driver e como reconhecer o sucesso da carga de trabalho real. Esses três registros ajudam a decidir se vale mudar o kernel, ajustar o espaço de usuário ou parar.

## Para saber mais

| Objetivo | Guia |
| --- | --- |
| Comparar opções do kernel e examinar o volume de drivers | [Notas de configuração e compilação do kernel](KERNEL.md) |
| Configurar Debian, SSH, VNC e testes de GPU | [Notas de uso do Debian](DEBIAN.md) |
| Adaptar outro telefone ou comunicar um resultado comparável | [Verificações por etapa e solução de problemas](CHECKLIST.md) |

Tanto sucessos quanto falhas ajudam. Inclua o codinome, o firmware, o ramo do kernel, as versões do Droidspaces e do systemd e a última verificação bem-sucedida. Exclua imagens boot completas, arquivos de calibração, contas, chaves, endereços de rede e logs brutos.

---

Próximo · [Notas de configuração e compilação do kernel](KERNEL.md)

[Início em português](../README.pt-BR.md) · [Índice da documentação](INDEX.md)
