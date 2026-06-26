import streamlit as st
import pandas as pd
import plotly.express as px
from database import inicializar_banco, df
from utils import formatar_datas_df, moeda_br, numero_br

st.set_page_config(page_title='Gestão Fazenda', page_icon='🌾', layout='wide')
inicializar_banco()

st.title('🌾 Gestão da Fazenda')
st.caption('Sistema online para pecuária por rebanho/lotes, arroz, financeiro, máquinas e estoque.')

financeiro = df('SELECT * FROM financeiro')
rebanho = df('SELECT * FROM lotes_rebanho')
colheitas = df('SELECT * FROM colheitas_arroz')
maquinas = df('SELECT * FROM maquinas')

entradas = financeiro.loc[financeiro['tipo'].eq('Entrada'), 'valor'].sum() if not financeiro.empty else 0
saidas = financeiro.loc[financeiro['tipo'].eq('Saída'), 'valor'].sum() if not financeiro.empty else 0
saldo = entradas - saidas
cabecas = rebanho['quantidade'].sum() if not rebanho.empty else 0
valor_rebanho = (rebanho['quantidade'] * rebanho['valor_medio_cabeca']).sum() if not rebanho.empty else 0
sacas = colheitas['sacas'].sum() if not colheitas.empty else 0

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric('Saldo financeiro', moeda_br(saldo))
c2.metric('Entradas', moeda_br(entradas))
c3.metric('Saídas', moeda_br(saidas))
c4.metric('Cabeças no rebanho', int(cabecas))
c5.metric('Sacas arroz colhidas', numero_br(sacas, 0))

st.divider()

col_a, col_b = st.columns(2)
with col_a:
    st.subheader('Financeiro por centro de custo')
    if not financeiro.empty:
        resumo = financeiro.groupby(['centro_custo','tipo'], dropna=False)['valor'].sum().reset_index()
        fig = px.bar(resumo, x='centro_custo', y='valor', color='tipo', barmode='group')
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info('Sem lançamentos financeiros ainda.')

with col_b:
    st.subheader('Rebanho por categoria')
    if not rebanho.empty:
        resumo = rebanho.groupby('categoria')['quantidade'].sum().reset_index()
        fig = px.pie(resumo, names='categoria', values='quantidade')
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info('Sem lotes de rebanho cadastrados ainda.')

st.subheader('Alertas rápidos')
pendentes = financeiro[financeiro['status'].eq('Pendente')] if not financeiro.empty else pd.DataFrame()
st.write(f'Contas pendentes: **{len(pendentes)}**')
st.write(f'Máquinas cadastradas: **{len(maquinas)}**')
st.write(f'Valor estimado do rebanho: **{moeda_br(valor_rebanho)}**')
