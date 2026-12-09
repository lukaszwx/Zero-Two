# Checklist de distribuição

## Automatizado
- Compilação e testes em Windows e Linux, Python 3.10 e 3.12.
- Build x64, autoteste congelado, instalação/desinstalação silenciosa.
- Pacote portátil e checksums SHA-256.
- Conferir o artefato ZeroTwo-Windows-x64 no run do commit de lançamento.

## Manual (antes de marcar a release como estável)
1. Instalar usando uma conta Windows comum e abrir pelo menu Iniciar.
2. Testar cálculo, notas, tarefas, cadastro de projeto e temporizador.
3. Conferir escala de tela, menu, tamanho do texto e preferência de som.
4. Fechar e abrir; verificar persistência das notas e tarefas.
5. Criar uma rotina de teste, conferir prévia e confirmar.
6. Testar cancelamento e tentativa de comando não autorizado.
7. Desinstalar e confirmar preservação do banco local.
8. Verificar o SHA-256 dos arquivos baixados. Os binários não são assinados.

Voz e Ollama são integrações opcionais e não fazem parte da validação do núcleo básico. Não publicar como release estável antes de concluir a validação manual.
