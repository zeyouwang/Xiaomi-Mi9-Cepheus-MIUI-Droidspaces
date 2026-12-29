# Como contribuir com o projeto

[Início em português](../README.pt-BR.md) · [Índice da documentação](INDEX.md)

[Início em português](../README.pt-BR.md) · [Documentação](INDEX.md) · [Escopo das licenças](LICENSE.md) · [Revisão da versão](REVIEW.md)

## Relatar um problema

Comece pelo [registro de testes](STATUS.md) e pela [lista de verificação](CHECKLIST.md). O mesmo sintoma pode aparecer em etapas distintas. Identifique o último passo que funcionou com certeza. Nunca repita um flash nem reproduza uma falha de gravação só para fazer um relato.

| Informação | O que incluir |
| --- | --- |
| Versões | Codinome do aparelho, região e versão completa da MIUI, versão do Android e kernel ativo |
| Origem | Commit ou nome do pacote, tag da versão, revisão do instalador e versões das ferramentas relacionadas |
| Etapa | Verificação, compilação, backup, primeira confirmação, releitura da gravação, inicialização a frio, contêiner ou desktop |
| Comportamento | Passos mínimos, resultados esperado e real, algumas linhas de erro sem dados pessoais e último estado funcional |
| Evidências | Computador, simulação, telefone de desenvolvimento ou teste físico desta versão exata. Indique os pontos sem teste. |

**Mantenha em sigilo** as imagens boot, ramdisks, cópias de partição, logs brutos, números de série, IMEI, MAC e endereços de rede, códigos QR, senhas, chaves e capturas com caminhos pessoais. Se houver dúvida sobre a sensibilidade de um arquivo, resuma o conteúdo. Evite publicar detalhes de segurança exploráveis ou dados privados reais em relatos públicos.

## Código e documentação

1. Explique o motivo da alteração e como a testou. Cite o projeto de origem, o commit exato, o escopo e os avisos aplicáveis. Preserve as atribuições e as licenças. Identifique mudanças no kernel e suas datas. Envie apenas o que tem direito de contribuir.
2. Revise os arquivos não rastreados e as mudanças preparadas para o commit. Deixe os resultados da compilação, os arquivos originais e os dados do aparelho fora do repositório. Para mudanças que gravem no telefone, documente as falhas e verificações de recuperação. Separe simulações de resultados físicos.
3. Mantenha em sincronia as páginas de apresentação e guias em chinês simplificado, inglês, turco, japonês, indonésio, português e francês. Preserve comandos, modelos, hashes, alertas e escopo. Confira se links como [instalação e recuperação](MAGISK.md) mantêm o idioma escolhido pelo leitor.
4. Em um checkout completo, execute a verificação offline abaixo. Ela confere links do projeto e valores importantes entre os idiomas. Verifique a disponibilidade de destinos externos à parte.

```bash
python3 -I -B tools/check-docs.py
git diff --check
```

Para os fontes RC1 intactos, execute `bash build.sh check` no Linux. Para edições, use uma pasta nova e `bash build.sh edited`, depois examine as alterações separadamente. Preserve os manifestos e tags originais do RC1. Em uma nova versão, atualize em conjunto os fontes, os patches, os hashes e o escopo dos testes.

---

[Início em português](../README.pt-BR.md) · [Índice da documentação](INDEX.md)
