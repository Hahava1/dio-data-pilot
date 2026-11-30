import pandas as pd

def calcular_receita_total(df: pd.DataFrame) -> float:
    """Calcula a receita total gerada apenas por pedidos com status concluido."""
    df_concluido = df[df['status'] == 'concluido']
    return float(df_concluido['receita'].sum())

def calcular_total_pedidos(df: pd.DataFrame) -> int:
    """Calcula a quantidade total de pedidos unicos com status concluido."""
    df_concluido = df[df['status'] == 'concluido']
    return int(df_concluido['pedido_id'].nunique())

def calcular_ticket_medio(df: pd.DataFrame) -> float:
    """Calcula o ticket medio (receita total dividida pelo numero de pedidos) dos pedidos concluidos."""
    receita = calcular_receita_total(df)
    pedidos = calcular_total_pedidos(df)
    return float(receita / pedidos) if pedidos > 0 else 0.0

def calcular_clientes_unicos(df: pd.DataFrame) -> int:
    """Calcula o numero de clientes unicos que realizaram pedidos concluidos."""
    df_concluido = df[df['status'] == 'concluido']
    return int(df_concluido['cliente_id'].nunique())

def calcular_taxa_cancelamento(df: pd.DataFrame) -> float:
    """Calcula a taxa de cancelamento em porcentagem (pedidos cancelados sobre o total de pedidos)."""
    total_pedidos = df['pedido_id'].nunique()
    if total_pedidos == 0:
        return 0.0
    pedidos_cancelados = df[df['status'] == 'cancelado']['pedido_id'].nunique()
    return float((pedidos_cancelados / total_pedidos) * 100)

def calcular_receita_por_categoria(df: pd.DataFrame, categoria: str) -> float:
    """Calcula a receita total de uma categoria específica (apenas pedidos concluídos)."""
    df_concluido = df[df['status'] == 'concluido']
    df_filtrado = df_concluido[df_concluido['categoria'].str.lower() == categoria.lower()]
    return float(df_filtrado['receita'].sum())