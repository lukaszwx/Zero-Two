# Zero Two

Assistente pessoal local e modular em Python. Uma evolução do bot Discord original, incorporando conceitos selecionados do projeto [Akame](https://github.com/lukaszwx/Akame/tree/86c81cfeaff900e80cdbd3e024b324031e726cf7).

## Núcleo 0.1.0

- Reconhecimento determinístico de intenções em português.
- Registro de ferramentas e execução limitada a comandos conhecidos.
- Calculadora AST com limites de recursos, data, hora e utilidades.
- Pesquisa e atalhos explícitos no navegador; calculadora e bloco de notas no Windows.
- Sem Llama, Ollama, chave de API ou serviço obrigatório.

Não é um chatbot generativo. Pedidos desconhecidos não executam ações. Pesquisas e sites abrem o navegador e podem exigir internet.

## Executar

Python 3.10 ou superior, a partir da raiz do repositório:

```sh
python -m zero_two
python -m unittest discover -s tests -v
```

Experimente: `oi`, `ajuda`, `calc (2+3)*4`, `calc 5!`, `hora`, `abra GitHub`, `pesquise Python`, `sair`.

## Arquitetura

```text
zero_two/
  __main__.py     Interface de terminal
  agente.py       Coordenação e tratamento de erros
  intencoes.py    Normalização e reconhecimento
  ferramentas.py Registro e implementações de ferramentas
  matematica.py   Avaliador AST limitado
tests/           Testes unitários
```

## História e decisões

- Zero Two original: saudação, utilidades, calculadora AST e identidade.
- Akame: normalização Unicode, roteamento por intenção, registro explícito de ferramentas e atalhos de sistema.
- O classificador e o agente dependentes de Ollama não foram copiados. Controle de mídia por teclas globais também ficou de fora, pois não é específico do Spotify.
- Os arquivos originais `bot.py`, `zerotwo.py` e `cogs/` permanecem intactos como legado. O arquivo `requirements-discord.txt` registra as dependências antigas; o bot não foi revalidado e não é a entrada principal.

## Próximas etapas (não implementadas)

Memória local com consentimento e exclusão, interface desktop, adaptadores opcionais de modelos, integração Discord como canal opcional, e confirmação para ações sensíveis. Cada integração deve ser testável isoladamente.
