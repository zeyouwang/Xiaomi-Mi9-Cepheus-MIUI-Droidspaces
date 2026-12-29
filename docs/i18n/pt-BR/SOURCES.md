# Projetos de origem, patches e limites de distribuição

[Início em português](../README.pt-BR.md) · [Índice da documentação](INDEX.md)

`kernel/` contém os fontes integrados da versão 4.14.190 e as duas subárvores preenchidas de ferramentas de compilação. `wlan/` fornece o driver compilado separadamente. Não aplique os patches outra vez nessa árvore. Foram preservados autores, direitos autorais, endereços de e-mail dos projetos de origem e avisos de licença.

| Componente | Revisão fixada | Uso |
| --- | --- | --- |
| [kmou424 SM8150](https://github.com/kmou424/android_kernel_xiaomi_sm8150/tree/073dc077f092daafa947b85fd87b0a5516339098) | `073dc077f092daafa947b85fd87b0a5516339098` | Base do kernel e suporte a cepheus |
| [AOSP dtc](https://android.googlesource.com/platform/external/dtc/+/b9548b70742ac3557a5dd3f71a18da5650c5dbed/) | `b9548b70742ac3557a5dd3f71a18da5650c5dbed` | `scripts/dtc-aosp/dtc` |
| [AOSP libufdt](https://android.googlesource.com/platform/system/libufdt/+/f8f692c41cf84097412c22ea4820b3a11f81facc/) | `f8f692c41cf84097412c22ea4820b3a11f81facc` | `scripts/ufdt/libufdt` |
| [MiCode WLAN](https://github.com/MiCode/vendor_qcom_opensource_wlan/tree/31ccc834535a82eaa9ef7134a8ee1d9eeafe8129) | `31ccc834535a82eaa9ef7134a8ee1d9eeafe8129` | fw-api, qca-wifi-host-cmn e qcacld-3.0. O diretório separado utils foi excluído. |
| [MiCode Android R](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/tree/0c9888aa2373958ae38787ed84b803701f73f0a1) | `0c9888aa2373958ae38787ed84b803701f73f0a1` | Alterações selecionadas em Trusty, interface da plataforma, IIO e vídeo |
| [MiCode audio-kernel](https://github.com/MiCode/vendor_qcom_opensource_audio-kernel/tree/157b7d8774cd439ec1f45d02dd9c889e3c330d40) | `157b7d8774cd439ec1f45d02dd9c889e3c330d40` | Fontes de áudio selecionados para a mesma plataforma |
| [linux-exfat-oot](https://github.com/namjaejeon/linux-exfat-oot/tree/68072a2dc3bf9d73e8bda9b82fa3f93a7e9ff0a5) | `68072a2dc3bf9d73e8bda9b82fa3f93a7e9ff0a5` | Ramo de compatibilidade exFAT |
| [AOSP AVB](https://android.googlesource.com/platform/external/avb/) | avbtool 1.2.0 · SHA-256 `1f1fddd2764eba76dc659415406062251edcf2eb6b4e83b0f01d0224cd631281` | Somente empacotamento local opcional e testes. Arquivo e licença originais preservados. |

## Ler os grupos de patches na ordem indicada

A série organiza por diretório as diferenças entre a base limpa e a árvore final. Não atribui commits históricos ou autores fictícios. Um grupo pode reunir várias mudanças e depender dos demais para compilar.

| Ordem | Entradas | Mudanças principais |
| --- | ---: | --- |
| 01 | 7 | Ferramentas de compilação, vinculação e regras de construção |
| 02 | 23 | Suporte ao prefixo cpuset, interfaces do kernel e exFAT |
| 03 | 49 | Drivers de áudio e arquivos Kbuild associados |
| 04 | 5 | Painel DSI, alto brilho para o leitor de digitais e caminho de exibição |
| 05 | 9 | Volume de drivers somente leitura, mapeamentos e observação do carregamento inicial |
| 06 | 54 | DTS da placa, Trusty, sensores, plataforma e alterações relacionadas |

A configuração fica em `configs/cepheus.config`. Um manifesto estruturado lista os nomes dos drivers, as dependências e os aliases. Os scripts geram módulos, volume compactado, cabeçalhos C e dados em assembly no diretório de compilação para a segunda etapa de vinculação.

## Conferências de licença e distribuição

Preserve o [arquivo COPYING do kernel](../../../source/kernel/COPYING), os identificadores SPDX específicos, as exceções, os créditos aos autores, os avisos de terceiros e a [licença do AVB](../../../source/third_party/avb/LICENSE). O código preexistente dos patches mantém suas condições originais. Consulte o [licenciamento atual](LICENSE.md) das ferramentas e dos textos originais, que ainda estava pendente quando o RC1 foi empacotado.

Revise as licenças, as atribuições e o que pertence a terceiros nas adaptações e adições. Para cada binário, identifique o código-fonte completo correspondente, a configuração e as ferramentas de geração. Exclua modelos pessoais, firmware privado e dados de calibração, MIUI, Magisk, imagens de rootfs, APKs, logs e credenciais. Veja a [revisão dos dados incorporados dos projetos de origem](REVIEW.md).

Os fontes originais contêm arquivos `.gitignore` e `.gitattributes` próprios. Em um sistema de arquivos Linux limpo, confira cada arquivo comum e link simbólico com o inventário. Execute `scripts/verify.py` após um novo checkout e recompile. Nunca publique diretamente a pasta de desenvolvimento.

---

Próximo · [Reconstruir o código do RC1 com os arquivos dos projetos de origem](RECONSTRUCT.md)

[Início em português](../README.pt-BR.md) · [Índice da documentação](INDEX.md)
