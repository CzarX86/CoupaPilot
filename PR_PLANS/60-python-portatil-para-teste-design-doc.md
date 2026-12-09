# Design 60 — ZIP Python portátil para teste no Windows

**Status:** aprovado para pacote experimental conforme autorização explícita do usuário em 09/12/2026.  
**Escopo:** gerar um pacote para o usuário testar; não substitui o design v2 do EXE de lançamento.

## Construção

- Reusar `ContractDownloader/build_python_portable.py`.
- Baixar no runner Windows o CPython 3.12.10 embutível oficial e validar o SHA-256 já fixado no builder.
- Instalar as dependências declaradas no `pyproject.toml` para `runtime/Lib/site-packages`.
- Copiar a aplicação para `app/`, gerar `MANIFEST.sha256` e compactar como `ContractDownloader-windows-python-portable-test.zip`.
- Usar um job manual `python-portable-test`; não executar a suíte de testes do projeto neste pedido. O builder mantém sua checagem de importação do pacote no runtime Windows.

## Inicialização sem alteração de política

`01_Executar_ContractDownloader.cmd` define apenas `COUPA_PYTHON_PORTABLE=1`, muda o diretório de trabalho para a pasta extraída e chama o `runtime/pythonw.exe` assinado oficialmente com `app/launcher.py`. Não chama PowerShell, não altera Execution Policy, não remove `Zone.Identifier` e não desbloqueia arquivos.

`02_Diagnostico_ContractDownloader.cmd` chama `runtime/python.exe` e gera `02_Diagnostico_ContractDownloader.txt`. O relatório confere os módulos Python do pacote, os arquivos principais do app, a presença do Microsoft Edge e o cache do EdgeDriver. O diagnóstico não tenta instalar ou baixar dependências.

## Dependências e limitações

- Python e pacotes Python estão no ZIP; não precisam ser instalados no laptop.
- O runtime Python e o código do app continuam sujeitos à política de execução. Um ZIP não contorna SmartScreen, AppLocker, App Control ou ferramentas de segurança corporativas.
- Microsoft Edge e WebView2 não são copiados. A aplicação ainda depende do WebView2 disponível no Windows.
- Selenium pode baixar o EdgeDriver compatível no primeiro uso. Esse download não é contornado nem substituído neste pacote.
- Login corporativo, MFA, acesso ao Coupa e execução de um Run não foram validados; cabem ao teste do usuário no ambiente empresarial.

## Verificações de geração

- O builder termina sua checagem de importação do runtime e do aplicativo.
- O workflow confirma assinatura Authenticode válida nos `python.exe` e `pythonw.exe` oficiais.
- O workflow confirma que o launcher não contém comandos de bypass ou desbloqueio.
- O artefato é rotulado como pacote experimental, mantido por sete dias no workflow e copiado para Downloads para avaliação manual.

