# Validação do kit de código-fonte RC1

[Início em português](../README.pt-BR.md) · [Índice da documentação](INDEX.md)

| Verificação | Resultado |
| --- | --- |
| Ubuntu 22.04.5, Clang e LLD 14 | Um usuário comum concluiu `build.sh kernel` e `build.sh finish` e gerou o kernel vinculado. |
| Configuração | O resultado de `olddefconfig`, o `.config` final e o IKCONFIG incorporado coincidiram com a configuração fornecida. |
| Reconstrução limpa | Os hashes dos quatro arquivos passaram. Seis grupos de patches cobriram 147 entradas. O kernel tinha 70.841 entradas, incluindo 45 links, e a WLAN tinha 2.815. Conteúdo, permissões de execução e destinos dos links conferiram. |
| Módulos | Foram conferidas individualmente 12.744 exportações, 34 módulos escolhidos e 3.243 importações com versão. WLAN separada na versão `5.2.022.3Y`. |
| Volume de drivers somente leitura | A verificação offline do ext4 passou. Foram relidos 38 arquivos e conferidas as permissões e os rótulos dos diretórios. A árvore de 266.240 bytes gerada de forma independente pelo avbtool do AOSP e o hash raiz coincidiram. |
| Árvores de dispositivos e kernel | Quatro DTBs, duas versões para cada plataforma 339 e 361. Os parâmetros `wait,avb` de vendor ficaram intactos. O novo nó correspondeu ao hash do volume. Os dois conjuntos de propriedades de alto brilho do leitor de digitais estavam presentes. |
| Empacotamento local | O cabeçalho v1, a renomeação, o preenchimento e a releitura foram testados com kernel recompilado, linha de comando simulada e ramdisk sintético. O rodapé AVB sem assinatura foi conferido e três classes de modelos inválidos foram rejeitadas. |
| Implantação | A sintaxe de Python e shell passou. Nenhuma instalação ou reinicialização em telefone novo. |

## Testes pendentes

- Os fontes originais e as adaptações geram avisos do compilador. As medições Qualcomm RTIC correspondentes não foram geradas. Outras cadeias de inicialização podem se comportar de forma diferente.
- Os testes no computador não confirmam a ordem de carregamento real da MIUI, repouso prolongado, amplificadores de áudio, chamadas com SIM e dados móveis, comportamento térmico, regressões no leitor de digitais ou recuperação. O empacotamento sintético não demonstra que um modelo Magisk real vai iniciar.
- A compilação de desenvolvimento difere no identificador de versão, na geração do volume e nos padrões de implantação. O VNC do modelo publicado só escuta no loopback do contêiner. O usuário administra autenticação SSH, autorizações do Droidspaces, início automático, rootfs e Mesa no aparelho.
- A recompilação independente foi bem-sucedida. O mantenedor confirmou a inicialização e o uso diário do kernel RC1 publicado em um Mi 9. A reprodução binária entre computadores diferentes e a gravação pelo instalador do Magisk no aparelho ainda não foram verificadas.

## Privacidade

A distribuição abrange código, configuração, patches, ferramentas, licenças e guias. Mantenha fora do Git as pastas de desenvolvimento, discos WSL, logs Android, números de série, endereços, credenciais, caminhos pessoais, chaves privadas, arquivos de boot reais, ramdisks e imagens geradas. Os certificados públicos de teste e créditos de terceiros nos fontes do kernel pertencem aos projetos de origem. Inspecione um checkout limpo antes de enviar alterações.

---

Próximo · [Debian e Docker ao lado da MIUI em um Xiaomi Mi 9](FIELD.md)

[Início em português](../README.pt-BR.md) · [Índice da documentação](INDEX.md)
