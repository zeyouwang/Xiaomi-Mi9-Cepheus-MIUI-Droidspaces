# Compilar a partir do código fornecido

[Início em português](../README.pt-BR.md) · [Índice da documentação](INDEX.md)

Use um sistema de arquivos Linux nativo, de preferência Ubuntu 22.04 x86_64. No WSL 2, trabalhe no seu diretório pessoal Linux para preservar maiúsculas e minúsculas, links simbólicos e permissões. Reserve cerca de 12 GiB para a compilação e mais 2 GiB para reaplicar os patches, se quiser. Confira também o espaço livre na unidade Windows que hospeda o disco virtual.

## Ambiente

`configs/ubuntu-packages.txt` registra as principais versões do ambiente de teste. Peça ao administrador local que instale estas dependências antes de começar. A compilação em si funciona offline.

```bash
sudo apt update
sudo apt install build-essential bc bison flex libssl-dev libelf-dev libncurses-dev python3 python-is-python3 gcc-aarch64-linux-gnu gcc-arm-linux-gnueabi clang-14 lld-14 clang lld llvm make device-tree-compiler libfdt-dev lz4 file patch cpio xz-utils unzip zip zlib1g-dev kmod e2fsprogs git openssl
clang --version
ld.lld --version
```

Execute os comandos como usuário comum na raiz do kit de código-fonte. Escolha um caminho de saída privado, confiável e ainda não usado. Use apenas letras ASCII, números e `_-.` nos nomes, com barras para separar diretórios.

```bash
export OUT="$HOME/cepheus-out"
export JOBS=6
bash scripts/build.sh all
```

Para dividir o trabalho em etapas, execute `bash scripts/build.sh kernel` com um novo destino e depois `bash scripts/build.sh finish` com o mesmo `OUT`. Nunca misture intermediários de compilações diferentes.

1. Copie os fontes, gere os arquivos provisórios, execute `olddefconfig` e compare os bytes da configuração. A primeira compilação gera o kernel, DTBO, módulos e `Module.symvers`. O volume de módulos ainda não existe.
2. Compile o driver WLAN separado com a tabela de símbolos obtida. Há outra cópia na árvore do kernel, mas o volume usa a versão de `wlan/`. O arquivo gerado é `qca_cld3_wlan.ko` e o nome interno do módulo é `wlan`.
3. Seguindo `configs/modules.json`, remova as seções de depuração dos módulos e verifique os nomes internos, vermagic, dependências e CRCs dos símbolos importados. Empacote 34 drivers e 4 índices em um sistema de arquivos ext4 de 32 MiB. Releia os arquivos e os rótulos SELinux. Em seguida, gere a árvore dm-verity e os dados compactados.
4. Faça a segunda vinculação e compare os módulos incluídos com os recém-compilados. Confira a configuração, os identificadores de plataforma, os parâmetros de montagem de vendor e o novo nó nos 4 DTBs. O nó começa desativado e o driver de inicialização antecipada o processa depois das verificações. Os pontos de montagem e o esquema de mapeamento são específicos deste firmware.
5. Examine `$OUT/dist/build.json` e `$OUT/dist/Image-dtb`. O segundo é o kernel para a Xiaomi sem cabeçalho de boot Android nem ramdisk. Nunca grave no telefone intermediários de `obj/`.

O UUID e as datas do ext4 variam a cada compilação, o que muda a árvore de hashes e os bytes compactados. As verificações demonstram a consistência do código e das interfaces. Não garantem binários idênticos. Nunca reaproveite um volume compactado ou um cabeçalho gerado em outra compilação.

## Reaplicação offline opcional

A compilação normal dispensa os quatro arquivos dos projetos de origem. Para auditar os patches, obtenha os originais com nomes e SHA-256 correspondentes a `configs/upstream.sha256`. Os arquivos do kernel e da WLAN têm diretórios de nível superior. Os dois arquivos das subárvores AOSP começam na raiz de cada projeto. Um novo empacotamento pode alterar o hash. Mantenha a verificação ativa e veja [como lidar com arquivos regenerados](RECONSTRUCT.md).

```bash
bash scripts/replay.sh "$HOME/cepheus-archives" "$HOME/cepheus-replayed"
```

O script verifica as entradas, aplica `patches/series` na ordem indicada e compara caminhos, conteúdo, permissões de execução e links simbólicos. Os grupos de `01` a `06` dependem uns dos outros. Nunca os reaplique a uma árvore já integrada. Se faltarem arquivos, confira primeiro a extração no Windows, o processo de cópia e as regras de exclusão do Git.

---

Próximo · [Projetos de origem, patches e limites de distribuição](SOURCES.md)

[Início em português](../README.pt-BR.md) · [Índice da documentação](INDEX.md)
