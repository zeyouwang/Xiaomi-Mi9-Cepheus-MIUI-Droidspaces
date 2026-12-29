# Aceitação por etapas e solução de problemas

[Início em português](../README.pt-BR.md) · [Índice da documentação](INDEX.md)

Copie as etapas necessárias para suas notas de laboratório. Registre como identificou o sucesso e quais condições continuam sem teste. Altere um grupo de variáveis por vez e preserve a última combinação funcional.

## Antes de começar

- [ ] Registre o codinome do hardware, a região, a versão completa da ROM, a versão do Android e o kernel ativo. Diferencie `cepheus` de `crux`.
- [ ] Confirme que tem permissão para trabalhar no aparelho. Faça backup dos dados importantes e guarde seus próprios recursos de recuperação. Identifique por finalidade o boot de fábrica da mesma versão e a cópia que funciona atualmente.
- [ ] Confira a organização das partições, o cabeçalho de boot e o meio de recuperação. O ADB sem fio pode desaparecer se o Android não conseguir iniciar. Se não tiver um meio de recuperação funcional para este telefone, pare nos experimentos no computador.
- [ ] Registre o comportamento original do Wi-Fi, áudio, tela, leitor de digitais, armazenamento, SIM e repouso. Não classifique como regressões posteriores funções que ficaram sem teste.
- [ ] Registre diferenças de assinatura, cadeia de verificação e proteção em execução. Leia o [fluxo de inicialização verificada do AOSP](https://source.android.com/docs/security/features/verifiedboot/boot-flow). Não presuma que uma imagem personalizada iniciará com bootloader bloqueado.

## Comece pela etapa com falha

| Etapa | Resultado esperado | O que conferir primeiro em caso de falha |
| --- | --- | --- |
| A Kernel | Configuração ativa corresponde aos namespaces, cgroups e sistemas de arquivos reais | Permissões de leitura, origem da configuração incorporada, arquitetura, dependências do Kconfig e se o original já basta |
| B Placa | Sobreposição correta e reservas, armazenamento e nós críticos preservados após a mesclagem | Identificadores da placa, estrutura original e código de saída da mesclagem |
| C Módulos | Versões de importação recompiladas, índices, permissões e momento de carregamento correspondem | Verifique separadamente versões de interfaces, rótulos dos arquivos e momento da primeira solicitação |
| D Inicialização temporária | Várias provas de identidade coincidem, o Android exibe a tela inicial e os dados do usuário são desbloqueados | Nome do kernel, configuração extraída e identificador da compilação para detectar um kernel antigo |
| E MIUI | Comparação com logs originais e confirmação dos serviços essenciais de hardware | Manifesto do aparelho e FCM. Separe erros de carregamento, sondagens condicionais e alertas genéricos. |
| F Contêiner | Debian inicia e para, systemd é PID 1, endereço e DNS funcionam | Versão do cgroup, quando o ambiente entra em vigor, capacidade da imagem e endereço atribuído |
| G Carga de trabalho | SSH, Java, leitura e escrita no volume e requisições pela ponte funcionam | Identidade da conta, downloads, daemon e rede interna em separado |
| H Desktop | Telefone e computador acessam a sessão esperada com títulos chineses legíveis e entrada funcional | Endereço de escuta VNC, depois túnel, processos do desktop e fontes |
| I GPU | Renderizador, acesso à GPU e mudanças de pixels da janela conferem | Ambiente herdado e teste de controle com renderização por software |
| J Reinicialização | Pare o contêiner e reinicie normalmente. Os serviços voltam sem abertura manual. | Identificadores de boot, primeiro desbloqueio, reconexão Wi-Fi e limites do aplicativo em segundo plano |

## Sintomas

### Android e drivers

| Sintoma | Próxima verificação |
| --- | --- |
| Magisk tem permissão mas faltam funções ao contêiner | Examine `/proc/1/ns` e a configuração ativa. Diferencie opções de compilação ausentes de erros de acesso. |
| `disagrees about version of symbol module_layout` | Compare `Module.symvers` com as versões dos módulos antigos e procure por mistura de compilações. |
| Módulo existe mas falta ao iniciar | Confira a visão real das montagens, dependências, nomes internos e logs SELinux antes da primeira solicitação. |
| Android inicia mas informa um problema interno | Procure `Vendor interface is incompatible`. Compare os manifestos de framework e vendor/ODM do mesmo firmware antes de atribuir a causa. |
| Uma busca de RMNET falha e outra funciona | Confira versão ativa, caminho real e módulos que ficaram ativos. Nossa busca extra em `5.4-gki` falhou e o caminho habitual funcionou. Verifique a rede móvel com um SIM. |
| Emulador para no Keymaster | Compare com o firmware correspondente intacto. Se ambos pararem ali, registre o limite da simulação e reserve as questões de hardware de segurança para o telefone. |

### Debian e desktop

| Sintoma | Próxima verificação |
| --- | --- |
| `systemd` não estabiliza | Compare `systemd --version`, `findmnt -t cgroup,cgroup2` e `/proc/1/cgroup`. Esta configuração antiga não pode ser transferida diretamente para o systemd 258. |
| `docker info` funciona mas tarefas falham | Comece com uma imagem ARM64 local para separar downloads de execução. Depois teste tarefas, volumes, pontes e portas. |
| A primeira conexão SSH expira após ligar | Aguarde o Wi-Fi e um endereço do contêiner. Confira o endereço local do telefone, as origens permitidas e o encaminhamento antes de tentar novamente. |
| AVNC funciona mas VNC no computador falha | Teste o SSH do computador, depois a porta local, o destino do túnel permitido pelo servidor e o endereço real de escuta do VNC. |
| Texto da janela normal mas título com quadrados | Confira a fonte dos títulos e quando `xfwm4` iniciou. Salve o trabalho e reabra a sessão gráfica completa. |
| Desktop desaparece ao liberar a GPU | Restabeleça a escuta do Xvnc. Depois passe as opções da GPU só aos aplicativos. Confira autorização X, grupos, arquivos ICD e renderizador. |
| `hardinfo` instalado mas comando ausente | No Debian 13, [hardinfo](https://packages.debian.org/trixie/hardinfo) é um pacote de transição. Tente `hardinfo2` ou `硬件信息` (“Informações de hardware”). Um relatório sem testes de desempenho levou cerca de 40 segundos. |

## Modelo de relato

Envie dados suficientes para identificar o problema e só as linhas de log relevantes. Remova nomes de usuários, endereços locais, números de série, MAC, IMEI, nomes de rede, chaves e tokens. Inclua somente as alterações de configuração pertinentes e evite enviar pacotes completos de diagnóstico.

```md
### Ambiente
- Codinome do aparelho / SoC / RAM
- Região e versão da ROM / versão do Android / FCM de destino
- Versão do kernel, commit de origem e resumo das alterações
- Método de root / estado do SELinux
- Versão do Droidspaces / arquitetura e versão do rootfs / versão do systemd
- Versões do driver gráfico e do VNC / modo de rede

### Reprodução mínima
1. Última verificação bem-sucedida
2. Única mudança feita nesta rodada
3. Primeira etapa com falha e número de reproduções

### Evidências
- Comportamento esperado e observado
- Configuração relevante e trecho de log sem dados pessoais
- Aparelho físico, emulador ou verificação estática no computador
- Novo teste com a configuração original
- O que falta testar
```

## Experimentos adicionais úteis

Registre modelo, versões de software, condições, repetições e medições. Ainda há pouca evidência para estes pontos.

- Teste a disponibilidade dos serviços antes e depois do primeiro desbloqueio. Meça o tempo entre reiniciar e conseguir entrar usando a mesma rede.
- Compare consumo e temperatura com o contêiner parado, só os serviços e o desktop ocioso. Mantenha iguais as condições de tela, rede e carga e registre a duração.
- Desconecte e reconecte o Wi-Fi. Diferencie mudança de endereço, encerramento do serviço, restrições do Android em segundo plano e expiração do túnel.
- Teste separadamente chamadas com SIM, SMS, dados móveis, auricular, alto-falante, microfone e áudio Bluetooth.
- Procure dependências de System V IPC nos aplicativos desejados, principalmente memória compartilhada e semáforos entre processos.
- Teste a recuperação em um telefone dedicado com um meio de recuperação independente. Repita em separado para diferentes ROMs, atualizações do kernel e atualizações OTA.

---

[Início em português](../README.pt-BR.md) · [Índice da documentação](INDEX.md)
