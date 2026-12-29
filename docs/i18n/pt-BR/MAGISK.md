# Instalador Magisk para Xiaomi Mi 9 · RC1 revisão 2

[Início em português](../README.pt-BR.md) · [Índice da documentação](INDEX.md)

[ZIP Magisk](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Magisk.zip) · [Somas de verificação](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/SHA256SUMS) · [Código do instalador](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Installer-Source.zip) · [Código do kernel](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Developer.zip) · [Resultados dos testes](STATUS.md) · [Revisão da versão](REVIEW.md)

> [!WARNING]
> **O mantenedor confirmou a inicialização da MIUI e o uso diário sem problemas com o kernel RC1 no Mi 9.** O instalador do Magisk é experimental. A gravação e a reversão foram testadas apenas em simulação. Prossiga somente se conseguir recuperar o telefone pelo Fastboot via USB. Se você só precisa do Debian e o kernel atual passa nos testes do Droidspaces, [pule a instalação do kernel](DEPLOY.md). Se já usa um kernel personalizado, pare aqui.

## Antes de escolher o ZIP

Confira todos os itens no próprio telefone. Tudo precisa corresponder. Se alguma verificação falhar, não edite propriedades ou hashes, não apague arquivos de estado e mantenha as proteções de segurança.

| Item | Requisito |
| --- | --- |
| Aparelho | Xiaomi Mi 9 padrão, codinome `cepheus`, Snapdragon 855. O 9 SE e o 9 Pro 5G ficam de fora. |
| Firmware | MIUI da China continental `V12.5.6.0.RFACNXM`, Android 11, ARM64, bootloader desbloqueado |
| Boot atual | Kernel original `4.14.180-perf-gb24d113` com o Magisk 31.1 oficial já funcionando. A instalação do APK por si só não concede acesso root. |
| Partição | Esquema sem A/B, `boot` de 128 MiB. O caminho do dispositivo e o formato da imagem precisam passar em todos os testes. |
| Recuperação | Faça backup dos dados pessoais. Confirme que o computador reconhece este telefone no modo Fastboot do bootloader por USB. Saiba restaurar o backup verificado deste aparelho. |
| Recursos | Bateria acima de 50%. Reserve no mínimo 1 GiB livre na partição de dados e 1,5 GiB no computador se for usar o exportador opcional. |

Se ainda não configurou o Magisk, leia o [guia de instalação do Magisk](https://topjohnwu.github.io/Magisk/install.html). Guarde o boot de fábrica sem alterações em separado. Nunca use a imagem corrigida de outro telefone.

Use apenas [Mi9-Cepheus-RC1-Magisk.zip](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Magisk.zip) da **revisão 2** (`versionCode=2`). A revisão 1 verificava a versão errada do kernel original. Mantenha o ZIP intacto. Confira se o SHA-256 corresponde ao valor abaixo.

```text
751cabb0969f8e219a7b84a434587acb0679d1b57f5449a1e4dc438dbd65bf99  Mi9-Cepheus-RC1-Magisk.zip
```

No Windows, execute `Get-FileHash .\Mi9-Cepheus-RC1-Magisk.zip -Algorithm SHA256` na pasta do download. Em caso de divergência, pare. Os arquivos Developer, Prebuilt e Installer-Source têm outras finalidades. Não os instale no Magisk.

## 1. Fazer a verificação inicial e exportar o backup

1. No aplicativo Magisk, abra **Módulos → Instalar a partir do armazenamento** e selecione o ZIP sem descompactá-lo. Evite o atualizador da MIUI, o modo recovery e a tela para corrigir imagens.
2. Procure `预检通过` (verificação preliminar aprovada). Nesta etapa o instalador grava os arquivos do módulo e um backup local. A partição boot permanece intacta. Se houver erro, pare.
3. **Antes da primeira reinicialização**, copie o backup para o computador e confira-o conforme as instruções abaixo. A descrição curta do módulo menciona a exportação após reiniciar. Antecipe essa etapa conforme este guia e a mensagem da verificação inicial.
4. Só depois de conferir a cópia independente, reinicie normalmente para ativar o módulo. O kernel original ainda deve estar em uso. Pare se essa inicialização apresentar algum problema.

Os arquivos ficam em `/data/adb/mi9-cepheus-rc1/`. A imagem `boot-before.img` contém a partição original deste telefone **com o Magisk já presente**. Mantenha-a em sigilo. O pacote distribuído não contém uma imagem boot pessoal.

- **Exportação manual.** Com um gerenciador de arquivos confiável que tenha acesso root, copie `boot-before.img` e `ready.sha256` para uma pasta privada do computador, sem sincronização. A imagem precisa ter **134217728 bytes**. O SHA-256 deve coincidir com a linha de `boot-before.img` em `ready.sha256`. A linha de `candidate.img` indica o hash previsto. Não há arquivo candidato a copiar.
- **Exportação opcional no Windows.** Confira o script separado [BackupOnly.ps1](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/BackupOnly.ps1) na [lista de hashes do RC1](../../../releases/v1.0.0-rc1/SHA256SUMS). Use uma instalação local confiável do [Android Platform-Tools](https://developer.android.com/tools/releases/platform-tools) e conecte apenas este telefone por USB. É preciso habilitar a depuração USB e dar acesso root ao shell confiável. Abra o PowerShell na pasta do script. Ajuste os caminhos do executável ADB existente e da pasta privada de backup fora de qualquer área sincronizada. Se a política do sistema bloquear o script sem assinatura, use a exportação manual.

```powershell
.\BackupOnly.ps1 -AdbPath 'C:\platform-tools\adb.exe' -Directory 'D:\PrivateBackups'
```

O script lê o backup do módulo e seus metadados, sem acessar diretamente o dispositivo de bloco de boot. Quando a exportação termina com sucesso, uma nova pasta `mi9-private-…` contém `boot-before.img` e um `SHA256SUMS` para essa única imagem. Um arquivo `UNVERIFIED.part` é inutilizável. Se não conseguir verificar o backup, pare. Guarde a imagem verificada e seu hash fora do telefone.

## 2. Entender o botão de ação

Leia a seção de recuperação antes de continuar. A gravação é opcional.

1. Após uma inicialização normal, encontre o módulo `小米 9 RC1 内核` (kernel Mi 9 RC1) no Magisk. O primeiro toque em `操作` (Ação) exibe um aviso e registra uma confirmação para esta sessão.
2. **Um segundo toque após 3 a 90 segundos grava a partição boot se as verificações passarem.** Só prossiga se quiser mesmo gravar, já tiver conferido o backup independente e souber restaurá-lo. Para cancelar, espere mais de 90 segundos sem tocar no botão. Evite toques seguidos. Mantenha o telefone ligado à energia e não saia do aplicativo nem reinicie durante a gravação.
3. Reinicie manualmente apenas se o módulo terminar com sucesso **e** exibir a mensagem exata de êxito abaixo. Verifique se `uname -r` retorna `4.14.190-perf-mi9ds` e teste Magisk, Wi-Fi, câmera, rede móvel e contêineres. Chegar à tela inicial por si só não confirma a instalação.

## Mensagens e recuperação

| Mensagem ou sintoma | Significado e ação |
| --- | --- |
| `尚未刷写。再次操作将直接修改 boot 分区` | Ainda não houve gravação. Pare aqui para cancelar. Se tiver certeza de que nenhuma gravação foi tentada, pode remover o módulo. Guarde o backup. |
| `boot 写入和读回一致，尚未重启。` | A leitura confere com a gravação. Verifique o status de saída do módulo antes de reiniciar manualmente. |
| `写入失败。已恢复原 boot 并读回确认。` | A gravação falhou. O instalador informa que restaurou o boot anterior e conferiu a leitura. Pare e avalie as opções de recuperação antes de fazer qualquer outra coisa. |
| `危险：恢复未验证。`, `读回一致但关闭异常。`, interrupção ou resultado incerto | **Não reinicie normalmente nem repita a operação.** Mantenha a alimentação, preserve a cópia externa e prepare a recuperação por Fastboot via USB. |
| O telefone não inicia ou você quer voltar ao kernel anterior | Entre no Fastboot do bootloader. Confirme se o produto é `cepheus`, se o backup pertence exatamente a este telefone e se o hash externo confere. Restaure somente o `boot-before.img` completo deste aparelho na partição `boot` dele. Em caso de dúvida sobre a identidade, a integridade ou o estado do aparelho, pare. |

**Remover o módulo não desfaz a gravação da partição.** Não apague registros da operação nem dados pessoais, não grave o ZIP ou `Image-dtb` como imagem de partição, não altere outras partições e não bloqueie o bootloader novamente.

## O que foi testado

O instalador usa o mesmo kernel do [pacote Prebuilt](https://github.com/zeyouwang/Xiaomi-Mi9-Cepheus-MIUI-Droidspaces/releases/download/v1.0.0-rc1/Mi9-Cepheus-RC1-Prebuilt.zip). Ele lê a partição boot atual, preserva o ramdisk com Magisk do telefone e atualiza kernel, cabeçalho e hashes. Você não precisa extrair nem enviar uma imagem pessoal. A confirmação usa a [ação de módulo do Magisk](https://topjohnwu.github.io/Magisk/guides.html). Não há reinicialização automática nem tarefa de gravação ao ligar. O instalador não implanta o Debian nem instala aplicativos Android. Os testes usaram QEMU ARM64, partições simuladas e ramdisk sintético. Uma falha isolada simulada permitiu restaurar o estado anterior. Com falhas repetidas, a restauração ficou sem confirmação. Quedas de energia, encerramento do processo e defeitos de hardware podem impedir a recuperação. O backup verificado é indispensável.

Ferramentas do AOSP conferiram o descritor interno sem assinatura, os hashes, o kernel e o ramdisk. A releitura completa confirmou que as regiões fora da partição simulada permaneceram intactas. A transferência do exportador para Windows foi simulada. Estes testes não cobrem a interface real do Magisk, as permissões do telefone, a gravação na memória UFS, uma inicialização a frio ou a restauração de um backup externo. Não há assinatura do fabricante. Consulte os [resultados completos](STATUS.md).

---

Próximo · [Criar uma imagem boot pessoal no Windows](WINDOWS.md)

[Início em português](../README.pt-BR.md) · [Índice da documentação](INDEX.md)
