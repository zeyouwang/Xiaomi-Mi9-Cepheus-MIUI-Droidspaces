<h1 align="center">Debian no Xiaomi Mi 9 com a MIUI</h1>

<p align="center"><strong>Xiaomi Mi 9 (cepheus) · MIUI 12.5 · Droidspaces · Debian ARM64</strong></p>

<p align="center">
  <a href="README.en.md">English</a> ·
  <a href="../../README.md">简体中文</a> ·
  <a href="README.tr.md">Türkçe</a> ·
  <a href="README.ja.md">日本語</a> ·
  <a href="README.id.md">Bahasa Indonesia</a> ·
  <strong>Português</strong> ·
  <a href="README.fr.md">Français</a>
</p>

O telefone continua iniciando a MIUI. O Debian roda em segundo plano no Droidspaces. Pelo computador, você pode gerenciar serviços via SSH ou acessar o XFCE em chinês por VNC. Este repositório reúne o código do kernel adaptado, as mudanças no carregamento inicial dos drivers, os patches, as ferramentas de compilação e as notas de implantação.

[Versão RC1](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/tag/v1.0.0-rc1) · [Instalação e recuperação (em inglês)](../../docs/MAGISK.en.md) · [Downloads complementares](#downloads-complementares) · [Guia de compilação](../../source/docs/BUILD.md) · [Testes no aparelho](../../notes/README.md) · [Resultados](../../docs/STATUS.md) · [Revisão antes da publicação](../../docs/RELEASE-REVIEW.md)

> [!WARNING]
> **A RC1 é experimental.** O protótipo executou Debian, Docker e aplicativos OpenGL na Adreno 640. O kernel e o instalador exatos desta RC1 só foram testados no computador. A inicialização e a recuperação em um aparelho físico ainda não foram verificadas. Gravar a partição `boot` pode impedir que o telefone inicie. Pare se já usa um kernel personalizado, se não tem uma cópia verificada fora do aparelho ou se não consegue restaurá-lo via Fastboot por USB.

## Por onde começar

**Quer apenas rodar o Debian?** Verifique primeiro se o Droidspaces aceita o kernel atual. Com acesso root e um kernel compatível, vá direto aos [downloads complementares](#downloads-complementares). A maior parte da documentação técnica detalhada está em chinês simplificado.

| Objetivo | Download ou guia | Primeiro passo |
| --- | --- | --- |
| Instalar o kernel no telefone | [ZIP do Magisk · 20.70 MiB](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Magisk.zip) | [Confira os requisitos e a recuperação](../../docs/MAGISK.en.md). Selecione o ZIP sem extrair. O instalador lê a imagem de boot do próprio aparelho. |
| Compilar ou modificar sem conexão | [ZIP para desenvolvedores · 212.45 MiB](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Developer.zip) | Extraia só o ZIP externo. Mantenha intacto o arquivo de código-fonte e execute `bash build.sh check` no diretório do pacote. |
| Usar um Droidspaces que já funciona | [Configuração do Debian](../../source/docs/DEPLOY.md) · [Área de trabalho e GPU](../../notes/docs/debian-notes.md) | Confira primeiro o contêiner e os serviços. |
| Criar uma imagem pessoal no PC | [Pacote pré-compilado para Windows · 20.71 MiB](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Prebuilt.zip) | No computador, [use seu próprio modelo do Magisk](../../docs/WINDOWS.md). |

[Somas SHA-256](../../releases/v1.0.0-rc1/SHA256SUMS) · [Código-fonte do instalador](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Installer-Source.zip) · [Exportador de backup opcional para Windows](../../tools/magisk/BackupOnly.ps1) · [Verificação de arquivos e ferramentas](../../tools/README.md)

## Requisitos do instalador Magisk

| Item | Requisito ou resultado |
| --- | --- |
| Aparelho | Xiaomi Mi 9 padrão `cepheus`, Snapdragon 855. Não compatível com 9 SE e 9 Pro 5G. |
| Firmware | MIUI chinesa `V12.5.6.0.RFACNXM`, Android 11, ARM64, bootloader desbloqueado |
| Estado inicial | Kernel original `4.14.180-perf-gb24d113` e Magisk 31.1 oficial em funcionamento |
| Partições | Esquema sem A/B, `boot` de 128 MiB. Confirme o acesso via Fastboot por USB no computador. |
| Resultado | Kernel RC1 `4.14.190-perf-mi9ds`, mantendo a MIUI e o ramdisk do Magisk do próprio aparelho |
| Obtidos à parte | MIUI, imagem de boot pessoal, Magisk, Droidspaces, rootfs do Debian e APKs de terceiros |

Selecionar o ZIP em Módulos do Magisk inicia a verificação e o backup. **Copie `boot-before.img` para o computador e confira o tamanho (134217728 bytes) e o SHA-256 antes de reiniciar para ativar o módulo.** O primeiro toque em **Ação (Action)** exibe um aviso. Um segundo toque após 3 a 90 segundos grava `boot` se as verificações passarem. **Remover o módulo não restaura o kernel anterior.** Leia primeiro o [guia de recuperação](../../docs/MAGISK.en.md) e as [instruções originais em chinês](../../docs/MAGISK.md).

## Downloads complementares

Com root e um kernel compatível, comece com o Droidspaces e uma imagem do Debian. Acrescente o AVNC para ver o XFCE no telefone. A RC1 não inclui estes APKs ou imagens de sistema. O nome do projeto leva ao código-fonte e o número de versão à página de lançamento original. Em **Assets**, escolha o arquivo indicado. Outras versões exigem testes próprios.

| Projeto original | Versão registrada e arquivo | Uso |
| --- | --- | --- |
| [Droidspaces](https://github.com/ravindu644/Droidspaces-OSS) | [7.6.0](https://github.com/ravindu644/Droidspaces-OSS/releases/tag/v7.6.0) · `Droidspaces-universal-v7.6.0.apk` | Gerencia contêineres no Android. Siga o [guia oficial](https://www.droidspaces.org/docs/installation-android.html) para autorizar e instalar o serviço de segundo plano. |
| [Droidspaces rootfs](https://github.com/Droidspaces/Droidspaces-rootfs-builder) | [20261227-045649](https://github.com/Droidspaces/Droidspaces-rootfs-builder/releases/tag/v20261227-045649) · Debian 13 XFCE ARM64 | Importe uma vez. Pule esta etapa se o contêiner Debian já existir. |
| [AVNC](https://github.com/gujjwal00/avnc) | [3.3.1](https://github.com/gujjwal00/avnc/releases/tag/v3.3.1) · `AVNC-3.3.1.apk` | Conecta ao TigerVNC do Debian. Opcional para quem usa apenas SSH. |
| [Magisk](https://github.com/topjohnwu/Magisk) | [31.1](https://github.com/topjohnwu/Magisk/releases/tag/v31.1) · `Magisk-v31.1.apk` | O acesso root precisa estar ativo. Instalar apenas o APK não basta. Veja os [requisitos](../../docs/MAGISK.md). |
| [Anland](https://github.com/SuperTurtleDev/anland) | [5.24](https://github.com/SuperTurtleDev/anland/releases/tag/5.24) · `Anland-v5.24.apk` | Alternativa com [Wayland](https://www.droidspaces.org/docs/anland.html). O XFCE via VNC funciona sem ela. |
| [Tessera Linux](https://github.com/daryan044/tessera-linux) | [0.10.0](https://github.com/daryan044/tessera-linux/releases/tag/v0.10.0) · `tessera-v0.10.0.apk` | Ambiente Linux independente. Ignore se quiser manter apenas um Debian no Droidspaces. |

Escolha Debian 13 XFCE (`aarch64`) em **Repository** ou importe manualmente o arquivo abaixo. Use apenas uma das opções. O catálogo do aplicativo muda ao longo do tempo. Para reproduzir o ambiente de referência, use este arquivo.

```text
Debian-13-XFCE-Droidspaces-rootfs-aarch64-20261227-v20261227-045649.tar.xz
SHA-256  2166d5e4d64c6693c369c1e7b3b93b5271a3078af09d1721b6ca5da011c9c978
```

Quando o contêiner iniciar, siga o [guia do Debian](../../source/docs/DEPLOY.md) para configurar o SSH e a área de trabalho. No computador, você pode usar [OpenSSH](https://www.openssh.com/) e [TigerVNC Viewer](https://github.com/TigerVNC/tigervnc/releases). Consulte as [notas de conexão](../../notes/docs/debian-notes.md).

## Compilação a partir do Git

Use Ubuntu 22.04 x86_64 ou WSL 2 com Clang / LLD 14 e Python 3.10 ou superior. Instale as [dependências de compilação](../../source/docs/BUILD.md) e reserve pelo menos 12 GiB. Trabalhe como usuário comum em um sistema de arquivos Linux. O código contém links simbólicos e nomes reservados no Windows, como `aux.c`. No WSL, clone no diretório pessoal do Linux. Um repositório privado exige acesso autorizado.

```bash
cd "$HOME"
git clone --branch v1.0.0-rc1 --depth 1 https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces.git mi9-rc1
cd mi9-rc1
bash build.sh check
JOBS=6 OUT="$HOME/mi9-rc1-out" bash build.sh
```

`check` confere o manifesto, os links simbólicos, as permissões de execução e as dependências. A compilação completa gera o kernel e o driver WLAN separado, cria o volume de drivers, refaz a ligação do kernel e testa o empacotamento com um ramdisk simulado. O processo não se conecta ao telefone. Use um diretório de saída que ainda não exista. Depois de editar, escolha um novo `OUT` e execute `bash build.sh edited`.

**Nunca grave `dist/Image-dtb` diretamente.** Faltam o cabeçalho de boot do Android e o ramdisk do aparelho. Confira `dist/build.json` e `dist/SHA256SUMS`. O ZIP para desenvolvedores oferece `check`, `extract`, `edited` e compilação completa. O ZIP Source code gerado pelo GitHub tem uma estrutura diferente.

## Organização do repositório

| Local | Conteúdo |
| --- | --- |
| [Kernel](../../source/kernel/) · [WLAN](../../source/wlan/) | Kernel adaptado e driver Wi-Fi compilado separadamente |
| [Configuração](../../source/configs/cepheus.config) · [Seis grupos de patches](../../source/patches/series) · [Reconstruir a partir das fontes](../../docs/RECONSTRUCT.md) | Contêineres, áudio, tela, volume de módulos e plataforma. Patches já aplicados. |
| [Script de compilação](../../source/scripts/build.sh) · [Gerador de volume](../../source/scripts/volume.py) | Compilação, verificação de símbolos, drivers iniciais e árvores de dispositivos |
| [Ferramentas de implantação](../../source/deploy/) · [Exemplo de SSH](../../source/deploy/ssh-config.example) | Serviço de desktop, VNC, encaminhamento SSH e testes de GPU |
| [Instalador Magisk](../../tools/magisk/) · [Windows](../../tools/windows/) · [Python](../../tools/portable/) | Código dos pacotes e instruções para recriá-los |
| [Notas de engenharia](../../notes/README.md) · [Lista de verificação](../../notes/docs/validation.md) | Compatibilidade dos drivers na inicialização, MIUI, Debian e testes do desktop |

A MIUI e o Debian compartilham o kernel. Um volume somente leitura reúne 34 módulos e 4 índices da mesma compilação para manter a ordem de carregamento dos drivers da MIUI. A WLAN continua modular. Os namespaces IPC e as filas de mensagens POSIX estão ativos. O System V IPC fica desativado por compatibilidade com o Android. Verifique separadamente os aplicativos que dependem dele.

## Licenças e contribuições

[Escopo das licenças](../../LICENSE.md) · [Fontes e origem dos patches](../../source/docs/SOURCES.md) · [COPYING do kernel](../../source/kernel/COPYING) · [Dependências do instalador](../../tools/magisk/licenses/)

As ferramentas independentes originais de `zeyouwang` usam a licença [MIT](../../LICENSES/MIT.txt). A documentação original e as traduções usam [CC BY 4.0](../../LICENSES/CC-BY-4.0.txt). O kernel, os patches derivados e os componentes de terceiros mantêm seus termos. A redistribuição de firmware de hardware e de um cabeçalho de driver está [em análise](../../docs/RELEASE-REVIEW.md).

[Relate problemas ou contribua](../../CONTRIBUTING.md). Informe o codinome do aparelho, as versões do firmware, do kernel e dos programas, a etapa da falha e um resumo do erro sem dados pessoais. Não envie imagens de boot, logs brutos, senhas, chaves privadas ou identificadores do aparelho.
