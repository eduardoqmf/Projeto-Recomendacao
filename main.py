import pandas as pd
import streamlit as st
from mlxtend.frequent_patterns import apriori, association_rules
from mlxtend.preprocessing import TransactionEncoder
from typing import Tuple, List, Any, Dict

st.set_page_config(
    page_title="Mineração de Regras de Recomendação",
    layout="wide",
    page_icon="🛒"
)

st.title("🛒 Mineração de Regras de Recomendação para Loja Física")
st.markdown("`Requisito Técnico: Market Basket Analysis + Algoritmo Apriori + Métricas Estatísticas Cruzadas`")
st.markdown("---")

# --- SIDEBAR: PARÂMETROS DE MINERAÇÃO ---
with st.sidebar:
    st.header("📁 Carga e Configurações")
    uploaded_file: Any = st.file_uploader("Escolha o arquivo de Transações (CSV):", type=['csv'])
    
    st.markdown("---")
    st.subheader("🎛️ Hiperparâmetros do Apriori")
    suporte_minimo: float = float(st.number_input("Suporte Mínimo (Popularidade):", 0.0001, 1.0, 0.01, 0.005, format="%.4f"))
    confianca_minima: float = float(st.number_input("Confiança Mínima (Força da Regra):", 0.0001, 1.0, 0.2, 0.05))
    lift_minimo: float = float(st.number_input("Lift Mínimo (Fator de Impulso):", 0.0001, 10.0, 1.0, 0.1))
    tamanho_minimo: int = int(st.number_input("Tamanho Mínimo do Antecedente:", 1, 10, 1, 1))
    
    processar: bool = st.button("Minerar Regras", type="primary")


# --- FUNÇÃO COM CACHE PARA PROCESSAR OS DADOS (Performance) ---
@st.cache_data
def executar_mineracao(file_contents: List[bytes], sup: float, conf: float) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Executa o pipeline de Market Basket Analysis utilizando o algoritmo Apriori.

    Consome linhas em formato binário de texto, decodifica para delimitadores de strings,
    aplica transformação One-Hot Encoding via TransactionEncoder para criar uma matriz
    esparsa booleana e extrai os itemsets frequentes e suas respectivas regras de associação.

    Args:
        file_contents (List[bytes]): Linhas de dados brutas extraídas do arquivo carregado.
        sup (float): Threshold estatístico de suporte mínimo (popularidade global do itemset).
        conf (float): Threshold estatístico de confiança mínima (probabilidade condicional).

    Returns:
        Tuple[pd.DataFrame, pd.DataFrame]: Contém o DataFrame binário de transações estruturadas
                                            e o DataFrame contendo as regras de associação calculadas.
    """
    # Processando as linhas do arquivo de forma limpa
    transactions: List[List[str]] = [line.decode("utf-8").strip().split(',') for line in file_contents]
    
    # Codificação binária (One-Hot Encoding das compras)
    te = TransactionEncoder()
    te_ary: Any = te.fit(transactions).transform(transactions)
    df_fardado = pd.DataFrame(te_ary, columns=te.columns_)
    
    # Execução do algoritmo Apriori para extrair conjuntos frequentes
    frequent_itemsets: pd.DataFrame = apriori(df_fardado, min_support=sup, use_colnames=True)
    
    if frequent_itemsets.empty:
        return df_fardado, pd.DataFrame()
        
    # Geração das Regras de Associação fundamentadas em Confiança
    regras_brutas: pd.DataFrame = association_rules(frequent_itemsets, metric='confidence', min_threshold=conf)
    return df_fardado, regras_brutas


# --- FLUXO PRINCIPAL DO APP ---
if uploaded_file is not None:
    # Captura dos bytes voláteis do arquivo para passagem limpa via cache
    file_bytes: List[bytes] = uploaded_file.getvalue().splitlines()
    df_transacoes, regras = executar_mineracao(file_bytes, suporte_minimo, confianca_minima)
    
    if processar or not regras.empty:
        if not regras.empty:
            # Aplicação defensiva de filtros secundários na visão de tela (Lift e Tamanho)
            regras_filtradas: pd.DataFrame = regras[
                (regras['lift'] >= lift_minimo) &
                (regras['antecedents'].apply(lambda x: len(x) >= tamanho_minimo))
            ].copy()
            
            if not regras_filtradas.empty:
                # --- LIMPEZA DOS DADOS PARA VISÃO DE NEGÓCIO ---
                # Conversão estrutural de tipos frozenset para strings limpas legíveis
                regras_filtradas['Se comprar (Antecedente)'] = regras_filtradas['antecedents'].apply(lambda x: ', '.join(list(x)))
                regras_filtradas['Também leva (Consequente)'] = regras_filtradas['consequents'].apply(lambda x: ', '.join(list(x)))
                
                # --- FILTRO DE BUSCA DINÂMICO ---
                st.subheader("🔍 Filtrar Regras por Produto Específico")
                produto_busca: str = st.text_input("Digite o nome de um produto para focar a estratégia (Deixe vazio para ver tudo):").strip().lower()
                
                if produto_busca:
                    regras_filtradas = regras_filtradas[
                        regras_filtradas['Se comprar (Antecedente)'].str.lower().str.contains(produto_busca) |
                        regras_filtradas['Também leva (Consequente)'].str.lower().str.contains(produto_busca)
                    ]

                # --- SEÇÃO DE MÉTRICAS (Cards de Impacto) ---
                st.markdown("---")
                col_m1, col_m2, col_m3, col_m4 = st.columns(4)
                with col_m1:
                    st.metric("Regras Ativas", f"{len(regras_filtradas)}")
                with col_m2:
                    st.metric("Suporte Médio", f"{regras_filtradas['support'].mean() * 100:.2f}%")
                with col_m3:
                    st.metric("Confiança Média", f"{regras_filtradas['confidence'].mean() * 100:.2f}%")
                with col_m4:
                    st.metric("Lift Médio", f"{regras_filtradas['lift'].mean():.2f}")

                st.markdown("---")

                # --- ORGANIZAÇÃO EM ABAS LARGAS ---
                tab_regras, tab_matriz = st.tabs(["📋 Regras de Negócio Encontradas", "🧮 Matriz de Transações Brutas"])
                
                with tab_regras:
                    # Seleção de features focadas na experiência do usuário final corporativo
                    df_exibicao: pd.DataFrame = regras_filtradas[[
                        'Se comprar (Antecedente)', 
                        'Também leva (Consequente)', 
                        'support', 'confidence', 'lift'
                    ]].rename(columns={
                        'support': 'Suporte (Popularidade)',
                        'confidence': 'Confiança (Assertividade)',
                        'lift': 'Lift (Fator de Impulso)'
                    })
                    
                    # Ordenação descendente orientada a regras com maior fator de surpresa/impulso
                    df_exibicao = df_exibicao.sort_values(by='Lift (Fator de Impulso)', ascending=False)
                    
                    st.dataframe(
                        df_exibicao.style.format({
                            'Suporte (Popularidade)': '{:.2%}',
                            'Confiança (Assertividade)': '{:.2%}',
                            'Lift (Fator de Impulso)': '{:.2f}'
                        }), 
                        use_container_width=True,
                        hide_index=True
                    )
                    
                    # Conversão em stream de texto de forma volátil para download seguro
                    csv_data: str = df_exibicao.to_csv(index=False)
                    st.download_button(
                        label="📥 Exportar Regras para o Time de Trade Marketing (CSV)",
                        data=csv_data,
                        file_name="regras_estrategia_loja.csv",
                        mime='text/csv',
                        use_container_width=True
                    )
                    
                with tab_matriz:
                    st.caption("Abaixo está a representação de matriz binária esparsa (One-Hot Encoded) gerada do histórico:")
                    st.dataframe(df_transacoes.head(100), use_container_width=True)
            else:
                st.warning("Nenhuma regra sobreviveu aos filtros secundários de Lift ou Tamanho Mínimo.")
        else:
            st.error("Nenhum padrão frequente foi detectado. Tente diminuir o valor do 'Suporte Mínimo' na barra lateral.")
else:
    st.info("Aguardando o upload do histórico de transações em formato CSV para gerar os insights de gôndola.")
