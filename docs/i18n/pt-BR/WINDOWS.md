# Criar uma imagem boot pessoal no Windows

[Início em português](../README.pt-BR.md) · [Índice da documentação](INDEX.md)

[ZIP Prebuilt](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Prebuilt.zip) · [Lista SHA-256](../../../releases/v1.0.0-rc1/SHA256SUMS) · [Instalador no aparelho](MAGISK.md)

Se você já usa o Magisk 31.1 com o kernel original, veja primeiro a opção de instalação no telefone. O aplicativo para computador trabalha com arquivos locais e permite inspecionar a imagem gerada a partir do seu próprio modelo de boot.

## Requisitos

- Xiaomi Mi 9 padrão com bootloader desbloqueado, MIUI da China continental `V12.5.6.0.RFACNXM` e Android 11.
- Sua própria imagem boot dessa versão oficial, corrigida com Magisk 31.1. Guarde em separado a imagem de fábrica intacta e um backup capaz de iniciar o telefone. Só o formato indicado é aceito. Nunca use a imagem corrigida de outra pessoa.
- Windows de 64 bits e .NET Framework 4.x. O aplicativo gráfico dispensa acesso de administrador, WSL e Python. O executável não tem assinatura. Pare se a origem for incerta ou se algum hash divergir.

## Aplicativo gráfico

1. Confira o SHA-256 do download. Extraia todo o conteúdo e mantenha `dist` e `third_party` nos locais originais.
2. Abra `Mi9Boot.exe`. Selecione a sua imagem boot com Magisk e uma pasta de saída privada fora do pacote.
3. Procure `trial.img` e `SHA256SUMS` em uma nova pasta `Mi9-Private-…`. Se a ferramenta rejeitar o modelo, confira o firmware, o kernel original e a procedência da imagem. Nunca altere os hashes esperados para forçar a aceitação.

Para conferir apenas o aplicativo e o conteúdo fornecido, execute o comando na raiz do pacote Prebuilt.

```powershell
.\Mi9Boot.exe --verify
```

## Linha de comando em Python

Use Python 3.10 ou superior na pasta do pacote já extraído por completo. Substitua os caminhos de exemplo. A pasta pai precisa existir e a subpasta de saída deve ser nova.

```bash
python3 -I make-image.py /private/own-magisk.img /private/new-result
```

No Windows, você também pode usar `py -3`. A opção `--with-footer` gera ainda `boot-unsigned.img` e verifica os metadados internos de boot com a ferramenta AOSP incluída.

| Arquivo | Finalidade |
| --- | --- |
| `dist/Image-dtb` | Kernel pré-compilado. Nunca o grave diretamente em boot. |
| `dist/build.json` | Identificador da compilação, módulos, árvores de dispositivos e hashes. |
| `trial.img` | Imagem pessoal para inicialização temporária. Não serve como backup completo da partição. |
| `boot-unsigned.img` | Imagem opcional no formato da partição de 128 MiB, sem assinatura do fabricante. |

Estes arquivos podem conter dados pessoais de boot ou depender deles. Deixe a pasta de saída, as imagens pessoais e os backups fora do Git. A verificação atesta a consistência dos arquivos. A inicialização no telefone exige um teste separado.

## Recompilar e comparar

Use o [código C#](../../../tools/windows/Mi9Boot.cs) e o [script de compilação](../../../tools/windows/build-windows.cmd) em um computador Windows com o compilador do .NET Framework. Compile `Mi9Boot.exe` em uma cópia de trabalho separada e coloque-o na raiz de uma cópia de teste do Prebuilt. O script recusa a sobrescrita de arquivos existentes.

O [script Python](../../../tools/portable/make-image.py) exige `dist/` ao seu lado e, ao incluir metadados de verificação, `third_party/avb/`. As duas ferramentas usam os hashes fixos do Prebuilt RC1. Para um kernel que você recompilou, use a [ferramenta do kit de código-fonte](../../../source/deploy/prepare-boot.py) e o [guia de implantação](DEPLOY.md).

---

Próximo · [Preparar a implantação no seu aparelho](DEPLOY.md)

[Início em português](../README.pt-BR.md) · [Índice da documentação](INDEX.md)
