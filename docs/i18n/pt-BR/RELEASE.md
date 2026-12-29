# Qual arquivo do RC1 baixar

[Início em português](../README.pt-BR.md) · [Índice da documentação](INDEX.md)

Esta versão se destina ao Xiaomi Mi 9 padrão (`cepheus`) com MIUI da China continental `V12.5.6.0.RFACNXM` e Android 11. O kernel do pacote é o `4.14.190-perf-mi9ds`.

O mantenedor testou este kernel RC1 em um Mi 9. A MIUI iniciou normalmente. O desbloqueio por impressão digital, a recepção do sinal de celular, o Wi-Fi e as chamadas de voz funcionaram sem problemas no uso diário.

> [!WARNING]
> O instalador do Magisk continua experimental. A gravação e a reversão foram testadas apenas em simulação. A restauração de um backup externo ainda não foi testada no aparelho. Confira o modelo, o firmware e o backup guardado fora do telefone. Não use o instalador direto se já tiver um kernel personalizado. Remover o módulo não restaura a partição `boot` original.

## Downloads

| Arquivo | Quando usar |
| --- | --- |
| [Mi9-Cepheus-RC1-Magisk.zip](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Magisk.zip) | Instalador no aparelho, revisão 2. Exige o kernel original `4.14.180-perf-gb24d113` e o Magisk 31.1 oficial em funcionamento. Lê a partição boot diretamente. |
| [Mi9-Cepheus-RC1-Developer.zip](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Developer.zip) | Kit para Linux ou WSL 2. Inclui o kernel completo, os fontes de WLAN em separado, seis grupos de patches, ferramentas de implantação, código dos utilitários para Windows e um script de compilação offline. |
| [Mi9-Cepheus-RC1-Prebuilt.zip](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Prebuilt.zip) | Aplicativo para Windows e interface de linha de comando em Python para gerar uma imagem pessoal no computador a partir do seu próprio modelo com Magisk. |
| [Mi9-Cepheus-RC1-Installer-Source.zip](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Installer-Source.zip) | Código do instalador e dependências de compilação estática. Use com o ZIP Prebuilt para recompilar o instalador. Nunca grave este arquivo no aparelho. |
| [BackupOnly.ps1](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/BackupOnly.ps1) | Utilitário opcional para Windows que exporta o backup já criado pelo módulo via USB, usando o ADB instalado no computador. |
| [SHA256SUMS](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/SHA256SUMS) | Resumos SHA-256 dos cinco arquivos acima. Há uma [cópia no Git](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/blob/v1.0.0-rc1/releases/v1.0.0-rc1/SHA256SUMS). |

## Antes de começar

- **No telefone**, leia o guia de [instalação, backup e recuperação](MAGISK.md). Em Módulos, selecione somente o ZIP Magisk. A etapa inicial faz as verificações e cria um backup. Exporte o arquivo, confira a cópia independente e reinicie para ativar o módulo. O primeiro toque em Ação exibe um aviso. Um segundo toque após 3 a 90 segundos grava a partição boot se as verificações passarem.
- **Para desenvolver**, descompacte o ZIP externo Developer, deixe o arquivo de código-fonte intacto e execute `bash build.sh check`. O ZIP Source code gerado pelo GitHub tem outra estrutura.
- **Para usar o Linux**, instale separadamente o Droidspaces, o Debian e a interface gráfica. Confira a [implantação](DEPLOY.md) e as [notas sobre o aparelho de desenvolvimento](FIELD.md).

[Resultados dos testes](STATUS.md) · [Código e patches](SOURCE.md) · [Projetos de origem e licenças](SOURCES.md) · [Texto original da versão no GitHub, em chinês](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/tag/v1.0.0-rc1)

---

Próximo · [Instalador Magisk para Xiaomi Mi 9 · RC1 revisão 2](MAGISK.md)

[Início em português](../README.pt-BR.md) · [Índice da documentação](INDEX.md)
