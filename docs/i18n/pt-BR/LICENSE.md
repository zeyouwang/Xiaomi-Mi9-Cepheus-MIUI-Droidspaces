# Escopo das licenças

[Início em português](../README.pt-BR.md) · [Índice da documentação](INDEX.md)

O repositório reúne trabalhos de diferentes origens. Confira a procedência de cada arquivo. As permissões abaixo abrangem **apenas as contribuições originais que zeyouwang tem o direito de licenciar**. Código de origem externa, marcas, firmware, dados e outras obras de terceiros mantêm os próprios termos.

## Ferramentas e documentação originais

| Escopo | Licença |
| --- | --- |
| O `build.sh` original e independente da raiz, programas e scripts originais em `tools/` e ferramentas e exemplos originais independentes em `source/scripts/`, `source/deploy/` e `source/tests/` | [MIT](../../../LICENSES/MIT.txt) · Copyright (c) 2026 zeyouwang |
| Textos e diagramas originais nas apresentações do projeto e suas traduções, guias, notas de uso, relatórios de validação e instruções de manutenção e contribuição | [CC BY 4.0](../../../LICENSES/CC-BY-4.0.txt) · © 2026 zeyouwang |

Exemplos de código originais e independentes da documentação também usam MIT. Preserve o aviso de direitos autorais e a permissão. Ao reutilizar a documentação, dê crédito, inclua links para o original e a licença, identifique as alterações e mantenha os avisos aplicáveis. Um exemplo de atribuição é “zeyouwang, [Debian no Mi 9](../README.pt-BR.md), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), tradução de trechos selecionados”. Descreva as mudanças que realmente fez.

## Kernel e obras de terceiros

- O [kernel Linux](../../../source/kernel/COPYING) como um todo usa GPL-2.0-only. Condições e exceções de cada arquivo, drivers WLAN, adaptações e [patches](../../../source/patches/series) seguem os termos aplicáveis. Ficam fora do escopo das ferramentas MIT independentes.
- O [inventário das fontes](SOURCES.md), a [licença do AVB](../../../source/third_party/avb/LICENSE) e os [avisos das dependências do instalador](../../../tools/magisk/licenses/) preservam as informações de origem. Pacotes de terceiros, bibliotecas estáticas, código copiado ou adaptado de outros projetos, textos de licença e citações ficam fora da tabela acima.
- Consulte a [revisão da versão](REVIEW.md) para o firmware de hardware e certos cabeçalhos de drivers. A disponibilidade no projeto de origem não dá ao mantenedor o direito de mudar a licença. Os respectivos projetos fornecem os aplicativos e as imagens de sistema externos.
- Estes termos também abrangem as contribuições originais listadas acima e distribuídas em `v1.0.0-rc1`. Os arquivos compactados, manifestos e tags originais permanecem intactos para preservar a consistência dos hashes. Um aviso de licença pendente descreve a situação na época do empacotamento do RC1. Inclua as licenças e os avisos aplicáveis ao redistribuir.

---

Próximo · [Como contribuir com o projeto](CONTRIBUTING.md)

[Início em português](../README.pt-BR.md) · [Índice da documentação](INDEX.md)
