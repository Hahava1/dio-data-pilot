import os
import json
from dotenv import load_dotenv
from openai import OpenAI
from metrics import (
    calcular_receita_total,
    calcular_total_pedidos,
    calcular_ticket_medio,
    calcular_clientes_unicos,
    calcular_taxa_cancelamento,
    calcular_receita_por_categoria
)

load_dotenv()

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY"),
)

# 1. O Mapa de Execução

FUNCOES_DISPONIVEIS = {
    "calcular_receita_total": calcular_receita_total,
    "calcular_total_pedidos": calcular_total_pedidos,
    "calcular_ticket_medio": calcular_ticket_medio,
    "calcular_receita_por_categoria": calcular_receita_por_categoria,
    
}

# 2. O Cardápio de Ferramentas (JSON Schema)

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "calcular_receita_total",
            "description": "Calcula e retorna a receita total gerada apenas pelos pedidos concluídos. Use esta ferramenta quando o usuário perguntar sobre faturamento, ganhos, dinheiro total ou receita.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calcular_ticket_medio",
            "description": "Calcula e retorna o ticket médio (receita total dividida pelo número de pedidos). Use esta ferramenta quando o usuário perguntar sobre ticket médio, valor médio por venda, valor médio por pedido ou gasto médio do cliente.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "calcular_receita_por_categoria",
            "description": "Calcula a receita gerada por uma categoria específica de produtos. Use quando o usuário perguntar sobre o faturamento ou vendas de uma categoria (ex: Eletrônicos, Utilidades, Acessórios).",
            "parameters": {
                "type": "object",
                "properties": {
                    "categoria": {
                        "type": "string",
                        "description": "O nome da categoria a ser filtrada (ex: 'Eletrônicos', 'Utilidades')."
                    }
                },
                "required": ["categoria"]
            }
        }
    },
]

def perguntar_aos_dados(mensagem_usuario: str, df_atual) -> str:
    """Orquestra a conversa entre o usuário, o modelo e as funções Python."""
    
    # Modelo gratuito e rápido do OpenRouter que suporta Tools
    MODELO = "google/gemini-2.5-flash"
    
    mensagens = [
        {"role": "system", "content": "Você é um assistente de dados financeiros. Você deve SEMPRE usar as ferramentas disponíveis para buscar os números exatos. Nunca invente valores. Apenas explique os resultados retornados pelas ferramentas."},
        {"role": "user", "content": mensagem_usuario}
    ]

    # Primeira chamada: A IA avalia a pergunta e decide se usa uma ferramenta
    resposta_inicial = client.chat.completions.create(
        model=MODELO,
        messages=mensagens,
        tools=TOOLS,
        tool_choice="auto",
        max_tokens=1000
    )
    
    mensagem_retorno = resposta_inicial.choices[0].message
    
    # Verifica se a IA decidiu chamar alguma ferramenta
    if mensagem_retorno.tool_calls:
        # Pega a primeira ferramenta que a IA pediu para chamar
        tool_call = mensagem_retorno.tool_calls[0]
        nome_da_funcao = tool_call.function.name
        
        # Executa a função Python real passando o dataframe filtrado
        funcao_python = FUNCOES_DISPONIVEIS.get(nome_da_funcao)
        if funcao_python:
            import json
            argumentos_ia = json.loads(tool_call.function.arguments)
            
            # Executa a função passando o dataframe e os argumentos extraídos
            resultado_calculo = funcao_python(df_atual, **argumentos_ia)
            
            # Adiciona o pedido da IA e o nosso resultado no histórico da conversa
            mensagens.append(mensagem_retorno)
            mensagens.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "name": nome_da_funcao,
                "content": str(resultado_calculo)
            })
            
            # Segunda chamada: A IA lê o número que devolvemos e escreve a frase final
            resposta_final = client.chat.completions.create(
                model=MODELO,
                messages=mensagens,
                max_tokens=1000
            )
            return resposta_final.choices[0].message.content
            
    # Se a IA achar que não precisa de ferramenta (ex: um simples "olá")
    return mensagem_retorno.content