#  RPA - Gestão de Checklists de Sinistros

Este repositório contém os scripts de Automação Robótica de Processos (RPA) desenvolvidos em Python para otimizar a rotina do setor de Prevenção de Perdas. O ecossistema automatiza a extração, atualização e aprovação de checklists de sinistros (como assaltos e arrombamentos) da plataforma Checklist Fácil para a rede de lojas (Pague Menos e Extrafarma).

##  Estrutura do Esquadrão (Scripts)

O projeto é dividido em três robôs principais que atuam em esteira:

* **`extratorchecklist.py`**: O trator principal. Realiza o login na plataforma Checklist Fácil, navega até o BI, configura e força o download do relatório no formato "Itens em colunas" (bypassando bloqueios de interface), renomeia o arquivo e faz o upload automático via Drag and Drop invisível para o SharePoint corporativo.
* **`atualizador_base_sinistros.py`**: Responsável por ler a base extraída, realizar o tratamento dos dados e atualizar as planilhas e painéis de controle de sinistros.
* **`aprovador_checklist.py`**: Navega pelo sistema para realizar a aprovação ou movimentação sistêmica em lote dos checklists já avaliados.

## 🛠️ Tecnologias Utilizadas

* **Python 3.x**
* **Selenium WebDriver**: Automação web e injeção de JavaScript para bypass de interface (Material Design).
* **OS & Shutil**: Manipulação e transferência segura de arquivos locais.
* **Python-dotenv**: Gerenciamento seguro de credenciais em ambiente local.
* **Integrações**: Plataforma Checklist Fácil e Microsoft SharePoint.

 Segurança e Credenciais

Este projeto utiliza um "cofre" local para evitar o vazamento de credenciais no controle de versão corporativo. **NUNCA suba senhas no código fonte.**

### Como configurar o ambiente local:

1. Instale as dependências necessárias:
   ```bash
   pip install selenium python-dotenv

   2. Baixe o Microsoft Edge WebDriver compatível com a versão do seu navegador e coloque no caminho especificado nos scripts (ex: C:\Robo\msedgedriver.exe).

   3.Crie um arquivo chamado exatament .env na raiz do projeto (mesma pasta dos scripts) e adicione suas credenciais:
   USUARIO_CHECKLIST=seu_usuario_aqui
   SENHA_CHECKLIST=sua_senha_aqui
   4.Certifique-se de que o arquivo .env está listado no seu .gitignore.
   Como Executar
   Com o ambiente configurado, basta rodar o script desejado pelo terminal. Exemplo para rodar o extrator:
   python extratorchecklist.py
   Aviso de Ação Manual: Durante a execução do extratorchecklist.py, o robô fará uma pausa de 5 segundos na tela de exportação de BI do Checklist Fácil. Nesse intervalo, o operador deve selecionar manualmente a opção de exportação desejada (ex: XLSX -> Itens em colunas). Após a contagem, o robô retoma o controle e finaliza o processo até o SharePoint.

Desenvolvido para automatização e ganho de escala na análise de dados de segurança patrimonial.
   
