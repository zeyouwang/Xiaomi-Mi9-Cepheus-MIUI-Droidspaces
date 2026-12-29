# Usar Droidspaces e Debian no Mi 9 mantendo a MIUI

[Início em português](../README.pt-BR.md) · [Índice da documentação](INDEX.md)

O kit traz o kernel completo do `cepheus`, os fontes de WLAN em separado, os patches de adaptação, as ferramentas de compilação offline e exemplos de implantação. Destina-se à MIUI da China continental `V12.5.6.0.RFACNXM`, Android 11, Magisk 31.1 e Droidspaces 7.6.0. O kit não contém uma imagem pronta para gravação.

**Situação dos testes** — O kernel `4.14.190-perf-mi9ds` passou pela compilação no computador, pela conferência de módulos e árvores de dispositivos e pela geração de uma imagem boot sintética. Um telefone de desenvolvimento executou MIUI, Debian e desktop com uma compilação anterior. A inicialização desta versão exata em hardware ainda não foi testada. A compatibilidade com outros aparelhos, inclusive os que usam o mesmo SoC, e com outros firmwares é desconhecida.

## Primeiros passos

Extraia em um sistema de arquivos Linux, no Linux ou no WSL 2. Uma pasta `kit` isolada no Windows serve para leitura. O arquivo `.tar.gz` ao lado contém os fontes completos, o inventário e as permissões. Na pasta que contém o arquivo de distribuição, execute os comandos abaixo.

```bash
sha256sum -c SHA256SUMS
tar -xzf cepheus-miui-droidspaces-src-rc1.tar.gz -C "$HOME"
cd "$HOME/cepheus-miui-droidspaces-rc1"
python3 -I scripts/verify.py
```

Prepare as dependências de acordo com o [guia de compilação](BUILD.md). Como usuário comum, escolha uma pasta de saída que ainda não exista.

```bash
export OUT="$HOME/cepheus-out"
export JOBS=6
bash scripts/build.sh all
python3 -I tests/boot.py "$OUT/dist"
```

A compilação usa os fontes do próprio kit. Os testes usam um ramdisk sintético sem conexão com o telefone. O `Image-dtb` gerado é a parte da imagem boot que contém o kernel. Nunca o grave diretamente em uma partição.

## Onde encontrar cada recurso

| Objetivo | Ponto de partida |
| --- | --- |
| Ler o código | [kernel/](../../../source/kernel/), [wlan/](../../../source/wlan/) |
| Entender a adaptação | [Origens e mudanças](SOURCES.md), [ordem dos patches](../../../source/patches/series), [configuração do kernel](../../../source/configs/cepheus.config) |
| Recompilar e reaplicar os patches | [Guia de compilação](BUILD.md), [script de compilação](../../../source/scripts/build.sh), [gerador do volume de módulos](../../../source/scripts/volume.py) |
| Preparar seu modelo, SSH, desktop em chinês e GPU | [Implantação](DEPLOY.md), [ferramenta de empacotamento local](../../../source/deploy/prepare-boot.py) |
| Conferir o alcance dos testes | [Validação do kit de código-fonte](VALIDATION.md) |

## Por que o kernel é vinculado duas vezes

A MIUI solicita drivers como o de áudio no início da inicialização do Android. Mudanças de configuração no kernel podem quebrar a compatibilidade dos módulos originais. A primeira compilação produz o kernel, os módulos e a tabela de símbolos real. O driver WLAN escolhido é compilado separadamente com essa tabela. Os scripts montam um volume somente leitura com os nomes de arquivos e dependências da MIUI, geram os dados de verificação e vinculam o kernel novamente. A árvore de dispositivos e o kernel usam o mesmo hash do volume. As verificações no computador detectam inconsistências comuns. Para observar o momento real de carregamento e o comportamento do hardware, ainda é necessário um telefone.

As licenças e os créditos de origem foram preservados. Consulte os [detalhes de origem e distribuição](SOURCES.md) e os [termos atuais das contribuições originais](LICENSE.md), definidos depois da criação do arquivo RC1.

---

Próximo · [Compilar a partir do código fornecido](BUILD.md)

[Início em português](../README.pt-BR.md) · [Índice da documentação](INDEX.md)
