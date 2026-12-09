# Proposta 60 — ZIP Python portátil para teste no Windows

**Status:** aprovado para gerar um pacote experimental e disponibilizá-lo para teste do usuário.  
**Aprovação:** pedido explícito do usuário: "gere, vou testar" (09/12/2026).

## Problema

O Windows empresarial bloqueou o executável sem assinatura. O usuário confirmou que consegue executar scripts Python e quer experimentar uma distribuição que carregue as bibliotecas sem instalar Python ou cada dependência no laptop.

## Proposta

Gerar um ZIP experimental que inclua o runtime oficial embutível do CPython, as bibliotecas Python do projeto e o código-fonte do aplicativo. O primeiro clique abre `01_Executar_ContractDownloader.cmd`; `02_Diagnostico_ContractDownloader.cmd` verifica o conteúdo e salva um relatório local.

O launcher deve respeitar as políticas do Windows. Não pode alterar Execution Policy, remover Mark-of-the-Web nem desbloquear arquivos. O ZIP é uma alternativa para teste, não uma garantia de execução em qualquer política corporativa nem uma substituição aprovada do EXE de lançamento.

## Limites

- Não alterar login corporativo, MFA, Selenium, SSO, Settings, dados ou lógica dos downloads.
- Incluir Python e bibliotecas Python no ZIP; não instalar componentes no laptop.
- Microsoft Edge, WebView2 e EdgeDriver permanecem fora do pacote. O Selenium pode tentar obter o EdgeDriver no primeiro uso, sujeito à rede e às regras do computador.
- O artefato serve para teste pelo usuário. Não está verificado em Windows corporativo representativo e não é candidato a release.

## Aceite

- O ZIP contém runtime x64, aplicação, dependências, manifest e dois arquivos `.cmd` numerados.
- O launcher apenas chama `pythonw.exe` empacotado; nenhuma etapa tenta enfraquecer controles do Windows.
- O diagnóstico gera um relatório indicando dependências Python incluídas, presença do Edge, cache do EdgeDriver e a limitação do WebView2.
- O pacote é entregue em Downloads e o usuário testa abertura, login e um Run autorizado.

