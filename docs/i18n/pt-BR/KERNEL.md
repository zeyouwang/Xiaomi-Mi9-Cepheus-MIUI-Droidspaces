# Notas de configuração e compilação do kernel

[Início em português](../README.pt-BR.md) · [Índice da documentação](INDEX.md)

Estas comparações mostram quais mudanças fizeram diferença neste `cepheus`. Use-as para planejar seus próprios testes. **Não cole as tabelas em um defconfig.** Uma opção pode afetar outras, a disposição de estruturas, versões de módulos e verificações de compatibilidade do Android.

## 59 opções em quatro etapas

| Coluna | Origem |
| --- | --- |
| Original | `/proc/config.gz` na MIUI `V12.5.6.0.RFACNXM`, igual à configuração incorporada à imagem boot de fábrica |
| Primeira compilação | Primeira configuração resolvida pelo Kconfig a partir de `cepheus_defconfig`, compilada apenas no computador |
| Teste 1 | Configuração ativa após a primeira inicialização temporária no telefone, idêntica byte a byte ao primeiro `.config` candidato |
| Teste 2 | Configuração ativa após a segunda inicialização temporária, idêntica byte a byte ao `.config` final. A identidade do kernel foi conferida novamente depois da instalação persistente. |

`y` indica recurso incorporado, `m` um módulo, `n` desativação explícita e `—` ausência no texto. A configuração original omitia `QCA_CLD_WLAN`, embora o telefone carregasse `wlan`. Verifique compilações externas antes de interpretar uma ausência como falta de suporte. `SYSVIPC_COMPAT` e `SYSVIPC_SYSCTL` desapareceram com a dependência no segundo teste.

### Namespaces e chamadas de sistema

| Opção sem `CONFIG_` | Original | Primeira compilação | Teste 1 | Teste 2 |
| --- | :---: | :---: | :---: | :---: |
| `NAMESPACES` | y | y | y | y |
| `PID_NS` | n | n | y | y |
| `IPC_NS` | — | — | y | y |
| `USER_NS` | n | n | y | y |
| `UTS_NS` | y | y | y | y |
| `NET_NS` | y | y | y | y |
| `POSIX_MQUEUE` | n | n | y | y |
| `SYSVIPC` | n | n | y | n |
| `SYSVIPC_COMPAT` | — | — | y | — |
| `SYSVIPC_SYSCTL` | — | — | y | — |
| `SECCOMP` | y | y | y | y |
| `SECCOMP_FILTER` | y | y | y | y |

### Grupos de controle e recursos

| Opção sem `CONFIG_` | Original | Primeira compilação | Teste 1 | Teste 2 |
| --- | :---: | :---: | :---: | :---: |
| `CGROUPS` | y | y | y | y |
| `CGROUP_PIDS` | n | n | y | y |
| `CGROUP_DEVICE` | n | n | y | y |
| `CGROUP_FREEZER` | y | y | y | y |
| `CGROUP_CPUACCT` | y | y | y | y |
| `CGROUP_NET_PRIO` | n | n | y | y |
| `CGROUP_BPF` | y | y | y | y |
| `CPUSETS` | y | y | y | y |
| `MEMCG` | y | y | y | y |
| `MEMCG_SWAP` | y | y | y | y |
| `CGROUP_SCHED` | y | y | y | y |
| `FAIR_GROUP_SCHED` | y | y | y | y |
| `CFS_BANDWIDTH` | — | — | — | — |
| `SCHED_WALT` | y | y | y | y |

### Armazenamento e dispositivos

| Opção sem `CONFIG_` | Original | Primeira compilação | Teste 1 | Teste 2 |
| --- | :---: | :---: | :---: | :---: |
| `BLK_DEV_LOOP` | y | y | y | y |
| `BLK_DEV_DM` | y | y | y | y |
| `DM_VERITY` | y | y | y | y |
| `EXT4_FS` | y | y | y | y |
| `OVERLAY_FS` | y | y | y | y |
| `TMPFS_XATTR` | y | y | y | y |
| `DEVTMPFS` | n | n | n | n |
| `EXFAT_FS` | — | — | m | m |
| `TRUSTY` | y | — | y | y |
| `SECURITY_SELINUX` | y | y | y | y |

### Rede e Docker

| Opção sem `CONFIG_` | Original | Primeira compilação | Teste 1 | Teste 2 |
| --- | :---: | :---: | :---: | :---: |
| `VETH` | y | y | y | y |
| `BRIDGE` | y | y | y | y |
| `BRIDGE_NETFILTER` | m | y | y | y |
| `NETFILTER_XT_MATCH_ADDRTYPE` | n | n | y | y |
| `NETFILTER_XT_MATCH_CONNTRACK` | y | y | y | y |
| `IP_NF_NAT` | y | y | y | y |
| `IP_NF_TARGET_MASQUERADE` | y | y | y | y |
| `NF_TABLES` | n | n | y | y |
| `IP6_NF_NAT` | n | n | y | y |
| `MACVLAN` | n | n | y | y |
| `VXLAN` | n | n | y | y |
| `TUN` | y | y | y | y |

### Módulos, tela e releitura no aparelho

| Opção sem `CONFIG_` | Original | Primeira compilação | Teste 1 | Teste 2 |
| --- | :---: | :---: | :---: | :---: |
| `MODULES` | y | n | y | y |
| `MODVERSIONS` | y | — | y | y |
| `MODULE_UNLOAD` | y | — | y | y |
| `MODULE_FORCE_LOAD` | n | — | n | n |
| `MODULE_FORCE_UNLOAD` | n | — | n | n |
| `MODULE_SIG` | n | — | n | n |
| `QCA_CLD_WLAN` | — | y | m | m |
| `QCOM_KGSL` | y | y | y | y |
| `DRM_MSM` | y | y | y | y |
| `IKCONFIG` | y | y | y | y |
| `IKCONFIG_PROC` | y | y | y | y |

## Fixar em conjunto as entradas relacionadas

| Entrada | Nossa escolha | O que conferir em outro telefone |
| --- | --- | --- |
| Kernel | [kmou424, miui-r-base](https://github.com/kmou424/android_kernel_xiaomi_sm8150/tree/073dc077f092daafa947b85fd87b0a5516339098) `073dc077f092` | defconfig, painel, interfaces da placa, combinações DTB/DTBO e parâmetros de boot |
| Rede sem fio | [MiCode WLAN, vayu-r-oss](https://github.com/MiCode/vendor_qcom_opensource_wlan/tree/31ccc834535a82eaa9ef7134a8ee1d9eeafe8129) `31ccc834535a` | Condições de compilação da plataforma, versão, solicitações de firmware, configuração e calibração do próprio telefone |
| Referência do contêiner | [Droidspaces v7.6.0](https://github.com/ravindu644/Droidspaces-OSS/releases/tag/v7.6.0) `863eed3ccdef` | Executar a CLI correspondente e registrar recursos obrigatórios e opcionais. |
| Ferramentas | Ubuntu 22.04, Clang/LLD 14, ferramentas cruzadas GNU AArch64 e ARM, DTC, libufdt, kmod, e2fsprogs | Dependências do computador, identificador da compilação, scripts de mesclagem, ordem dos patches e recompilação independente |
| Testes Android | Pacote MIUI correspondente e manifestos do aparelho físico, libvintf do Android 11 `android-11.0.0_r48` | API de lançamento, FCM de destino e manifestos completos de sistema e vendor/ODM |

### Resolver a configuração a partir dos fontes

O **exemplo de configuração** a seguir pressupõe um ambiente Linux de compilação pronto. Trabalhe na raiz dos fontes do kernel e use uma pasta de saída nova para evitar objetos antigos. Isso resolve apenas a configuração de base. A compilação da adaptação completa exige o restante do projeto.

```bash
set -eu
out=$(mktemp -d)
export ARCH=arm64 SUBARCH=arm64
export CROSS_COMPILE=aarch64-linux-gnu-
export CROSS_COMPILE_ARM32=arm-linux-gnueabi-
export CROSS_COMPILE_COMPAT=arm-linux-gnueabi-
export CLANG_TRIPLE=aarch64-linux-gnu-
make O="$out" CC=clang LD=ld.lld HOSTCC=gcc HOSTCXX=g++ PYTHON=python3 cepheus_defconfig
make O="$out" CC=clang LD=ld.lld HOSTCC=gcc HOSTCXX=g++ PYTHON=python3 olddefconfig
printf 'Resolved configuration at %s/.config\n' "$out"
```

Execute `olddefconfig` de novo após cada grupo de mudanças e compare os resultados. Se uma opção desaparecer, examine `depends on` e `select` e confirme que a implementação existe nesta árvore. A primeira compilação também exigiu ajustes no DTC antigo, nos scripts de empacotamento e na escolha do modelo para a configuração incorporada. Guarde separadamente a árvore original e as diferenças de cada etapa para identificar os efeitos de cada mudança.

### Avaliar dois patches para kernels sem GKI

O [guia de configuração do Droidspaces](https://www.droidspaces.org/docs/kernel-configuration.html) é um ponto de partida. Examinamos dois patches associados à versão 7.6.0.

- A correção de `xt_qtaguid` se aplica a `net/netfilter/xt_qtaguid.c`, ausente na árvore escolhida. Registramos a correção como inaplicável e não adicionamos essa implementação.
- Os cpusets antigos do Android usam `noprefix`. Alguns clientes esperam `cpus` e outros, `cpuset.cpus`. Mantivemos os originais na hierarquia antiga e acrescentamos aliases com prefixo por controlador. Incluímos a limpeza em caso de falha de criação e na remoção. Testamos montagem, leitura, desmontagem e recriação. Os aliases só resolvem os nomes. Não fornecem controladores ausentes.

A compilação final manteve `DEVTMPFS=n`. Com esta versão e a forma de configurar os dispositivos, o experimento no computador passou nas verificações obrigatórias do Droidspaces. Faltavam recursos opcionais como devtmpfs, APIs de montagem novas, montagens bind com mapeamento de IDs e cotas de CPU. Não copie essa opção sem avaliar seu ambiente. Nem todos os limites de recursos foram testados.

## Por que o volume de drivers exige duas etapas de vinculação

A incorporação dos módulos após a primeira compilação provoca nova vinculação do kernel. O kernel final, os módulos e a tabela de símbolos precisam continuar compatíveis.

1. **Inventariar o firmware.** Registre separadamente nome em disco, nome interno, nome solicitado e gatilho. Por exemplo, `qca_cld3_wlan.ko` se torna `wlan` após o carregamento. Expanda as dependências usando scripts e índices de fábrica e inclua módulos opcionais inativos no momento.
2. **Compilar tudo e conferir os símbolos.** Gere as exportações do kernel e dos módulos com a configuração real. Confira nomes, provedores e versões de cada importação por módulo. As duas rodadas exportaram 12.744 símbolos, mas 8.656 checksums de versão mudaram. Só os nomes, as contagens ou a versão do kernel não mostrariam isso. `modules_prepare` sozinho não gera a tabela completa de versões que MODVERSIONS exige. Veja o [guia de módulos do Kbuild](https://docs.kernel.org/kbuild/modules.html).
3. **Montar o sistema de arquivos.** Coloque os 26 módulos de áudio e os outros 8 no volume somente leitura. Confira `modules.dep`, `modules.alias`, `modules.softdep` e `modules.load`, além de permissões, proprietários e rótulos SELinux. Problemas em diretórios e rótulos podem bloquear o carregamento antes da conferência de símbolos.
4. **Incorporar e vincular de novo.** Inclua o volume compactado e depois compare as exportações e os arquivos de módulos após a vinculação. Se as interfaces ou o conteúdo dos módulos mudaram, recompile os componentes correspondentes. Por fim, repita a conferência com uma compilação independente.
5. **Conferir a partir da imagem empacotada.** Extraia o kernel, os quatro DTBs e o ramdisk e depois o volume interno do kernel. Confira 8.192 blocos de dados, 65 blocos da árvore de hashes, 38 arquivos e 3.243 registros de importação. Isso demonstra a consistência interna do volume personalizado. Não fornece assinatura do fabricante.

Para um `.ko` local no Linux, defina `KO` como o caminho do módulo e `OUT` como a pasta de saída do kernel correspondente. As verificações a seguir apenas leem arquivos.

```bash
modinfo -F name "$KO"
modinfo -F vermagic "$KO"
modinfo -F depends "$KO"
modprobe --dump-modversions "$KO" | grep -w module_layout
awk '$2 == "module_layout" {print $1, $2, $3}' "$OUT/Module.symvers"
```

As duas últimas linhas fazem uma triagem rápida. Se a saída for vazia, confira `CONFIG_MODVERSIONS`, a versão da ferramenta e a procedência do arquivo. Mesmo com um símbolo correspondente, faltam as demais importações e as dependências entre módulos. Consulte o [manual do modprobe do kmod no Debian](https://manpages.debian.org/trixie/kmod/modprobe.8.en.html) sobre esse modo somente leitura.

## Disponibilizar o volume antes da primeira solicitação

Adicionamos um nó `/firmware/android/fstab/cepheusmods` inicialmente desativado a cada uma das quatro árvores base, sem alterar nós ou propriedades existentes. Mantivemos o DTBO de fábrica. O DTBO gerado localmente tinha uma entrada e o de fábrica, 20. Eles não são intercambiáveis.

- No início, confira a plataforma com os metadados do volume. Um dispositivo de bloco somente leitura fornece os dados sem carregar módulos.
- Crie um mapeamento dm-verity separado, somente leitura, e confira se há conflitos antes de expor a entrada de montagem. Os números dos mapeamentos dependem do aparelho.
- A montagem inicial do Android disponibiliza o volume em `/vendor/lib/modules` com `ro,nosuid,nodev,noexec`. Consulte o [processamento do fstab no Android 11](https://android.googlesource.com/platform/system/core/+/refs/heads/android11-release/fs_mgr/fs_mgr_fstab.cpp) e as [etapas de inicialização do Magisk](https://topjohnwu.github.io/Magisk/guides.html) para entender a ordem.
- Registre os módulos quando entram e saem do estado ativo. O registrador não insere módulos. Sem o mapeamento esperado, a nova montagem não fica visível. No controle, isso expôs os módulos antigos incompatíveis. Prepare uma via de recuperação independente.

O volume final ocupava cerca de 5,17 MiB compactado e 32,25 MiB expandido, além dos custos do kernel e do mapeamento. Diferencie tamanho de armazenamento, memória de carregamento declarada pelo kernel ARM64 e memória real após a inicialização. O tamanho de `boot.img` só informa a primeira medida.

## Interpretar os quatro registros simulados

As repetições rigorosas usaram uma extração nova da compilação final e a mesma sobreposição de fábrica. Os tempos da saída serial do QEMU só servem para ordenar os eventos da mesma execução.

| Árvore base | Montagem pronta | Script de áudio original | Antecedência | Áudio / com exFAT |
| --- | ---: | ---: | ---: | ---: |
| SM8150P v1 | 14.04 s | 29.64 s | 15.60 s | 26 / 27 |
| SM8150 v1 | 14.65 s | 29.94 s | 15.29 s | 26 / 27 |
| SM8150P v2 | 14.21 s | 29.50 s | 15.29 s | 26 / 27 |
| SM8150 v2 | 14.49 s | 30.41 s | 15.92 s | 26 / 27 |

Um carregador de teste separado emitiu 67 solicitações por placa e deixou 34 módulos distintos ativos em cada caso. Ele não reproduzia todas as condições que acionam a MIUI. Uma amostra no telefone tinha 29 módulos ativos. Os números medem coisas diferentes.

Um registro anterior duplicou um evento de primeira leitura. A verificação rigorosa o classificou como falha. Preservamos o registro e repetimos os quatro casos nas mesmas condições. Conte as montagens, os eventos de registro de cada módulo e os códigos de saída de processos antes de interpretar uma linha duplicada como segundo carregamento.

## O que uma recompilação independente exige

As notas de desenvolvimento isoladas não incluíam uma série revisada de patches, versões fixas das ferramentas, código de adaptação da placa, ferramentas para gerar e verificar o volume, entradas de firmware substituíveis, regras para empacotar boot e um guia de compilação independente. Clonar o projeto de origem e copiar a tabela não reproduz a montagem inicial. Consulte o [kit de código-fonte RC1](SOURCE.md) e as [instruções de compilação](BUILD.md) para ver o material fornecido agora.

Continuam em aberto avisos do compilador, diferenças nas interfaces privadas de escalonamento da MIUI, testes prolongados de regressões em amplificadores e tela, ausência das medições RTIC e falta de ensaio de recuperação no aparelho físico.

---

Próximo · [Notas de uso do Debian](DEBIAN.md)

[Início em português](../README.pt-BR.md) · [Índice da documentação](INDEX.md)
