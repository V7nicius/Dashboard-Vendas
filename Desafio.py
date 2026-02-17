
import pandas as pd
import streamlit as st
import numpy as np
import plotly.express as px

def formatacao_moeda(valor):
   from babel.numbers import format_currency
   
   return format_currency(valor, "BRL", locale= "pt_BR")

# Já tem um Df salvo no sistema:
df_vendas =pd.read_csv("vendas_techstore.csv")


# Fazendo algumas mudanças:
# 1) Transformando a coluna datas para datetime e normalizando as datas:
df_vendas["Data_Venda"] = pd.to_datetime(
    df_vendas["Data_Venda"],
    format= "mixed",
    errors= "coerce"
)
df_vendas["Data_Venda"] = df_vendas["Data_Venda"].dt.normalize() # para zerar as horas, minutos e segundos

# 2) Criando uma coluna mês:

df_copia_vendas = df_vendas.copy() # Ordenando por data de forma crescente!

df_copia_vendas["Mês"] = df_copia_vendas["Data_Venda"].dt.month_name()
df_copia_vendas["N_mes"] = df_copia_vendas["Data_Venda"].dt.month
# df_copia_vendas["N_mes"] = df_copia_vendas["N_mes"].astype(str)

df_copia_vendas = df_copia_vendas.sort_values(by="N_mes", ascending= True)

# # 2) Criando uma coluna de faturamento:
df_copia_vendas["Faturamento_Total"] = ((df_copia_vendas["Quantidade"] * df_copia_vendas["Preco_Unitario"] ) * (1 - df_copia_vendas["Desconto_Aplicado"]))


# 3) Agrupando valores para ter algumas métricas importantes:

# Métricas Gerais:
st.title("Relatório de Vendas Techstore 📊")

filais = st.sidebar.multiselect(
   label = "Digite a filial que você deseja filtrar:",
   options= df_copia_vendas["Filial"].unique(),
   default= ["Salvador"]
)

mes = st.sidebar.multiselect(
    label= "Escolha o mês que deseja filtrar:",
    options= df_copia_vendas["Mês"].unique(),
    default= df_copia_vendas["Mês"].unique()
)

produtos = st.sidebar.multiselect(
    label= "Escolha o produto que deseja filtrar",
    options= df_copia_vendas["Produto"].unique(),
    default= "Teclado Mecânico"
)

df = df_copia_vendas.loc[(df_copia_vendas["Filial"].isin(filais)) & (df_copia_vendas["Mês"].isin(mes)) & (df_copia_vendas["Produto"].isin(produtos))]


# Métricas:
col1, col2, col3 = st.columns(3)

# Métrica 1:
with col1:
    metrica_1 = sum(df["Faturamento_Total"])

    st.metric(
        label= "Faturamento:",
        value= f"{formatacao_moeda(metrica_1)}"
    )

# Métrica 2:
with col2:
    metrica_2 = sum(df["Quantidade"])

    st.metric(
    label= "Quantidade vendida:",
    value= f"{metrica_2}"
    )

# Métrica 3:
with col3:
    try:
        metrica_3 = round((metrica_1 / metrica_2), 2)
        st.metric(
            label="Ticket Médio",
            value= f"{formatacao_moeda(metrica_3)}")
    except:
        st.warning("Por favor, selecione um produto!")


# Análise mais detalhada:
with st.expander("Deseja ter uma análise mais detalhada?"):
    st.dataframe(df, hide_index=True)

# Graficos:
graf1, graf2 = st.columns(2)

# Gráfico 1:
with graf1:
    grafico_1 = px.pie(
        df,
        names= "Produto",
        values= "Quantidade", 
        hole= 0.4,
        title= "Qtde Vendida por Produto",
        color= "Produto" ,
    )

    grafico_1.update_layout(showlegend=False)
    st.plotly_chart(grafico_1)

# Gráfico 2:
agrupado = df.groupby(["Vendedor", "Produto"])["Quantidade"].sum().reset_index()

with graf2:
    grafico_2 = px.bar(
        agrupado,
        x= "Vendedor",
        y= "Quantidade",
        color= "Produto",
        title= "Qtde. vendida por funcionários"
    )
    grafico_2.update_layout(showlegend=False)
    st.plotly_chart(grafico_2)


# Abas de visualização: ter uma noção detalhada para cada coisa!
Aba1, Aba2 = st.tabs(["Evolução Mensal", "Funcionários"])


# Aba 1:
with Aba1:
    escolha_Aba_1 = st.selectbox(
    label= "Escolha o mês que deseja filtrar",
    options= df_copia_vendas["Mês"].unique()
    )

    relatorio_mensal = df_copia_vendas.groupby(["N_mes", "Mês"])[["Quantidade", "Faturamento_Total"]].sum().reset_index().sort_values(by="Faturamento_Total", ascending= False)
    
    x = relatorio_mensal[relatorio_mensal["Mês"] == escolha_Aba_1]

    with st.expander("Deseja uma análise mais detalhada?"):

        st.header("Análise geral do Faturamento e Qtde. Vendida")

        st.dataframe(
        relatorio_mensal, 
        hide_index= True
    )

    st.warning(f"No mês de {escolha_Aba_1} tivemos uma quantidade vendida de {x.iloc[0,2]} produtos e um faturamento de {formatacao_moeda(x.iloc[0,3])}")


    produtos_Aba_1 = st.selectbox(
        label= "Escolha o produto que deseja filtrar:",
        options= df_copia_vendas["Produto"].unique()
    )

    relatorio_mensal_produto = df_copia_vendas.groupby(["N_mes", "Mês", "Produto"])["Faturamento_Total"].sum().reset_index()
    filtro_1 = relatorio_mensal_produto.loc[relatorio_mensal_produto["Produto"] == produtos_Aba_1]


    st.header("Variação do Faturamento do Produto ao Longo do Ano")
    grafico_Aba1 = px.line(
        filtro_1,
        x = "Mês",
        y= "Faturamento_Total"
        
    )
    st.plotly_chart(grafico_Aba1)


# Aba2:
with Aba2:
    relatorio_funcionario = df_copia_vendas.groupby("Vendedor")[["Quantidade", "Faturamento_Total"]].sum().reset_index().sort_values(by= "Faturamento_Total", ascending=False)
    relatorio_funcionario["Faturamento_Total"] = relatorio_funcionario["Faturamento_Total"].apply(formatacao_moeda)

    st.header("Relatório de Vendas por Funcionário:")
    st.dataframe(
        relatorio_funcionario,
        hide_index= True
    )

    funcionario = df.groupby(["Vendedor", "Produto"])["Faturamento_Total"].sum().reset_index()
    filtragem_aba_2 = funcionario.loc[funcionario["Produto"].isin(produtos)]

    grafico_Aba2 = px.bar(
        filtragem_aba_2,
        x= "Vendedor",
        y= "Faturamento_Total",
        color= "Produto",
        text_auto=True

    )
    grafico_Aba2.update_layout(showlegend=False)

    st.header("Composição do Faturamento do Funcionário:")
    st.plotly_chart(grafico_Aba2)


# python -m streamlit run "Abas_teste/Desafio.py"
































# # Quantidade vendida por vendedor em cada estado!
# tabela_1 = pd.crosstab(
#      index= df_copia_vendas["Filial"],
#      columns= df_copia_vendas["Vendedor"],
#      values= df_copia_vendas["Quantidade"],
#      aggfunc= "sum",
#      margins=True,
#      margins_name='Total'
#  ) 


# # Quantidade vendida e faturamento por produto!
# tabela_2 = df_copia_vendas.groupby("Produto").agg(
# Quantidade_Vendida = ("Quantidade", sum),
# Faturamento = ("Faturamento_Total", sum)
# ).reset_index()  


# #Fauramento por produto e por unidade!
# tabela_3 = pd.crosstab(
#      index= df_copia_vendas["Produto"],
#      columns= df_copia_vendas["Filial"],
#      values= df_copia_vendas["Faturamento_com_desconto"],
#      aggfunc= "sum", 
#      margins= True,
#      margins_name= "Total"
#  ) 














