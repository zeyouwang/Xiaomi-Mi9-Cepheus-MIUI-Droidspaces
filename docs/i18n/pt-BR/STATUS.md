# Resultados dos testes do RC1

[Início em português](../README.pt-BR.md) · [Índice da documentação](INDEX.md)

[Arquivos da versão](RELEASE.md) · [Hashes](../../../releases/v1.0.0-rc1/SHA256SUMS) · [Notas do telefone de desenvolvimento](FIELD.md)

**Kernel RC1 testado em um Xiaomi Mi 9.** O mantenedor usou o kernel publicado `4.14.190-perf-mi9ds` em um Mi 9 chinês (`cepheus`) com MIUI `V12.5.6.0.RFACNXM`. A MIUI iniciou normalmente. O desbloqueio por impressão digital, a recepção do sinal de celular, o Wi-Fi e as chamadas de voz funcionaram sem problemas no uso diário.

A compilação a partir de uma cópia limpa do Git foi concluída com sucesso. A imagem de inicialização foi montada e verificada no computador. O instalador do Magisk continua experimental. A gravação e a reversão foram testadas apenas em simulação. A restauração de um backup externo ainda não foi testada no aparelho.

## Resultados da recompilação

| Item | Resultado |
| --- | --- |
| Base do código | No [commit inicial do código](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/commit/63005fd8082f09fea0e7b992f17022c29094ad52), a árvore `source` tem o identificador `04c7e8939c4ad2249dda894231aad4817ce750f9`. |
| Inventário | Foram validados 73.648 arquivos comuns e 45 links simbólicos. Verificaram-se 404 arquivos executáveis. O próprio manifesto é contado em separado. |
| Ponto de entrada | Ubuntu 22.04 x86_64, WSL 2, Clang 14.0.0, LLD 14. Um usuário comum executou o `build.sh` da raiz em um checkout novo com `JOBS=9`. |
| Kernel e drivers | `4.14.190-perf-mi9ds`, 34 módulos escolhidos, 12.744 exportações e 3.243 importações com versão verificadas. |
| Comparação | Os 34 módulos recompilados e os 4 índices corresponderam aos SHA-256 de `dist/build.json` do Prebuilt. Os 4 DTBs, o volume incorporado e a configuração passaram nas verificações. |
| Imagem | A segunda vinculação e a geração de uma imagem boot sintética passaram. O hash geral de `Image-dtb` diferiu do arquivo pré-compilado. A reprodução byte a byte ainda não foi comprovada. |
| Windows | O `Mi9Boot.exe` fornecido e o recompilado a partir do C# passaram em `--verify`. O script opcional de exportação USB passou por 9 testes offline de transferência simulada. |
| Instalador | A recompilação offline com o Installer-Source e o ZIP Prebuilt indicado gerou um ZIP Magisk idêntico ao anexo, byte a byte. |

A compilação gerou avisos. UUID do ext4, datas e outros campos podem mudar o volume, a árvore de hashes e o hash final. A conferência cobriu módulos, índices, configuração e árvores de dispositivos. Nem toda diferença binária foi explicada. Não substitua o kernel do instalador que exige o hash fixo por uma compilação local. Veja a [validação do kit de código-fonte](VALIDATION.md) e o [guia de compilação](BUILD.md).

## Instalador Magisk revisão 2

A revisão 1 esperava incorretamente `4.14.190-perf` como kernel original e rejeitava a configuração de fábrica real. A revisão 2 verifica `4.14.180-perf-gb24d113` com base na imagem de fábrica, em um backup Magisk correspondente e no telefone original. A simulação usou a versão lida de forma independente de um kernel de fábrica verificado. Também cobriu uma versão incorreta e um kernel já substituído. Só é distribuído `versionCode=2`.

O QEMU ARM64 rodou sem rede nem acesso direto aos dispositivos físicos. Usou GPT virtual, propriedades Android simuladas, ramdisk sintético e disco virtual de dados separado. O teste substituiu a interface do Magisk e alguns pontos de entrada de chamadas de sistema. Nenhuma imagem boot pessoal completa serviu de disco simulado.

| Cenário | Observação |
| --- | --- |
| Operação normal | A verificação inicial salvou o backup. O primeiro toque não gravou boot. A segunda confirmação gravou a partição e conferiu a releitura de todos os 128 MiB. |
| Revisão independente | As ferramentas AOSP verificaram o descritor interno sem assinatura e o hash. Kernel e ramdisk extraídos foram inspecionados. Os dados imediatamente antes e depois da partição permaneceram intactos. |
| Entradas inválidas | Passaram os 16 testes de rejeição no fluxo normal. O auditor somente leitura recusou mais 12 entradas danificadas, incluindo cabeçalhos, hashes e conteúdo incorretos e arquivos truncados. |
| Ativação acidental | Uma marca de outra sessão de inicialização não pôde confirmar a gravação. Um toque após 90 segundos só repetiu o aviso. Um registro de confirmação adulterado foi recusado. |
| Erro único de gravação | O instalador tentou restaurar e reler. A comparação offline coincidiu com todos os 128 MiB do original e novas gravações foram bloqueadas. |
| Erros persistentes | O instalador informou que a recuperação não foi verificada, preservou o estado e recusou nova tentativa. Queda de energia, interrupção do processo ou falha de hardware ainda podem impedir a recuperação. |

O relato do teste no aparelho abrange a inicialização normal e o uso diário. A interface e as permissões do Magisk, a escrita na memória UFS, os testes de regressão de hardware e a restauração de um backup externo ainda precisam de validação específica. As medições Qualcomm RTIC correspondentes não foram geradas. A verificação interna não fornece assinatura do fabricante. Remover o módulo não desfaz a gravação. Leia o guia de [backup e recuperação](MAGISK.md).

## Telefone de desenvolvimento

Em um único Mi 9, o projeto original preservou a MIUI e executou Debian, Docker e XFCE em chinês dentro do Droidspaces. Foram verificados Wi-Fi, SSH, VNC, início automático dos serviços e leitura dos pixels da GPU. Mais tarde o proprietário informou funcionamento normal do Bluetooth, leitor de digitais, câmera, áudio, chamadas SIM, dados móveis e estabilidade no uso diário. Não houve medições comparáveis de consumo, temperatura ou estabilidade prolongada com cargas, prazos e condições padronizados.

O RC1 mudou o sufixo do kernel, o empacotamento e alguns padrões de implantação. O aparelho anterior não comprova que esta versão inicialize em outro dispositivo. Use a [lista de aceitação por etapas](CHECKLIST.md) para cada aparelho ou versão nova.

---

Próximo · [Validação do kit de código-fonte RC1](VALIDATION.md)

[Início em português](../README.pt-BR.md) · [Índice da documentação](INDEX.md)
