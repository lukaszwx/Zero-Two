# Zero Two — 1.0.0

Assistente pessoal local e modular em Python. Evolução do bot original com ideias da Akame. O núcleo funciona sem internet, GPU, API paga ou modelo de IA. Pesquisa e sites usam o navegador.

## Executar (Python 3.10+)

```sh
python -m zero_two
python -m zero_two --desktop
python -m unittest discover -s tests -v
```

A interface desktop usa Tkinter, que pode precisar de instalação separada em algumas distribuições Linux.

## Identity: interface desktop

Central de comando com identidade rosa e grafite, indicador de atividade animado, atalhos de habilidades, painel de privacidade, menu recolhível e limpeza apenas visual da conversa. Atalhos preenchem o campo de comando sem executar automaticamente. Durante processamento, os controles de envio ficam bloqueados; voz e IA continuam opcionais. Ctrl+L limpa a tela e cancela confirmações pendentes sem apagar dados salvos.

## Cognition: reconhecimento local de linguagem

Exemplos: "Zero Two, quanto é 2+2?", "Você pode abrir o GitHub?", "procure sobre Ciência de Dados", "anote que projeto é Caju", "o que você lembra sobre projeto?". O mecanismo usa padrões e normalização, não um LLM. Argumentos de pesquisa e valores de notas mantêm acentos e caixa.

Se um nome de atalho permitido estiver escrito incorretamente, o sistema pode sugerir uma única correspondência. Só executa depois de receber "confirmar atalho" em até 30 segundos. "cancelar" ou outro comando invalida a sugestão. Não interpreta frases vagas como comandos nem abre URLs arbitrárias.

## Utility: produtividade offline

- Tarefas: adicionar tarefa Estudar Java; tarefas; concluir tarefa 1; tarefas concluídas; reabrir tarefa 1. Persistem no mesmo banco SQLite, em tabela separada das notas. Limpar memória remove somente notas.
- Cronômetro: iniciar cronômetro; cronômetro; pausar cronômetro; retomar cronômetro; zerar cronômetro.
- Temporizador: temporizador 5 minutos (1 segundo a 24 horas); temporizador; cancelar temporizador. Um por vez, aviso na janela ou terminal quando expira. Ambos os relógios são exclusivos da sessão e não funcionam após fechar o aplicativo.
- Sistema: informações locais do SO, arquitetura, processadores lógicos e espaço em disco da pasta pessoal. Não envia dados a serviços externos.

A central desktop apresenta atalhos e estado dos relógios. Não há lembretes em segundo plano após encerrar o programa.

## Workspace: projetos locais

Comandos (informe um caminho absoluto da sua máquina):
- cadastrar projeto Caju=C:\Projetos\Caju
- projetos
- analisar projeto Caju
- abrir projeto Caju
- editar projeto Caju (VS Code, se instalado)
- remover projeto Caju (remove somente o cadastro)

No desktop, Cadastrar projeto abre um seletor de pasta e prepara o comando para revisão. Os nomes são comparados sem acentos e sem distinção de caixa. O caminho original é preservado e o cadastro fica no SQLite. Não há descoberta automática de projetos.

A análise utiliza somente nomes/extensões de arquivos e marcadores de tecnologia, sem ler conteúdo. Ignora diretórios ocultos, dependências, builds e links simbólicos; limita a inspeção a 5000 entradas e seis níveis de subpastas. Relata quando a amostragem é parcial. Não executa scripts, compilações ou comandos do projeto. Abrir no VS Code usa as proteções normais do editor. Nenhuma informação é enviada pela função de análise. Os resultados indicam tecnologias prováveis, não uma auditoria de código.

## Automation: rotinas e sessões

Rotinas são sequências declarativas de até seis ações, salvas localmente no SQLite. Exemplo:

```text
criar rotina estudo=tarefas | abrir calculadora | temporizador 25 minutos
criar rotina desenvolvimento=editar projeto Caju | tarefas | temporizador 50 minutos
rotinas
ver rotina estudo
executar rotina estudo
confirmar rotina
remover rotina estudo
foco 25 minutos
sessão de desenvolvimento 50 minutos
```

Caju precisa estar previamente cadastrado. A rotina só aceita habilidades expressamente autorizadas: atalhos conhecidos, consulta/abertura de projetos cadastrados, lista de tarefas, informações do sistema e início dos relógios. Não aceita shell, comandos de IA, alteração de notas, exclusão de arquivos, rotinas aninhadas nem acesso arbitrário a URLs. A prévia exige confirmação específica em até 30 segundos; cancelar ou outro comando invalida a pendência. Os pré-requisitos de projetos e relógios são verificados antes de abrir aplicativos. A sequência para em falhas de abertura e apresenta relatório; efeitos já realizados não são revertidos.

Sessões de estudo/desenvolvimento são atalhos para lista de tarefas e timer. Não há execução agendada, contínua ou depois que o aplicativo fecha. Os atalhos da interface preenchem comandos para revisão. Rotinas não são criptografadas e limpar memória remove apenas notas.

## Intelligence: contexto e recuperação local

- selecionar projeto Caju: define explicitamente a referência da sessão; o projeto deve estar cadastrado.
- contexto: mostra projeto atual e até cinco referências recentes.
- analisar esse projeto: consulta o projeto selecionado, sem modificar arquivos.
- editar projeto atual ou abrir projeto atual: apresenta o alvo e exige confirmar referência em até 30 segundos. Cancelar ou outro comando invalida a confirmação.
- sugestões: indica ações relacionadas ao projeto atual, sem executá-las.
- buscar nas notas Java: busca lexical local em notas, tarefas e nomes de projetos, até 500 registros por categoria, mostrando até 10 resultados; não pesquisa conteúdo de arquivos.
- limpar contexto: remove apenas referências temporárias.

O contexto não grava histórico de conversa nem envia dados ao modelo opcional. Expira 30 minutos após a última seleção explícita, ou ao fechar a aplicação. A recuperação usa correspondência lexical, não embeddings nem inferência generativa. Referências só são resolvidas em comandos específicos; rotinas continuam exigindo nomes explícitos.

## Distribuição: Windows x64

O workflow de CI executa os testes em quatro ambientes e depois empacota ZeroTwo.exe com PyInstaller, gera ZeroTwo-Setup.exe com Inno Setup, testa instalação/desinstalação silenciosa e disponibiliza os arquivos no artefato ZeroTwo-Windows-x64. O aplicativo portátil deve ser extraído por inteiro. O instalador usa a conta do usuário, sem exigir administração. Os binários não têm assinatura digital; o Windows pode exibir avisos. Verifique o SHA-256 antes da instalação.

O pacote inclui o núcleo e Tkinter; voz e modelos locais opcionais não integram o pacote básico. Para testar voz, use a versão Python com requirements-voz.txt. Ollama depende de instalação e modelo local separados.

Preferências: som do temporizador, animação e tamanho do texto, salvas em ~/.zero_two/configuracoes.json. O banco existente é preservado. A desinstalação não apaga os dados pessoais em ~/.zero_two. Para apagá-los integralmente, feche o aplicativo e remova essa pasta manualmente, após backup se desejar.

### Construção manual no Windows

```powershell
python -m pip install -r requirements-build.txt
python scripts/gerar_icone.py
python -m PyInstaller --noconfirm --clean --windowed --onedir --name ZeroTwo --icon zero_two/assets/zero_two.ico --add-data "zero_two/assets/zero_two.ico;zero_two/assets" launcher.py
```

Com Inno Setup instalado, compile installer/zero-two.iss. O artefato é gerado em dist/. A versão 1.0 é o primeiro MVP. Antes de publicar uma release definitiva, confirme a CI do commit atual e teste manualmente a interface e a instalação em uma máquina Windows real.

## Comandos

| Exemplo | Ação |
|---|---|
| ajuda | Lista de comandos |
| calc (2+3)*4 | Calculadora AST limitada |
| hora / data | Hora ou data local |
| abra GitHub | Atalho permitido |
| pesquise Python | Abre pesquisa no navegador |
| guarde projeto=Java | Salva uma nota explicitamente |
| lembrar projeto | Recupera uma nota |
| memórias | Lista até 100 chaves |
| esqueça projeto | Exclui uma nota |
| limpar memória | Pede confirmação por 30 segundos |

A memória usa SQLite em ~/.zero_two/memoria.sqlite3; --memoria permite outro caminho. Não salva conversas automaticamente. As notas, tarefas e caminhos de projetos não são criptografados pelo app; não use para senhas. Exclusões são lógicas, não apagamento forense.

## IA opcional

Com Ollama instalado e um modelo local disponível:
```sh
python -m zero_two --desktop --modelo NOME_DO_MODELO
```

Digite "ia sua pergunta" para consultar o modelo. O adaptador utiliza apenas HTTP em 127.0.0.1:11434. Não envia notas nem histórico automaticamente; não executa respostas como comandos. Outras implementações podem seguir o protocolo Modelo. Sem modelo, os demais recursos funcionam.

## Voz opcional

```sh
python -m pip install -r requirements-voz.txt
python -m zero_two --desktop --voz-modelo CAMINHO_MODELO_VOSK_PT
```

Instale separadamente um modelo Vosk em português. A interface oferece captura manual de cinco segundos e transcrição para revisão antes de enviar. A leitura por voz usa pyttsx3, depende das vozes e drivers instalados e é desativada por padrão. Sem voz, nenhum pacote de áudio é necessário. Não há escuta contínua.

## Arquitetura

- agente.py: coordena intenção, registro, memória e modelo opcional.
- intencoes.py: comandos determinísticos com normalização Unicode e preservação de argumentos.
- habilidades.py: registro explícito por instância.
- memoria.py: SQLite com operações parametrizadas.
- modelos.py: protocolo e adaptador Ollama local.
- desktop.py e voz.py: interfaces e áudio opcionais.
- matematica.py e ferramentas.py: habilidades locais, sem shell arbitrário.

Para novas habilidades, registre uma função e uma intenção explícita; não carregue plugins de terceiros automaticamente.

## Legado e limites

O bot Discord original (bot.py, zerotwo.py e cogs/) continua preservado, com requirements-discord.txt separado. A Akame não foi alterada. A nova interface não pretende ser um chatbot generativo completo. Reconhecimento é por regras, não aprendizado de máquina. Não há controle global de mídia, integração Discord moderna ou automação autônoma. Integrações reais de áudio, desktop e modelos exigem validação no computador do usuário.

