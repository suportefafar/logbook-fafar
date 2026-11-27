# LogBook Fafar

Aplicação desktop em desenvolvimento para registrar o uso de equipamentos. O planejamento e o contrato proposto estão em [PLANEJAMENTO.md](PLANEJAMENTO.md), [technical-requirements.md](technical-requirements.md) e [api-contract.md](api-contract.md).

## Estado atual

Estão disponíveis formulário, histórico local, monitoramento de processo e sincronização periódica. A intranet inclui o endpoint de criação e as páginas de consulta; é necessário aplicar a migração e provisionar credenciais com o escopo `logbook_submissions:create`. A capacidade `read_logbook_submission` é criada pela migração e pode ser concedida a usuários na administração de permissões. O instalador para Windows configura a inicialização do agente no login do usuário atual.

## Executar para teste

Instale Python compatível, Tkinter e a dependência:

```bash
python -m pip install -r requirements.txt
```

No Debian/Ubuntu pode ser necessário instalar o pacote `python3-tk`. Para abrir o formulário e consultar registros locais:

```bash
python logbook.py form
python logbook.py history
```

Para monitorar um processo, execute em outro terminal, substituindo pelo nome exato do processo (por exemplo `notepad.exe` no Windows):

```bash
python logbook_agent.py --process notepad.exe
```

Quando o processo observado encerrar, a aplicação abre o formulário. Os dados ficam sob `LOCALAPPDATA`, `XDG_DATA_HOME` ou `~/.local/share/logbook-fafar/logbook.sqlite`. Para conectar à intranet, defina `LOGBOOK_API_URL` como `https://<intranet>/api/v1/logbook_submissions` e `LOGBOOK_API_TOKEN` como o token da estação com escopo `logbook_submissions:create`. O agente tenta envios pendentes a cada 30 segundos e preserva a fila se houver falha. A API exige HTTPS e a chave `Idempotency-Key` igual ao UUID da submissão.

## Gerar executáveis no Windows 7 de 64 bits

Instale o Python 3.8.10 de 64 bits com o Python Launcher e o pip. Copie a pasta do projeto para o Windows e execute `build-windows.bat`. O script precisa de acesso à internet para instalar as dependências e cria `dist\LogBook-Setup.exe`.

Execute `LogBook-Setup.exe` no usuário Windows que usará o aplicativo. Informe o nome exato do processo monitorado, a URL HTTPS da API e o token da estação. O instalador inicia o agente em segundo plano e configura sua inicialização quando esse usuário entrar no Windows. Para outras contas, execute o instalador em cada uma. O agente precisa estar ativo para detectar o encerramento do processo; ele tenta sincronizar a fila a cada 30 segundos.

Os arquivos ficam em `%LOCALAPPDATA%\logbook-fafar`; o token fica em texto simples em `config.json` nessa pasta. Para desativar a inicialização, remova o valor `LogBook Fafar` de `HKEY_CURRENT_USER\Software\Microsoft\Windows\CurrentVersion\Run` e encerre o agente no Gerenciador de Tarefas. Preserve o banco `logbook.sqlite` se precisar manter os registros locais.

O Windows 7 não é oficialmente suportado pelo PyInstaller; teste os executáveis na máquina de destino.
