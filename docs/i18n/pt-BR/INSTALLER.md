# Recompilar o instalador Magisk do Mi 9 RC1

[Início em português](../README.pt-BR.md) · [Índice da documentação](INDEX.md)

Estes fontes geram o ZIP usado no telefone. **Nunca instale o arquivo de código-fonte no Magisk.** A compilação e a auditoria são feitas no computador. O kernel RC1 foi testado no aparelho. A gravação e a recuperação pelo instalador foram testadas apenas em simulação.

## Compilar com os pacotes RC1

Trabalhe como usuário comum em Linux ou WSL 2. O ambiente de referência usou Ubuntu 22.04, Python 3.10.12, zlib 1.2.11, AArch64 GCC 11.4.0 e binutils 2.38. São necessários Bash, Python 3.10+, coreutils, dpkg, gcc-aarch64-linux-gnu, binutils-aarch64-linux-gnu e linux-libc-dev-arm64-cross. Extraia os fontes do instalador em um sistema de arquivos Linux e preserve as terminações de linha LF. Coloque `Mi9-Cepheus-RC1-Prebuilt.zip` intacto no diretório imediatamente acima.

```bash
sha256sum -c SHA256SUMS
python3 -I -B pack.py ../Mi9-Cepheus-RC1-Prebuilt.zip ../rebuilt.zip
sha256sum ../rebuilt.zip
```

O script aceita apenas um caminho de saída novo. Para o diretório temporário do conjunto de ferramentas, use um caminho ASCII sem espaços. As bibliotecas estáticas fornecidas têm os hashes verificados e são extraídas em uma área temporária. Não é necessário acessar a rede nem instalar pacotes ARM64. A tabela mostra os hashes de referência. Versões diferentes do compilador, das ferramentas ou da biblioteca de compressão podem alterar os bytes do ZIP.

| Arquivo | SHA-256 |
| --- | --- |
| Mi9-Cepheus-RC1-Prebuilt.zip | `0c829093a3c0ee82c0933a3f0c955365ae03a207468286870384481da3c79545` |
| dist/Image-dtb | `ce451a70034a4717581569419c9430b31f25157143658293a4f456e616906bf8` |
| Mi9-Cepheus-RC1-Magisk.zip | `751cabb0969f8e219a7b84a434587acb0679d1b57f5449a1e4dc438dbd65bf99` |
| Mi9-Cepheus-RC1-Developer.zip | `500355c4a8d188b1393f4543279306ce792219d938df6ebe870c14c4e1cee576` |

O `Mi9-Cepheus-RC1-Developer.zip` correspondente inclui as instruções completas para compilar o kernel e os drivers e o arquivo `cepheus-miui-droidspaces-src-rc1.tar.gz`. As ferramentas e os metadados do sistema de arquivos podem afetar uma recompilação completa. O instalador usa exclusivamente o kernel pré-compilado verificado. Outros kernels ficam fora do escopo desta versão.

## Auditoria offline

O `boot.c` processa imagens Android v1 na memória. O executável de auditoria para Linux usa os cabeçalhos de desenvolvimento do OpenSSL e a `libcrypto`, lê dois arquivos locais comuns e exclui o código de entrada e saída do dispositivo. Forneça primeiro a imagem completa de 128 MiB do seu telefone antes da instalação, seguida de `dist/Image-dtb` do Prebuilt. Trabalhe em uma pasta local privada. Compare o SHA-256 previsto de toda a partição de saída com a segunda linha de `ready.sha256` no telefone. A auditoria não cria uma imagem pessoal.

```bash
cc -DHOST_AUDIT -O2 -Wall -Wextra -Wno-deprecated-declarations boot.c audit.c -lcrypto -o ../mi9-audit
../mi9-audit /private/boot-before.img /private/dist/Image-dtb
```

## Como funciona o instalador

- `module/customize.sh` inspeciona o ambiente e chama `runner prepare` sem abrir partições para escrita. `guard.sh` restringe o destino e verifica o hash do programa. Somente a ação explícita do usuário chama `module/action.sh`. Não há script de inicialização.
- `boot.c` confere o kernel original, os parâmetros da MIUI, o init do Magisk 31.1 e o formato CPIO. Preserva o ramdisk. Aceita apenas os metadados internos sem assinatura especificados e atualiza o cabeçalho Android v1, o kernel, os comprimentos e os hashes. Não cria assinatura Xiaomi e mantém o vbmeta externo intacto.
- `device.c` fixa a identidade, o tamanho e o caminho da partição. Cria o backup uma única vez. Cada operação confere novamente os hashes da partição atual, do backup privado e do destino. Duas confirmações explícitas na mesma sessão de inicialização registram o início da transação. Os blocos alterados são gravados primeiro e a página de cabeçalho por último. O instalador sincroniza e relê a partição inteira. Em caso de erro, tenta restaurá-la. Se isso falhar, preserva o estado e para. A falta de energia pode interromper a gravação.
- O utilitário opcional `BackupOnly.ps1` para Windows usa o cliente ADB por USB confiável indicado para ler o backup existente e o registro de verificação. É distribuído separadamente do ZIP Magisk. Mantenha as exportações e os logs em sigilo.
- `deps` contém as dependências de compilação Debian ARM64 `libmd-dev 1.1.0-2+b1` e `musl-dev 1.2.5-3.1~deb13u1`. Os hashes estão fixados em `compile.sh`. Consulte `licenses` para os termos de terceiros e do kernel e o [escopo atual das licenças](LICENSE.md) para as contribuições originais indicadas como pendentes nas cópias antigas.
- Consulte [compatibilidade, instalação e recuperação](MAGISK.md), o [guia de módulos do Magisk para desenvolvedores](https://topjohnwu.github.io/Magisk/guides.html) e o [script de instalação da v31.1](https://github.com/topjohnwu/Magisk/blob/v31.1/scripts/util_functions.sh).

---

[Início em português](../README.pt-BR.md) · [Índice da documentação](INDEX.md)
