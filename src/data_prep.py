import pandas as pd
import os

def prepare_data():
    # Resolve os caminhos absolutos garantindo que aponte para a pasta 'data'
    # independente de onde o terminal for executado.
    base_dir = os.path.dirname(os.path.abspath(__file__))
    input_path = os.path.join(base_dir, '..', 'data', 'sales.csv')
    output_path = os.path.join(base_dir, '..', 'data', 'sales_clean.csv')
    
    print("Iniciando a limpeza de dados...")
    
    # 1. Carrega o arquivo bruto (separador padrão do CSV é a vírgula)
    df = pd.read_csv(input_path, encoding='utf-8')
    linhas_iniciais = len(df)
    
    # 2. Remove duplicados
    df = df.drop_duplicates()
    
    # 3. Converte a coluna 'data' para datetime
    df['data'] = pd.to_datetime(df['data'])
    
    # 4. Padroniza a coluna 'status' (tudo minúsculo e sem espaços sobrando)
    df['status'] = df['status'].str.lower().str.strip()
    
    # 5. Cria a coluna 'receita' (quantidade x preco_unitario)
    df['receita'] = df['quantidade'] * df['preco_unitario']
    
    # 6. Salva no formato exigido (separador ';' e decimal ',')
    # index=False evita que o pandas crie uma coluna inútil com o número das linhas
    df.to_csv(output_path, sep=';', decimal=',', index=False, encoding='utf-8')
    
    linhas_finais = len(df)
    print(f"Limpeza concluída! Arquivo salvo em: {output_path}")
    print(f"Linhas antes: {linhas_iniciais} | Linhas depois: {linhas_finais}")

if __name__ == "__main__":
    prepare_data()