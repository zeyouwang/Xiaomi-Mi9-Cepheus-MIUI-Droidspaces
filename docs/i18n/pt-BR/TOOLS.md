# Pacotes da versão e seus arquivos de origem

[Início em português](../README.pt-BR.md) · [Índice da documentação](INDEX.md)

Todos os caminhos abaixo se referem ao [RC1](RELEASE.md). O repositório Git contém os fontes já extraídos. Cada download tem a estrutura exigida por suas ferramentas. Mantenha imagens boot pessoais fora do repositório e de seu histórico.

## Conferir os downloads

Na raiz do repositório, informe um ou mais caminhos de arquivo. Preserve os nomes originais. A ferramenta, que só faz leituras, usa a biblioteca padrão do Python 3.10 ou superior para conferir primeiro os [hashes do repositório](../../../releases/v1.0.0-rc1/SHA256SUMS) e depois o manifesto interno de cada ZIP.

```bash
python3 -I tools/check-downloads.py "$HOME/Downloads/Mi9-Cepheus-RC1-Magisk.zip"
```

No Windows, execute `py -3 -I tools\check-downloads.py` seguido dos caminhos, ou compare `Get-FileHash` com a lista. Confira também a procedência dos arquivos e teste no dispositivo de destino. O hash correto por si só não comprova nenhum desses pontos.

## Comparar com os projetos de origem

Você pode compilar diretamente de um checkout completo. Para reaplicar os patches, especialmente quando o AOSP regenera um arquivo com datas diferentes, consulte a [reconstrução offline](RECONSTRUCT.md). A [ferramenta de reconstrução](../../../tools/reconstruct.py) verifica o conteúdo original, o manifesto do código e as permissões de execução. Exige um destino novo e mantém intacto o diretório `source/` do checkout.

## Escolher a ferramenta

| Objetivo | Código | Requisitos |
| --- | --- | --- |
| Compilar a partir do Git | [Script da raiz](../../../build.sh), [compilação do kernel e da WLAN](../../../source/scripts/build.sh) | Repositório completo e ambiente Linux de compilação |
| Usar o ZIP Developer offline | [Script do Developer](../../../tools/developer/build.sh) | Mantenha `cepheus-miui-droidspaces-src-rc1.tar.gz` ao lado do script incluído |
| Gerar uma imagem no Windows | [Código C#](../../../tools/windows/Mi9Boot.cs), [comando de compilação](../../../tools/windows/build-windows.cmd) | Compilador .NET Framework, `dist` do Prebuilt e seu modelo |
| Gerar uma imagem com Python | [Script Python](../../../tools/portable/make-image.py) | `dist` do Prebuilt e, opcionalmente, `third_party/avb` |
| Recriar o ZIP de instalação no telefone | [Guia do código do instalador](INSTALLER.md) | ZIP Prebuilt verificado, compilador cruzado ARM64 e bibliotecas estáticas fornecidas |
| Exportar um backup existente | [Script opcional para Windows](../../../tools/magisk/BackupOnly.ps1) | Telefone aprovado na verificação inicial, ADB por USB e pasta privada de backup |
| Implantar serviços Debian | [Scripts de implantação](../../../source/deploy/) | Debian ARM64 já rodando no Droidspaces |

### ZIP Developer e checkout do Git

No ZIP, use o `build.sh extract` incluído para conferir e extrair o arquivo de código-fonte da versão e seu manifesto. No Git, o [código](SOURCE.md) já está extraído. Pule `extract`. As duas opções usam `source/scripts/build.sh` e o mesmo [autoteste de empacotamento de boot](../../../source/tests/boot.py).

O código das ferramentas de computador está no ZIP externo Developer. O instalador Magisk tem um ZIP de código próprio. O instalador exige o hash exato do kernel pré-compilado. Os metadados do volume de módulos podem mudar a cada compilação. Use as [ferramentas de implantação](DEPLOY.md) com seu próprio kernel e mantenha intacto o kernel do ZIP de instalação.

---

[Início em português](../README.pt-BR.md) · [Índice da documentação](INDEX.md)
