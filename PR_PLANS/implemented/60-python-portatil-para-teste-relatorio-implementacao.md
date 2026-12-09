# Relatório 60 — ZIP Python portátil experimental

## Entrega

- O launcher Python portátil agora chama diretamente o runtime embutido. Não usa PowerShell, `ExecutionPolicy Bypass`, `Unblock-File` nem remove o Mark-of-the-Web.
- O pacote oferece `01_Executar_ContractDownloader.cmd` para iniciar e `02_Diagnostico_ContractDownloader.cmd` para gerar `02_Diagnostico_ContractDownloader.txt`.
- As bibliotecas Python declaradas no projeto são colocadas dentro de `runtime/Lib/site-packages`; o diagnóstico confirma se os módulos esperados estão presentes.
- A edição de teste tem um job manual próprio e não executa a suíte `pytest`.
- O atualizador continua reconhecendo os launchers antigos e passa a iniciar o launcher numerado em novos pacotes.

## Artefato

- Arquivo: `ContractDownloader-windows-python-portable-test.zip`
- Local: `/Users/juliocezar/Downloads/ContractDownloader-windows-python-portable-test.zip`
- Tamanho: 73.750.359 bytes
- SHA-256: `4379f9332d140c39f8d55e6c26f3bf51b01a6f69190ba3baba061d4c10fcc9fb`
- Build: [GitHub Actions 48388300055](https://github.com/CzarX86/CoupaPilot/actions/runs/48388300055)
- Commit do build: `5b46643a90d5a57426bd1f767c1545cc1cc40e95`

## Verificações feitas

- `git diff --check` e compilação sintática do script de build passaram.
- O job Windows concluiu a checagem de importação do pacote no runtime.
- As assinaturas Authenticode do `python.exe` e `pythonw.exe` oficiais foram válidas.
- O launcher passou pela verificação estática de ausência de bypass.
- O ZIP foi lido integralmente; os 6.090 hashes do `MANIFEST.sha256` conferiram, e a sintaxe do diagnóstico dentro do ZIP foi compilada.
- A suíte `pytest` não foi executada, e o app não foi aberto em Windows corporativo. Login, MFA, Run, runtime WebView2 e EdgeDriver continuam pendentes do teste do usuário.

## Como testar

1. Extraia o ZIP inteiro para uma pasta em Downloads.
2. Abra `01_Executar_ContractDownloader.cmd`.
3. Se não iniciar, abra `02_Diagnostico_ContractDownloader.cmd` e consulte o arquivo de relatório gerado.

O ZIP inclui Python e as bibliotecas do aplicativo, portanto não instale esses pacotes no laptop. Microsoft Edge e WebView2 precisam estar disponíveis; o Selenium pode tentar baixar EdgeDriver no primeiro uso. Se o Windows bloquear algum arquivo, o pacote não altera a política para forçar a execução.
