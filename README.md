# Robo_WhatsappBI_V2

![Status](https://img.shields.io/badge/status-em%20desenvolvimento%20ativo-blue)
![Python](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/backend-Flask-000000?logo=flask&logoColor=white)
![Streamlit](https://img.shields.io/badge/frontend-Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![SQLite](https://img.shields.io/badge/database-SQLite-003B57?logo=sqlite&logoColor=white)

Sistema de automação para captura de painéis/relatórios de Business Intelligence (Power BI) e envio automatizado ou sob demanda via WhatsApp Web, composto por um servidor local na máquina Matriz (Flask + relógio de agendamento + motor Selenium) e um painel de controle web (Streamlit) conectado remotamente via túnel HTTP/HTTPS (como Ngrok).

---

## Sumário

1. [Identificação do Projeto](#1-identificação-do-projeto)
2. [Sobre o Projeto](#2-sobre-o-projeto)
3. [Funcionalidades do Sistema](#3-funcionalidades-do-sistema)
4. [Tecnologias Utilizadas](#4-tecnologias-utilizadas)
5. [Demonstração Visual](#5-demonstração-visual)
6. [Requisitos do Sistema](#6-requisitos-do-sistema)
7. [Instalação e Configuração](#7-instalação-e-configuração)
8. [Estrutura de Diretórios](#8-estrutura-de-diretórios)
9. [Manual de Utilização](#9-manual-de-utilização)
10. [Regras de Negócio e Funcionamento Interno](#10-regras-de-negócio-e-funcionamento-interno)
11. [Banco de Dados e Armazenamento](#11-banco-de-dados-e-armazenamento)
12. [Configurações e Variáveis de Ambiente](#12-configurações-e-variáveis-de-ambiente)
13. [Segurança e Controle de Acesso](#13-segurança-e-controle-de-acesso)
14. [Tratamento de Erros e Soluções](#14-tratamento-de-erros-e-soluções)
15. [Histórico de Versões — CHANGELOG](#15-histórico-de-versões--changelog)
16. [Manutenção e Evolução](#16-manutenção-e-evolução)
17. [Autor e Licença](#17-autor-e-licença)

---

## 1. Identificação do Projeto

* **Nome oficial do sistema:** `Robo_WhatsappBI_V2` (também referenciado nos fluxos e logs como automação de relatórios B.I. / Sakamoto B.I.).
* **Descrição resumida:** Plataforma de automação e disparo de relatórios de B.I. para WhatsApp com agendamento contínuo na máquina Matriz e gerenciamento remoto via interface web.
* **Objetivo principal:** Automatizar o ciclo de acesso a relatórios de B.I., navegação/seleção de abas ou palavras-chave e envio para grupos ou destinatários no WhatsApp, evitando envios em feriados e permitindo disparos manuais, em lote ou programados.
* **Versão atual:** `V2` (conforme identificação do repositório).
* **Status do desenvolvimento:** Em evolução ativa, com validação em ambiente de testes isolado (ex.: porta `5001`) para consolidação de novas regras (como gestão de feriados, normalização de datas e ajustes de timeout/feedback na interface web).
* **Tecnologias principais:** Python, Flask, Streamlit, Selenium, SQLite (`auth.py`), JSON e CSV.

---

## 2. Sobre o Projeto

### O que é o sistema
O `Robo_WhatsappBI_V2` é uma solução dividida em dois papéis principais:
1. **Máquina Matriz (Backend/Automação):** Executa continuamente um loop de agendamento (`loop_agendamento`), expõe uma API REST em Flask para leitura/gravação de dados, consulta de logs, abertura manual de sessões de navegador e disparo de automações via `motor_selenium.py`.
2. **Painel Web (Frontend):** Aplicação em Streamlit que permite aos usuários autenticados consultar relatórios, cadastrar novos agendamentos, disparar execuções (individuais, em lote ou gerais), acompanhar logs filtrados e gerenciar feriados e usuários.

### Problema resolvido e motivação
O envio manual recorrente de relatórios de B.I. ao longo do dia consome tempo operacional, está sujeito a esquecimentos ou atrasos e exige acesso direto ao computador onde as sessões de navegador estão autenticadas. Além disso, robôs em execução contínua (24x7) podem disparar relatórios indevidamente em feriados ou recessos se não houver bloqueio por data.

### Principais objetivos
* Garantir o disparo pontual de relatórios conforme dias da semana e horários configurados.
* Permitir acionamento remoto sob demanda (relatório único, fila/lote ou todos) com identificação do operador.
* Impedir envios em datas cadastradas como feriados ativos.
* Oferecer visibilidade centralizada do histórico de execuções com filtros e exportação.

### Usuários e benefícios
* **Usuários:** Analistas de B.I., equipes operacionais e administradores responsáveis pelo monitoramento de indicadores e comunicação via WhatsApp.
* **Benefícios:** Padronização e pontualidade nas entregas, redução de falhas humanas, rastreabilidade por operador/horário e isolamento de testes em porta separada antes de subir alterações para produção.

---

## 3. Funcionalidades do Sistema

### Arquitetura de Fluxo (Visão Geral)

```mermaid
flowchart LR
    subgraph Web["Painel Web (Streamlit)"]
        UI["Interface & Navegação"]
        API_CLIENT["Cliente HTTP (requests)"]
    end

    TUNNEL["Túnel HTTP/HTTPS (ex.: Ngrok)"]

    subgraph Matriz["Máquina Matriz (Flask + Thread Agendador)"]
        FLASK["API Flask (/dados, /salvar_dados, /logs, /disparar_robo, /feriados, /gerenciar_feriado)"]
        SCHED["Relógio 24x7 (loop_agendamento)"]
        FERIADOS["Validação de Feriados (CSV / auth)"]
        MOTOR["motor_selenium.py (Chrome / Firefox)"]
    end

    UI --> API_CLIENT --> TUNNEL --> FLASK
    FLASK -->|"Thread separada"| MOTOR
    SCHED --> FERIADOS
    FERIADOS -->|"Dia útil / não bloqueado"| MOTOR
```

### Funcionalidades Implementadas

#### Módulo de Relatórios e Agendamento
* **Listagem e busca de relatórios:** Exibe relatórios configurados com título, grupo, aba/palavra-chave (`keyword`), destinatário, horários, dias da semana e estado ativo/inativo, com filtro textual por título, grupo ou destinatário.
* **Cadastro e edição de relatórios:** Permite criar novos relatórios e alterar campos como título, URL do Power BI, palavra-chave (`keyword`), destinatário, grupo, dias da semana e horários.
* **Ativação/desativação e exclusão:** Permite alternar rapidamente o estado `active` de um relatório ou removê-lo da lista persistida.

#### Módulo de Execução (Manual, Lote, Geral e Automática)
* **Disparo individual, em lote e geral:** Aciona a rota `/disparar_robo` com comando `individual`, `lote` ou `tudo`, informando o usuário solicitante e o navegador selecionado (`chrome` ou `firefox`).
* **Relógio interno de agendamento (`loop_agendamento`):** Monitora continuamente o horário atual (`HH:MM`), a data (`YYYY-MM-DD`) e o dia da semana (`weekday`), disparando os relatórios elegíveis e registrando `last_run` para evitar múltiplos disparos no mesmo minuto.

#### Módulo de Feriados e Bloqueio de Envios
* **Validação de feriados:** Verifica se a data atual corresponde a um feriado ativo antes de executar envios, suspendendo o disparo quando a data estiver bloqueada e registrando o motivo no log.
* **Cadastro, consulta, ativação/desativação e remoção via painel e arquivo:** Permite visualizar datas cadastradas, adicionar novas datas, ativar/desativar bloqueios ou excluir registros, mantendo compatibilidade com datas normalizadas (`YYYY-MM-DD`, inclusive convertendo entradas `DD/MM/YYYY` originadas de edição manual/planilha).

#### Módulo de Logs e Exportação
* **Consulta e estruturação de logs:** Busca o histórico da Matriz via `/logs`, extrai data/hora, identifica o operador responsável quando disponível e classifica o status da linha em tabela interativa.
* **Filtros e exportação CSV:** Filtra registros por dia e por usuário e exporta o resultado em arquivo `.csv` delimitado por `;` com codificação `UTF-8` com BOM (`utf-8-sig`).

#### Módulo de Acesso, Sessões e Controle da Matriz
* **Autenticação e cadastro/edição de usuários:** Realiza login via `auth.py`, permite criar o primeiro administrador quando o banco está vazio e gerencia usuários (cadastro, edição, ativação/inativação e redefinição de senha).
* **Abertura manual de sites e comandos de encerramento:** Permite abrir WhatsApp Web ou Power BI com perfil dedicado do navegador na máquina Matriz, além de disponibilizar rotas para encerrar servidor/túnel ou desligar a máquina host.

### Funcionalidades Parciais ou em Ajuste
* **Feedback de envio de fila no Streamlit:** Ajustes de `timeout` e tratamento de exceções (`st.rerun()` fora de bloco `try/except` genérico) para evitar exibição de erro após envio bem-sucedido.
* **Padronização de bloqueio manual vs. automático em feriados:** Garantia de que tanto o agendador automático quanto os disparos manuais respeitem a validação de feriados conforme a regra desejada no ambiente de teste.
* **Análise por IA (`google.generativeai`):** O campo de palavra-chave existe no cadastro de relatórios, mas execuções podem rodar com análise de IA desativada/fallback quando não configurada ou com avisos de descontinuação da biblioteca legada.

### Funcionalidades Planejadas
* Promoção completa para produção das rotinas testadas em ambiente isolado (porta `5001` e base de feriados) após ciclo integral de testes.
* Definição de política de permissões caso se deseje restringir novamente certas ações administrativas a perfis específicos (atualmente o painel iguala o acesso entre usuários autenticados).

---

## 4. Tecnologias Utilizadas

| Tecnologia | Finalidade no Projeto |
| :--- | :--- |
| **Python** | Linguagem principal de backend, automação, manipulação de arquivos e interface web. |
| **Flask** | Servidor HTTP na máquina Matriz para expor rotas de dados, logs, disparos, feriados e controle. |
| **Streamlit** | Framework web para construção do painel de controle e telas de operação/administração. |
| **Selenium** | Automação de navegador (`Chrome` e `Firefox`) para acessar relatórios e realizar envios no WhatsApp. |
| **SQLite (`sqlite3` via `auth.py`)** | Armazenamento relacional local de usuários e credenciais/perfis de acesso. |
| **JSON** | Persistência estruturada da lista de relatórios, configurações, horários e controle `last_run`. |
| **CSV** | Armazenamento tabular editável de feriados (`data;descricao;tipo;ativo`) e exportação filtrada de logs. |
| **Pandas & `re` / `unicodedata`** | Tabulação, filtragem, normalização de datas/textos e exportação de logs no painel Streamlit. |
| **Requests** | Comunicação HTTP entre o painel Streamlit e a API Flask da Matriz. |
| **Ngrok (ou túnel equivalente)** | Exposição segura/remota da porta local do Flask para acesso pelo painel web externo. |

---

## 5. Demonstração Visual

Esta seção está reservada para capturas de tela (`.png`/`.jpg`) e gravações (`.gif`) do sistema em execução. Nenhum arquivo de imagem foi inventado ou incluído automaticamente; adicione os arquivos na pasta do repositório e referencie-os conforme o padrão abaixo:

* **Tela de Login e Controle Lateral:** `<!-- Adicione aqui: ![Login e Controle Lateral](caminho/para/imagem_login.png) -->`
* **Gerenciamento de Relatórios e Fila de Envio:** `<!-- Adicione aqui: ![Relatórios e Fila](caminho/para/imagem_relatorios.png) -->`
* **Cadastro de Novo Relatório:** `<!-- Adicione aqui: ![Cadastrar Relatório](caminho/para/imagem_cadastro.png) -->`
* **Monitoramento e Exportação de Logs:** `<!-- Adicione aqui: ![Monitorar Logs](caminho/para/imagem_logs.png) -->`
* **Gestão de Feriados:** `<!-- Adicione aqui: ![Gestão de Feriados](caminho/para/imagem_feriados.png) -->`
* **Controle de Usuários e Controle da Matriz:** `<!-- Adicione aqui: ![Controle da Matriz](caminho/para/imagem_matriz.png) -->`

---

## 6. Requisitos do Sistema

* **Python:** Versão `3.10` ou superior (recomendado `3.11+` para evitar avisos de fim de suporte de bibliotecas em versões mais antigas do ecossistema Python).
* **Sistema operacional:** Windows (necessário para comandos nativos de abertura de navegadores/perfis e rotinas administrativas via PowerShell/Windows).
* **Dependências Python:** `flask`, `streamlit`, `requests`, `pandas`, `selenium` (e bibliotecas auxiliares utilizadas pelo `motor_selenium.py` e `auth.py`).
* **Hardware:** Máquina Matriz com memória RAM e CPU suficientes para manter o servidor Flask, o loop de agendamento 24x7 e instâncias do navegador (`Chrome`/`Firefox`) abertas durante os envios.
* **Conexão com internet:** Obrigatória para acesso ao Power BI, WhatsApp Web, túnel remoto (quando o painel web está fora da rede local) e requisições HTTP entre web e Matriz.
* **Serviços externos necessários:** Contas/sessões ativas no Power BI e WhatsApp Web (previamente autenticadas nos perfis do navegador) e serviço de túnel (ex.: Ngrok) caso o acesso ao painel ocorra remotamente.

---

## 7. Instalação e Configuração

### 1. Clonar o repositório e acessar a pasta

```bash
git clone <URL_DO_REPOSITORIO>
cd Robo_WhatsappBI_V2
```

### 2. Criar e ativar o ambiente virtual

**Windows (CMD / PowerShell):**
```cmd
python -m venv .venv
.venv\Scripts\activate
```

**Linux (quando aplicável para desenvolvimento/testes de interface):**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Instalar as dependências

```bash
pip install --upgrade pip
pip install flask streamlit requests pandas selenium
```

> Caso o seu `motor_selenium.py` utilize pacotes adicionais (como gerenciador de drivers ou bibliotecas de IA), instale-os no mesmo ambiente virtual antes de iniciar.

### 4. Configurar arquivos, banco de dados e integrações

1. **Arquivos de dados e logs:** Garanta que o diretório da Matriz contenha (ou possa criar com permissão de escrita) os arquivos JSON de relatórios, configuração e histórico de logs, além do arquivo de feriados (`feriados.csv`).
2. **Banco de dados (`auth.py`):** Ao iniciar o sistema, a rotina de inicialização cria automaticamente o banco SQLite e suas tabelas caso ainda não existam. No primeiro acesso sem usuários cadastrados, o primeiro login cria o administrador inicial.
3. **Integração Web ↔ Matriz:** Configure a URL do túnel/servidor no painel Streamlit e garanta que o token de comunicação seja idêntico entre o cliente e o servidor Flask.
4. **Isolamento de testes:** Para testar alterações sem afetar a operação principal, utilize uma pasta/cópia separada e uma porta distinta (por exemplo, `5001` no Flask), apontando o túnel e a URL do painel para essa porta de teste.

### 5. Executar o sistema

Em terminais separados (com o ambiente virtual ativado):

**Iniciar o servidor da Matriz:**
```cmd
python robo_matriz.py
```

**Iniciar o painel Web (Streamlit):**
```cmd
streamlit run app_web.py
```

---

## 8. Estrutura de Diretórios

A estrutura abaixo reflete os componentes centrais identificados no projeto (os nomes exatos do arquivo principal da Matriz e de arquivos auxiliares podem variar conforme a pasta local ou ambiente de teste):

```text
Robo_WhatsappBI_V2/
├── app_web.py                  # Interface web em Streamlit (login, relatórios, logs, feriados, usuários, matriz)
├── robo_matriz.py              # Servidor Flask, relógio 24x7 (loop_agendamento) e orquestração de disparos
├── motor_selenium.py           # Motor de automação com Selenium (navegação B.I. e envio via WhatsApp)
├── auth.py                     # Autenticação, gestão de usuários no SQLite e funções auxiliares
├── feriados.csv                # Base de feriados/datas bloqueadas (data;descricao;tipo;ativo)
├── sakamoto_dados.json         # Cadastro de relatórios, dias, horários, status e controle last_run
├── sakamoto_historico.txt      # Histórico contínuo de logs de execução e eventos do sistema
├── sakamoto_config.json        # Configurações locais da Matriz (quando utilizado)
└── README.md                   # Documentação técnica do projeto
```

---

## 9. Manual de Utilização

### 1. Iniciar o sistema e realizar o acesso
1. Inicie o processo da Matriz para ativar o loop de agendamento e a API Flask.
2. Abra o painel Streamlit no navegador e faça login com seu e-mail e senha.
3. Caso o banco de usuários esteja vazio, preencha e-mail e senha na tela inicial para registrar o primeiro administrador e, em seguida, entre novamente.

### 2. Navegar pelas telas
Na barra lateral esquerda, após o login:
* Escolha o navegador da automação (`Chrome` ou `Firefox`).
* Utilize **⚡ Forçar Envio de TUDO** para disparar todos os relatórios cadastrados.
* Selecione a tela desejada em **Menu de Navegação**:
  * **📋 Relatórios Cadastrados:** Pesquisar, ativar/desativar, editar, excluir, disparar individualmente (`🚀`) ou montar e enviar uma fila (`📤 Enviar Fila`).
  * **➕ Cadastrar Novo Relatório:** Preencher título, link do Power BI, palavra-chave, destinatário, administrador, grupo, dias da semana e horários.
  * **📜 Monitorar Logs:** Carregar/atualizar logs, filtrar por dia ou usuário e exportar o resultado em CSV.
  * **📅 Feriados:** Visualizar feriados cadastrados, filtrar por tipo, adicionar novas datas, ativar/desativar bloqueios ou excluir datas.
  * **👥 Controle de Usuarios:** Cadastrar novos usuários ou editar dados, perfil, status ativo e senha.
  * **💀🔌 Controle Matriz:** Atualizar a URL do túnel, abrir WhatsApp ou Power BI manualmente na Matriz para login/QR Code e acionar comandos de desligamento.

### 3. Interpretar resultados
* **Painel Web:** Mensagens de sucesso confirmam que a requisição foi aceita pela API da Matriz; mensagens de erro ou timeout indicam falha de comunicação, tempo de resposta excedido ou erro de requisição.
* **Logs e CSV:** As linhas registram data/hora, operador ou execução automática e mensagens de andamento/resultado. Na exportação CSV, os campos passam por limpeza de acentos/caracteres especiais e usam `;` como separador de colunas para facilitar abertura em planilhas.

---

## 10. Regras de Negócio e Funcionamento Interno

1. **Validação de feriados antes do envio:**
   * Antes de processar disparos, o sistema verifica se a data atual (`YYYY-MM-DD`) consta na base de feriados com status ativo (`1` / `True`).
   * Quando a data é identificada como feriado ativo, o disparo é suspenso e registrado no log.
   * Datas vindas com formato `DD/MM/YYYY` (como ocorre ao editar/salvar um CSV no Excel) devem ser normalizadas para `YYYY-MM-DD` para que a comparação com a data atual funcione corretamente.
2. **Critérios do relógio automático (`loop_agendamento`):**
   * Roda em loop contínuo em *thread* separada (`daemon=True`), verificando periodicamente a hora atual (`HH:MM`), a data (`YYYY-MM-DD`) e o dia da semana (`0` a `6`, onde `0` é segunda-feira).
   * Ignora relatórios com `active == False` ou cujo dia da semana não esteja presente em `days`.
   * Utiliza o dicionário `last_run` por horário para garantir que um mesmo horário não seja disparado repetidamente no mesmo dia.
   * Persiste `last_run` atualizado no JSON antes de iniciar a execução das tarefas encontradas no minuto.
3. **Concorrência e isolamento de arquivos:**
   * Utiliza bloqueios (`threading.Lock`) ao ler/gravar arquivos compartilhados (como JSON e CSV) para reduzir risco de corrupção ou leitura incompleta por acesso simultâneo entre requisições web e o loop do relógio.
   * Usa caminhos baseados no diretório do script (`BASE_DIR`) para evitar conflitos quando o processo é iniciado de outro diretório.
4. **Disparos manuais, em lote e gerais:**
   * `tudo`: seleciona todos os relatórios cadastrados.
   * `individual`: seleciona o relatório correspondente ao índice informado.
   * `lote`: seleciona os relatórios correspondentes à lista de índices informada (evitando duplicidades na montagem da fila na interface).

---

## 11. Banco de Dados e Armazenamento

* **Banco relacional (`SQLite`):** Gerenciado via `auth.py`, armazena os dados de usuários (`nome`, `email`, `senha`, `classe`, `ativo`, entre outros campos definidos no schema). É inicializado automaticamente na partida da aplicação quando necessário.
* **Arquivo CSV de feriados (`feriados.csv`):** Armazena as datas bloqueadas com colunas `data;descricao;tipo;ativo`, onde `ativo` utiliza `1` para bloqueio ativo e `0` para inativo.
* **Arquivos JSON:**
  * Armazenam os relatórios configurados (`title`, `url`, `keyword`, `destination`, `admin`, `group`, `active`, `days`, `times`, `last_run`) e configurações de operação.
* **Arquivo de histórico de logs (`sakamoto_historico.txt`):** Registro append-only (acumulativo) das linhas de log com timestamp `[YYYY-MM-DD HH:MM:SS]`.
* **Backup e restauração:** Recomenda-se copiar periodicamente o arquivo `.db` do SQLite, o `feriados.csv` e o JSON de relatórios para um diretório seguro fora da pasta de execução. Para restaurar, interrompa o servidor, substitua os arquivos pela cópia íntegra e reinicie a aplicação.

---

## 12. Configurações e Variáveis de Ambiente

Atualmente, as configurações principais estão definidas diretamente no código-fonte ou no `st.session_state` da aplicação Streamlit. Para ambientes compartilhados ou repositórios públicos, recomenda-se centralizá-las em variáveis de ambiente (por exemplo, via `.env` e um arquivo `.env.example`).

| Variável / Parâmetro | Finalidade | Obrigatória? | Exemplo Fictício |
| :--- | :--- | :---: | :--- |
| `TOKEN_SECRETO` / `TOKEN` | Autentica as chamadas entre o painel Web e a API Flask da Matriz. | Sim | `seu_token_secreto_de_exemplo_aqui` |
| `URL_NGROK` / `URL_BASE` | Endereço HTTP/HTTPS da API da Matriz acessado pelo Streamlit. | Sim | `https://subdominio-exemplo.ngrok-free.dev` |
| Porta do servidor Flask | Define a porta de escuta local (ex.: `5000` oficial ou `5001` em teste). | Sim | `5001` |
| Caminho do banco SQLite | Localização do arquivo de banco de dados de autenticação/usuários. | Sim | `./usuarios_teste.db` |
| Caminho do CSV de feriados | Localização do arquivo `feriados.csv` usado na validação de datas. | Sim | `./feriados.csv` |

> **Atenção:** Nunca publique tokens reais, senhas, URLs privadas de produção ou credenciais de serviços no repositório. Mantenha valores reais apenas localmente e utilize um `.env.example` com placeholders.

---

## 13. Segurança e Controle de Acesso

* **Autenticação:** Realizada pelo módulo `auth.py` com verificação de e-mail e senha. Quando não há usuários cadastrados, o primeiro cadastro cria o administrador inicial.
* **Autorização e níveis de acesso:** O sistema distingue perfis como `user` e `ADM` no cadastro/edição de usuários; na navegação do painel web atual, as telas principais e administrativas foram igualadas para os usuários autenticados.
* **Controle de sessão:** Gerenciado no navegador via `st.session_state` no Streamlit (`logged_in`, `user_data`, `email_usuario`, `tela_atual`, `url_ngrok`). O botão **Sair / Logout** limpa o estado da sessão.
* **Comunicação via API:** As rotas do Flask verificam o token enviado na query string (`GET`) ou no corpo JSON (`POST`), retornando `403` (`Acesso negado`) quando inválido.
* **Cuidados operacionais:** Como o painel web pode expor endpoints críticos (como abertura de navegador na máquina host, encerramento do servidor/túnel ou desligamento da máquina), proteja o acesso ao túnel, não exponha o servidor sem autenticação adequada e não comite tokens ou bancos reais no GitHub.

---

## 14. Tratamento de Erros e Soluções

| Problema / Mensagem | Causa Provável | Solução Prática |
| :--- | :--- | :--- |
| `404` em `/feriados` ou `/gerenciar_feriado` | Servidor Flask rodando versão antiga sem as rotas de feriados ou não reiniciado após edição. | Atualize o script do servidor na Matriz com as rotas de feriados e reinicie o processo. |
| `name 'auth' is not defined` | Módulo `auth` não importado no arquivo da Matriz ou função chamada sem importação/definição. | Importe `auth` (ou defina/importe as funções necessárias de feriados) no topo do script da Matriz. |
| Feriado cadastrado no CSV não bloqueia envio hoje | Data salva no formato `DD/MM/YYYY` pelo Excel sem normalização, `ativo` diferente de `1`, ou arquivo aberto/travado no Excel. | Feche o arquivo no Excel, garanta `ativo=1` e normalize datas `DD/MM/YYYY` para `YYYY-MM-DD` na leitura. |
| Janela do robô fecha após iniciar | Encerramento externo, chamada às rotas de desligamento, execução sem terminal persistente ou exceção não capturada. | Execute via `CMD`/`PowerShell` aberto para ler o log/erro, verifique `sakamoto_historico.txt` e evite cliques acidentais em desligamento. |
| Mensagem de erro após clicar em **Enviar Fila** | `st.rerun()` dentro de bloco `try:` capturado por `except:` genérico, ou tempo limite (`timeout`) curto na rede/túnel. | Mantenha `st.rerun()` fora do `try/except`, trate exceções específicas e utilize `timeout` adequado (ex.: `15s`). |
| Falha ao conectar à Matriz no painel | Robô local desligado, porta incorreta ou URL do túnel desatualizada no painel. | Confirme que o Flask está rodando na porta esperada e atualize a URL na tela de controle da Matriz. |

---

## 15. Histórico de Versões — CHANGELOG

Não há histórico formal anterior registrado no repositório. Utilize a estrutura abaixo para documentar as próximas entregas:

### [Não lançado / Em testes — V2]
* Adicionada estrutura de validação de feriados e gerenciamento de datas via CSV e painel web.
* Implementados ajustes de fluxo, normalização de datas, controle de concorrência e isolamento de testes (porta `5001`).
* Igualado o acesso às abas do painel web para os usuários autenticados.

### [Base — V2]
* Estrutura inicial com servidor Flask, loop de agendamento, motor Selenium, autenticação via `auth.py` e painel Streamlit com relatórios, logs e controle da Matriz.

---

## 16. Manutenção e Evolução

* **Adicionar funcionalidades ou modificar módulos:** Mantenha o isolamento entre camadas — alterações de interface e filtros ficam no `app_web.py`, regras de agendamento, rotas e locks no script da Matriz, autenticação/usuários no `auth.py` e automação de navegador no `motor_selenium.py`.
* **Atualizar dependências:** Teste atualizações de pacotes em ambiente virtual isolado, observando compatibilidade entre versões de Python, Selenium, drivers de navegador e bibliotecas web.
* **Manter dados e banco:** Realize backups periódicos do banco SQLite, do `feriados.csv` e dos arquivos JSON. Ao alterar esquemas ou estruturas de dados, garanta retrocompatibilidade com registros existentes.
* **Investigar erros:** Consulte o console onde o servidor está rodando e o arquivo `sakamoto_historico.txt` em ordem cronológica; reproduza cenários em ambiente de teste isolado antes de aplicar na produção.

---

## 17. Autor e Licença

* **Autor / Equipe responsável:** *A definir pelo responsável do projeto / equipe de desenvolvimento.*
* **Organização / Departamento:** *A definir pela organização responsável.*
* **Contato institucional:** *A definir pelo responsável do projeto.*
* **Licença:** Nenhuma licença foi encontrada definida no repositório até o momento. Recomenda-se que o responsável adicione um arquivo `LICENSE` (por exemplo, MIT, Apache-2.0 ou licença proprietária interna) e atualize esta seção conforme a política da organização.