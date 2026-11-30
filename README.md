# 📊 Data Pilot

O **Data Pilot** é uma aplicação construída em Python que combina um painel interativo de análise de dados (Dashboard) com um Agente de IA Conversacional. 

O grande diferencial deste projeto é a arquitetura baseada em **Function Calling** (Uso de Ferramentas): a Inteligência Artificial não inventa números (alucinação). Em vez disso, o LLM atua como um orquestrador que interpreta a pergunta do usuário em linguagem natural, escolhe qual função Python executar, e o Python devolve o cálculo exato extraído da base de dados para a IA formular a resposta final.

Os dados utilizados são provenientes de uma planilha de vendas fictícia (`sales.csv`), processados e limpos via Pandas.

## Como instalar e rodar o projeto

1. **Clone o repositório:**
   ```bash
   git clone https://github.com/Hahava1/dio-data-pilot.git
   cd NOME_DO_REPOSITORIO
   ```

2. **Crie e ative o ambiente virtual:**
   ```bash
   python -m venv venv
   # No Windows:
   venv\Scripts\activate
   # No Linux/Mac:
   # source venv/bin/activate
   ```

3. **Instale as dependências:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure as Variáveis de Ambiente:**
   - Faça uma cópia do arquivo `.env.example` e renomeie para `.env`.
   - Insira a sua chave de API do OpenRouter no arquivo `.env`:
     ```text
     OPENROUTER_API_KEY=sua_chave_aqui
     ```

5. **Prepare os dados:**
   Execute o script de limpeza para gerar o arquivo padronizado (`sales_clean.csv`):
   ```bash
   python src/data_prep.py
   ```

6. **Inicie a aplicação:**
   ```bash
   streamlit run src/app.py
   ```

## Ferramentas da IA (Function Calling)

O agente de IA foi configurado com acesso a ferramentas específicas que refletem as métricas do painel. Ele decide autonomamente qual usar com base na pergunta do usuário:

* **`calcular_receita_total`**: Retorna o faturamento bruto dos pedidos concluídos.
* **`calcular_total_pedidos`**: Conta a quantidade de pedidos únicos concluídos.
* **`calcular_ticket_medio`**: Calcula o valor médio gasto por pedido.
* **`calcular_clientes_unicos`**: Contabiliza a quantidade de clientes distintos.
* **`calcular_taxa_cancelamento`**: Retorna o percentual de pedidos cancelados sobre o total.

## Melhoria Implementada: Parâmetros nas Ferramentas

Como desafio extra de evolução, a capacidade da IA foi expandida através da adição de uma **nova intenção com parâmetro**. 

Foi criada a ferramenta **`calcular_receita_por_categoria`**, que exige que a IA extraia da frase do usuário a categoria desejada (ex: "Eletrônicos" ou "Utilidades") e envie essa string em formato JSON como parâmetro para a função Python. O código filtra o DataFrame em tempo real e devolve a receita isolada daquela categoria. Isso prova que o LLM entende não apenas *qual* ferramenta usar, mas *como* configurá-la com base no contexto.
