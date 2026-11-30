import streamlit as st
import pandas as pd
import plotly.express as px
import os

# Importa as funções que você acabou de criar
from metrics import (
    calcular_receita_total,
    calcular_total_pedidos,
    calcular_ticket_medio
)

from llm_agent import perguntar_aos_dados

# Configuração inicial da página
st.set_page_config(page_title="Data Pilot", page_icon="📊", layout="wide")

# Cache para não recarregar o CSV a cada clique no filtro
@st.cache_data
def carregar_dados():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    caminho_arquivo = os.path.join(base_dir, '..', 'data', 'sales_clean.csv')
    
    df = pd.read_csv(caminho_arquivo, sep=';', decimal=',')
    df['data'] = pd.to_datetime(df['data'])
    return df

df = carregar_dados()

# -- BARRA LATERAL: Filtros --
st.sidebar.title("Navegação")
categorias = ["Todas"] + list(df['categoria'].unique())
filtro_categoria = st.sidebar.selectbox("Selecione a Categoria", categorias)

# Aplica o filtro no dataframe
if filtro_categoria != "Todas":
    df_filtrado = df[df['categoria'] == filtro_categoria]
else:
    df_filtrado = df

# -- ÁREA PRINCIPAL: Painel --
st.title("📊 Data Pilot")
st.markdown("Painel de Vendas e Assistente de IA")

# 1. Cards de Métricas
st.subheader("Visão Geral")
col1, col2, col3 = st.columns(3)

receita = calcular_receita_total(df_filtrado)
pedidos = calcular_total_pedidos(df_filtrado)
ticket = calcular_ticket_medio(df_filtrado)

col1.metric("Receita Total", f"R$ {receita:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
col2.metric("Total de Pedidos", pedidos)
col3.metric("Ticket Médio", f"R$ {ticket:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))

# 2. Gráfico de Receita Mensal
st.subheader("Desempenho Mensal")
df_concluido = df_filtrado[df_filtrado['status'] == 'concluido'].copy()

if not df_concluido.empty:
    # Cria uma coluna com o formato Ano-Mês para agrupar
    df_concluido['mes_ano'] = df_concluido['data'].dt.strftime('%Y-%m')
    df_agrupado = df_concluido.groupby('mes_ano', as_index=False)['receita'].sum()
    
    fig = px.bar(
        df_agrupado, 
        x='mes_ano', 
        y='receita', 
        text_auto='.2s',
        labels={'mes_ano': 'Mês', 'receita': 'Receita (R$)'},
        color_discrete_sequence=['#1f77b4']
    )
    # Ajusta o visual do gráfico para o modo escuro/claro do Streamlit
    fig.update_layout(xaxis_type='category', margin=dict(l=0, r=0, t=30, b=0))
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("Nenhuma venda concluída encontrada para este filtro.")

# -- ÁREA DO CHAT--
st.divider()
st.subheader("💬 Converse com seus Dados")

pergunta = st.chat_input("Pergunte algo sobre os dados (ex: Qual o nosso ticket médio?)")

if pergunta:
    # Mostra a pergunta do usuário na tela
    with st.chat_message("user"):
        st.write(pergunta)
        
    # Processa e mostra a resposta do agente
    with st.chat_message("assistant"):
        with st.spinner("Consultando os dados..."):
            # Passamos o df_filtrado para que a IA respeite o filtro lateral do painel!
            resposta = perguntar_aos_dados(pergunta, df_filtrado)
            st.write(resposta)