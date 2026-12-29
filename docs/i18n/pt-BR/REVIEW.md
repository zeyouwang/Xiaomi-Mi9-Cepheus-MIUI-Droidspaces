# Revisão antes de tornar o RC1 público

[Início em português](../README.pt-BR.md) · [Índice da documentação](INDEX.md)

[Início em português](../README.pt-BR.md) · [Recompilação e simulação](STATUS.md) · [Reconstrução a partir das origens](RECONSTRUCT.md) · [Escopo das licenças](LICENSE.md)

**29 de dezembro de 2026 — Mantenha o repositório completo e os anexos pré-compilados privados até revisar a redistribuição.** Considere distribuir apenas patches e ferramentas, sem as árvores completas de origem nem o kernel compilado. Tome decisões separadas sobre a abertura do código e a classificação do instalador como estável. Preparar ou traduzir a documentação dispensa qualquer gravação nas partições.

## Resultados e próximos passos

| Área | O que foi conferido | Antes de publicar |
| --- | --- | --- |
| Ferramentas e documentação originais | Ferramentas independentes originais usam MIT. Documentação original e traduções usam CC BY 4.0. Kernel, patches e código de terceiros mantêm os termos próprios. | Inclua o [escopo das licenças](LICENSE.md), textos completos aplicáveis, avisos de terceiros e créditos no próximo pacote. Cópias antigas ainda indicam uma decisão pendente. |
| Arquivos e histórico | A busca por padrões em 70.458 blobs Git distintos nos 3 commits anteriores a esta revisão não encontrou os caminhos pessoais, identificadores de aparelho, chaves privadas ou padrões comuns de tokens pesquisados. O endereço de privacidade do GitHub do colaborador foi conferido. | Revise os commits finais, ramos, tags, anexos e registros de colaboração. A busca só cobre os padrões selecionados. |
| Procedência | Quatro arquivos originais passaram nos testes. Seis grupos de patches em 147 caminhos reproduziram 70.841 entradas do kernel e 2.815 da WLAN iguais às da revisão fixada. | Confira origem, termos, aviso de modificação e data de cada arquivo. Preserve a [tabela de fontes](SOURCES.md) e o código correspondente. |
| Anexos enviados | Os seis tamanhos e hashes SHA-256 coincidiram com os do GitHub. Os quatro inventários ZIP passaram. O kit Developer extraído correspondeu ao Git. | Mantenha a tag, a [lista de hashes](../../../releases/v1.0.0-rc1/SHA256SUMS) e os anexos originais em sincronia. Preserve os arquivos dos links de download existentes. |
| Instalador | A recompilação offline com Installer-Source e o ZIP Prebuilt fixado produziu um ZIP Magisk idêntico. | A descrição curta do módulo e a saída da verificação inicial divergem sobre quando exportar o backup. Siga o [guia](MAGISK.md) e confira uma cópia externa antes do primeiro reinício. Ajuste a descrição curta e teste de novo no próximo pacote. |
| Hardware | O mantenedor confirmou a inicialização da MIUI e o uso diário com o kernel RC1 no Mi 9. A gravação e a reversão pelo instalador da revisão 2 foram testadas apenas em simulação. | Mantenha o rótulo experimental. Com a [lista de verificação](CHECKLIST.md), registre instalação, inicialização a frio, recuperação e regressões de hardware da versão exata. |

## Compilação a partir do kit de patches separado

Começamos com um pacote candidato de patches independente em um sistema de arquivos na RAM, sem checkout prévio do kernel ou da WLAN. Conferimos os dois arquivos do GitHub pelo hash integral. Usamos novas cópias do AOSP. Executamos em ordem a [ferramenta de reconstrução](../../../tools/reconstruct.py), `bash build.sh check` e uma compilação completa, sem conectar telefone.

- Foram restaurados 73.648 arquivos comuns, 45 links simbólicos e 404 permissões de execução. Nove classes de entradas inválidas foram recusadas como esperado, cobrindo diretórios existentes, locais incorretos, mudanças de conteúdo, mudanças de permissões, caminhos repetidos, links, caminhos fora dos limites, arquivos compactados alterados e patches alterados.
- No Ubuntu 22.04, com Clang / LLD 14 e `JOBS=9`, a compilação completa levou 555 segundos. Os hashes de 34 módulos e 4 índices corresponderam aos do Prebuilt. Foram conferidas 3.243 importações, 12.744 exportações, 4 DTBs e a preparação de uma imagem boot sintética.
- O log continha 847 ocorrências de `warning:`, incluindo repetições, sem remoção de duplicatas nem classificação por gravidade. Os hashes do volume de drivers e de `Image-dtb` diferiram dos do Prebuilt. Esses dados não comprovam reprodução byte a byte nem inicialização no aparelho. Mantenha o conteúdo de hash fixado intacto. Veja os [resultados da compilação](STATUS.md).

| Comparação | SHA-256 |
| --- | --- |
| ZIP candidato de patches local, nunca anexado ao RC1 | `7ccf88bbe7610da19c7eb288ca7a484c3cf5392a3cdb2bdac453307d04bf6a4f` |
| `Image-dtb` recompilado a partir desse kit | `96637b1edb36a38a454e0b8d6c8917f41895510c55b0e1f80c2f4f152718500f` |
| `Image-dtb` pré-compilado do RC1 | `ce451a70034a4717581569419c9430b31f25157143658293a4f456e616906bf8` |

## Revisar o inventário de patches

A [comparação dos 147 caminhos](../../../docs/PATCHES.tsv) lista adições e alterações em relação à revisão fixada do kernel, os hashes de base e finais e os arquivos idênticos encontrados em outros projetos com revisão fixada. `kernel` representa a base SM8150. `dtc` e `libufdt` indicam as subárvores AOSP. As outras fontes são MiCode Android R, MiCode audio-kernel e linux-exfat-oot da [tabela de revisões](SOURCES.md).

| Grupo de patches | Adicionados | Modificados | Idênticos byte a byte a outra referência |
| --- | ---: | ---: | ---: |
| 01 · Compilação | 0 | 7 | 0 |
| 02 · Contêineres e sistemas de arquivos | 16 | 7 | 16 |
| 03 · Áudio | 32 | 17 | 33 |
| 04 · Tela | 1 | 4 | 0 |
| 05 · Volume de drivers | 7 | 2 | 0 |
| 06 · Plataforma | 37 | 17 | 42 |
| Total | 93 | 54 | 91 |

- As comparações usam os arquivos finais completos. Há Makefiles idênticos em várias pastas, por isso a tabela mostra caminhos alternativos. A ausência de correspondência não prova autoria. A coluna SPDX só registra a presença de um identificador.
- Quatro adições têm arquivos de mesmo nome ou correspondentes com conteúdo diferente. Revise mudanças e avisos em Kconfig do exFAT, Kbuild do tas256x, fila de mensagens de áudio e sensor de proximidade. Por exemplo, o [xlogchar.c da MiCode](https://github.com/MiCode/Xiaomi_Kernel_OpenSource/blob/0c9888aa2373958ae38787ed84b803701f73f0a1/drivers/char/xlogchar.c) dá crédito ao autor. A [implementação local](../../../source/kernel/drivers/char/xlogchar.c) difere e está marcada GPL-2.0-only. Confira no histórico da adaptação se é preciso acrescentar atribuições.
- As oito adições restantes se concentram no volume de drivers, carregamento antecipado e exibição para o leitor de digitais. Revise-as com as alterações do kernel. Não as classifique como ferramentas MIT independentes.
- 2026-12-29 é a data da revisão e montagem do conjunto. Cada modificação precisa da sua data real registrada separadamente.

## Arquivos que afetam a distribuição

Estas são dúvidas sobre as condições de distribuição, sem conclusão de infração. A origem é [kmou424 SM8150 `073dc077f092`](https://github.com/kmou424/android_kernel_xiaomi_sm8150/tree/073dc077f092daafa947b85fd87b0a5516339098). Os arquivos abaixo são idênticos aos do arquivo original e não foram alterados pelos seis grupos de patches.

1. O [cabeçalho QCA6390](../../../source/kernel/drivers/staging/fw-api/hw/qca6390/v1/tlv_tag_def.h) começa com uma autorização de cópia e distribuição e também uma restrição de divulgação. A [cópia do projeto de origem](https://github.com/kmou424/android_kernel_xiaomi_sm8150/blob/073dc077f092daafa947b85fd87b0a5516339098/drivers/staging/fw-api/hw/qca6390/v1/tlv_tag_def.h) contém os dois avisos. Consulte o projeto de origem para determinar os termos aplicáveis ou escolha uma distribuição que exclua o arquivo e seu histórico. Apagar os avisos não resolve a dúvida.
2. O [diretório de firmware da tela sensível ao toque](../../../source/kernel/firmware/) contém `st_fts_f1.ftb.ihex`, `goodix_gt9886_cfg_f11.bin.ihex` e `goodix_gt9886_fw_f11.bin.ihex`. As [regras de compilação](../../../source/kernel/firmware/Makefile) e a [configuração](../../../source/configs/cepheus.config) habilitam ST FTS e deixam Goodix GTX8 desativado. Ao reconstruir o Intel HEX por endereço, encontramos os 109.012 bytes completos dos dados ST no `Image-dtb` compartilhado pelos pacotes Magisk e Prebuilt. O SHA-256 é `d36f5b2eee2b2a5faa2720f41ba187cc42933ed88f86392f135891089dc77dc6`. Nenhuma das duas sequências Goodix completas foi encontrada de forma contígua. O diretório original não indicava termos de distribuição separados para esses três arquivos.
3. Outros dados incorporados incluem a [matriz de firmware FTS](../../../source/kernel/drivers/input/touchscreen/fts_521/fts_fw.h), os [dados de teste de toque](../../../source/kernel/drivers/input/touchscreen/fts_521/fts_limits.h) e os [dados do controlador de carga sem fio](../../../source/kernel/drivers/power/supply/rx1618.h). Revise-os também. Mesmo um pacote sem ROM MIUI nem imagem boot pessoal pode conter firmware de hardware.

Consulte as [regras de licenciamento do kernel](https://docs.kernel.org/process/license-rules.html) e as seções 2 e 3 da [GPL versão 2](https://spdx.org/licenses/GPL-2.0-only.html) ao verificar avisos e datas de alteração, fontes correspondentes e materiais de compilação. A licença MIT das ferramentas independentes não se estende a esses arquivos de origem. Consulte os termos efetivos e os titulares dos direitos sobre questões de escopo pendentes.

## Opções de distribuição

**Comece com patches e ferramentas revisados.** Monte o pacote em uma pasta vazia a partir de uma lista de arquivos. Exclua o histórico Git existente, as tags RC1, as árvores completas do kernel e da WLAN, os binários e dados locais. Inclua configurações, patches, ferramentas de reconstrução, licenças, origens e manifestos. Os destinatários obtêm separadamente as entradas originais de revisão fixa e seguem o [guia de reconstrução](RECONSTRUCT.md). Confira o código referenciado, os termos e os registros de alteração. Inspecione o arquivo final de forma independente antes de publicá-lo.

**Para um repositório completo**, confirme a permissão de distribuir os arquivos acima ou prepare uma edição nova sem eles e sem seu histórico. Repita as verificações de código e binários. Apagar um arquivo no último commit deixa as versões no histórico anterior e nos anexos existentes. Leia as [orientações de visibilidade do GitHub](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/managing-repository-settings/setting-repository-visibility) antes de alterar o acesso.

**Para um instalador estável**, use exatamente o kernel e o instalador pretendidos para documentar no aparelho a verificação inicial, o backup externo, a gravação e a releitura conferidas, a inicialização a frio, os drivers da MIUI, os contêineres e a recuperação externa. Mantenha o alerta experimental até concluir esses testes. Evite gravar em um telefone de uso diário só para preencher a documentação.

---

Próximo · [Escopo das licenças](LICENSE.md)

[Início em português](../README.pt-BR.md) · [Índice da documentação](INDEX.md)
