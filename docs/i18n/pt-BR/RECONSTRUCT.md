# Reconstruir o código do RC1 com os arquivos dos projetos de origem

[Início em português](../README.pt-BR.md) · [Índice da documentação](INDEX.md)

[Seis grupos de patches](../../../source/patches/series) · [Revisões fixadas](SOURCES.md) · [Manifesto de arquivos](../../../source/configs/upstream.sha256) · [Ferramenta de reconstrução](../../../tools/reconstruct.py) · [Dependências de compilação](BUILD.md)

**Pule esta etapa se já tiver a árvore completa do Git.** Use o procedimento para auditar a adaptação ou recuperar os fontes completos com um kit de patches. A ferramenta não baixa arquivos, instala programas nem se conecta a um telefone. Leia as licenças dos projetos de origem e obtenha primeiro os quatro arquivos no computador.

## Fontes oficiais e nomes exatos

Coloque os quatro arquivos na mesma pasta com os nomes abaixo. As cópias do GitHub mantêm os diretórios de nível superior. As do AOSP começam na raiz do projeto. Evite referências a ramos que podem mudar, arquivos substitutos renomeados ou verificações ignoradas.

| Componente | Arquivo original | Verificação |
| --- | --- | --- |
| SM8150 | [`kernel-073dc077f092daafa947b85fd87b0a5516339098.tar.gz`](https://codeload.github.com/kmou424/android_kernel_xiaomi_sm8150/tar.gz/073dc077f092daafa947b85fd87b0a5516339098) | SHA-256 original |
| AOSP dtc | [`dtc-b9548b70742ac3557a5dd3f71a18da5650c5dbed.tar.gz`](https://android.googlesource.com/platform/external/dtc/+archive/b9548b70742ac3557a5dd3f71a18da5650c5dbed.tar.gz) | 280 entradas |
| AOSP libufdt | [`libufdt-f8f692c41cf84097412c22ea4820b3a11f81facc.tar.gz`](https://android.googlesource.com/platform/system/libufdt/+archive/f8f692c41cf84097412c22ea4820b3a11f81facc.tar.gz) | 106 entradas |
| MiCode WLAN | [`wlan-31ccc834535a82eaa9ef7134a8ee1d9eeafe8129.tar.gz`](https://codeload.github.com/MiCode/vendor_qcom_opensource_wlan/tar.gz/31ccc834535a82eaa9ef7134a8ee1d9eeafe8129) | SHA-256 original |

Se preferir baixar manualmente pela linha de comando, execute este exemplo Bash no Linux ou WSL 2. Comece em uma pasta nova e pare na primeira falha de download. Outra opção é salvar cada arquivo pelo navegador com o nome indicado. Mantenha os downloads dos projetos de origem fora do repositório onde pretende fazer o commit.

```bash
(
  set -eu
  mkdir "$HOME/mi9-inputs"
  cd "$HOME/mi9-inputs"
  curl --fail --location --proto '=https' --proto-redir '=https' --output 'kernel-073dc077f092daafa947b85fd87b0a5516339098.tar.gz' 'https://codeload.github.com/kmou424/android_kernel_xiaomi_sm8150/tar.gz/073dc077f092daafa947b85fd87b0a5516339098'
  curl --fail --location --proto '=https' --proto-redir '=https' --output 'dtc-b9548b70742ac3557a5dd3f71a18da5650c5dbed.tar.gz' 'https://android.googlesource.com/platform/external/dtc/+archive/b9548b70742ac3557a5dd3f71a18da5650c5dbed.tar.gz'
  curl --fail --location --proto '=https' --proto-redir '=https' --output 'libufdt-f8f692c41cf84097412c22ea4820b3a11f81facc.tar.gz' 'https://android.googlesource.com/platform/system/libufdt/+archive/f8f692c41cf84097412c22ea4820b3a11f81facc.tar.gz'
  curl --fail --location --proto '=https' --proto-redir '=https' --output 'wlan-31ccc834535a82eaa9ef7134a8ee1d9eeafe8129.tar.gz' 'https://codeload.github.com/MiCode/vendor_qcom_opensource_wlan/tar.gz/31ccc834535a82eaa9ef7134a8ee1d9eeafe8129'
)
```

## Reconstrução offline

Use uma conta Linux comum, Python 3.10+, GNU tar e Git. Reserve pelo menos 2 GiB para reconstruir e mais 12 GiB para compilar tudo. Execute na raiz que contém `tools/reconstruct.py` e `source/`. Escolha um caminho Linux novo fora do pacote, do repositório e da pasta de entrada. No WSL 2, evite unidades Windows montadas.

```bash
python3 -I -B tools/reconstruct.py "$HOME/mi9-inputs" "$HOME/mi9-rc1-restored"
```

Aguarde `OK: 73648 files, 45 symlinks, 404 executables` antes de preparar as [dependências de compilação](BUILD.md). A verificação abaixo não compila o kernel nem se conecta ao telefone.

```bash
cd "$HOME/mi9-rc1-restored" && bash build.sh check
```

Para compilar tudo, permaneça na pasta reconstruída e escolha outro destino de saída novo. Ajuste o paralelismo à memória disponível.

```bash
JOBS=6 OUT="$HOME/mi9-rc1-out" bash build.sh
```

Se uma etapa falhar, descarte o resultado parcial, confira as entradas e tente em uma nova pasta. A reconstrução local não concede o direito de redistribuir todos os arquivos originais. Nunca grave `dist/Image-dtb` diretamente no aparelho.

## Por que os hashes dos arquivos AOSP podem variar

Em 2026-12-29, dois downloads da mesma revisão do Gitiles e o arquivo original diferiam no `mtime` das entradas tar. Nomes, tipos, permissões, tamanhos e conteúdo coincidiam. O `source/scripts/replay.sh` original do RC1 compara os hashes completos dos quatro arquivos e funciona com cópias exatas. A ferramenta separada aqui descrita mantém esse script e os manifestos intactos.

- Os arquivos do kernel e da WLAN ainda precisam coincidir byte a byte com os SHA-256 fixados.
- Nos dois arquivos pequenos do AOSP, só são aceitos os arquivos comuns e diretórios previstos. Caminhos repetidos, links e permissões inesperadas são rejeitados. O script ordena e verifica o conjunto completo de registros em memória e só depois grava as entradas verificadas. As datas ficam fora da comparação de conteúdo.
- Cada registro tem o formato `[path, kind, mode, size, sha256]`. Nos diretórios, o último campo é uma string vazia. O modo usa os 12 bits menos significativos. Os registros são ordenados pelo caminho e codificados como JSON ASCII compacto, um por linha com LF. O SHA-256 cobre a concatenação. As referências vêm dos arquivos originais fixados.
- A árvore final precisa corresponder exatamente a `MANIFEST.sha256` e `configs/tree.json` do RC1. Caminhos extras, arquivos faltantes, permissões alteradas ou destinos de links simbólicos diferentes causam falha. A reprodução binária exige um teste próprio.

| Arquivo | SHA-256 da lista de entradas |
| --- | --- |
| dtc | `0c90cff570ad99b5a282590f936dcb343142146ef667c0049a9024a4537021ac` |
| libufdt | `0c62149fec8fb0fa6588a07b3586ddaa357df0f17d31968026acf4f3951456e0` |

---

Próximo · [Recompilar o instalador Magisk do Mi 9 RC1](INSTALLER.md)

[Início em português](../README.pt-BR.md) · [Índice da documentação](INDEX.md)
