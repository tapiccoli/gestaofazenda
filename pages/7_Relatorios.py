import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date, timedelta
from database import inicializar_banco, df
from utils import formatar_datas_df, moeda_br, numero_br, intervalo_periodo

inicializar_banco()
st.title('📊 Relatórios')
st.caption('Relatórios diários, semanais, mensais e personalizados para financeiro, rebanho, reprodução, arroz, máquinas e estoque.')

# -------------------- filtros gerais --------------------
with st.sidebar:
    st.header('Filtros do relatório')
    tipo_periodo = st.selectbox('Período', ['Hoje', 'Últimos 7 dias', 'Últimos 30 dias', 'Este mês', 'Este ano', 'Personalizado'])
    if tipo_periodo == 'Personalizado':
        data_ini = st.date_input('Data inicial', value=date.today().replace(day=1), format='DD/MM/YYYY')
        data_fim = st.date_input('Data final', value=date.today(), format='DD/MM/YYYY')
    else:
        data_ini, data_fim = intervalo_periodo(tipo_periodo)
    st.write(f'**De:** {data_ini.strftime("%d/%m/%Y")}')
    st.write(f'**Até:** {data_fim.strftime("%d/%m/%Y")}')

ini = data_ini.isoformat()
fim = data_fim.isoformat()


def filtrar_data(tabela, coluna='data'):
    return df(f"SELECT * FROM {tabela} WHERE {coluna} BETWEEN ? AND ? ORDER BY {coluna} DESC", (ini, fim))


def baixar_csv(nome, dados):
    if dados is not None and not dados.empty:
        st.download_button(
            '⬇️ Baixar CSV',
            data=dados.to_csv(index=False, sep=';').encode('utf-8-sig'),
            file_name=f'{nome}_{data_ini.strftime("%d-%m-%Y")}_a_{data_fim.strftime("%d-%m-%Y")}.csv',
            mime='text/csv'
        )

# -------------------- bases --------------------
financeiro = filtrar_data('financeiro')
mov_rebanho = filtrar_data('movimentacoes_rebanho')
sanidade = filtrar_data('sanidade_rebanho')
pesagens = filtrar_data('pesagens_rebanho')
reproducao = filtrar_data('reproducao_rebanho')
op_arroz = filtrar_data('operacoes_arroz')
colheitas = filtrar_data('colheitas_arroz')
manutencoes = filtrar_data('manutencoes')
est_mov = filtrar_data('estoque_movimentacoes')
lotes = df('SELECT * FROM lotes_rebanho ORDER BY nome')
itens = df('SELECT * FROM estoque_itens ORDER BY grupo, nome')
maquinas = df('SELECT * FROM maquinas ORDER BY nome')

# -------------------- resumo executivo --------------------
st.subheader('Resumo do período')
entradas = financeiro.loc[financeiro['tipo'].eq('Entrada'), 'valor'].sum() if not financeiro.empty else 0
saidas = financeiro.loc[financeiro['tipo'].eq('Saída'), 'valor'].sum() if not financeiro.empty else 0
saldo = entradas - saidas
cabecas = lotes['quantidade'].sum() if not lotes.empty else 0
valor_rebanho = (lotes['quantidade'] * lotes['valor_medio_cabeca']).sum() if not lotes.empty else 0
sacas = colheitas['sacas'].sum() if not colheitas.empty else 0
custo_arroz = op_arroz['custo_total'].sum() if not op_arroz.empty else 0
custo_sanidade = sanidade['custo_total'].sum() if not sanidade.empty else 0
custo_manut = manutencoes['custo'].sum() if not manutencoes.empty else 0

c1, c2, c3, c4 = st.columns(4)
c1.metric('Entradas', moeda_br(entradas))
c2.metric('Saídas', moeda_br(saidas))
c3.metric('Resultado', moeda_br(saldo))
c4.metric('Cabeças atuais', int(cabecas))

c5, c6, c7, c8 = st.columns(4)
c5.metric('Valor estimado rebanho', moeda_br(valor_rebanho))
c6.metric('Sacas colhidas', numero_br(sacas, 0))
c7.metric('Custo arroz no período', moeda_br(custo_arroz))
c8.metric('Custo máquinas/manutenção', moeda_br(custo_manut))

st.divider()

tabs = st.tabs([
    'Financeiro', 'Rebanho', 'Reprodução', 'Sanidade', 'Arroz', 'Máquinas', 'Estoque', 'Resumo geral'
])

with tabs[0]:
    st.subheader('Relatório financeiro')
    if financeiro.empty:
        st.info('Sem lançamentos financeiros no período selecionado.')
    else:
        col1, col2 = st.columns(2)
        resumo_tipo = financeiro.groupby('tipo')['valor'].sum().reset_index()
        col1.plotly_chart(px.pie(resumo_tipo, names='tipo', values='valor', title='Entradas x Saídas'), use_container_width=True)
        resumo_cc = financeiro.groupby(['centro_custo', 'tipo'], dropna=False)['valor'].sum().reset_index()
        col2.plotly_chart(px.bar(resumo_cc, x='centro_custo', y='valor', color='tipo', barmode='group', title='Por centro de custo'), use_container_width=True)
        st.markdown('**Lançamentos do período**')
        st.dataframe(formatar_datas_df(financeiro), use_container_width=True)
        baixar_csv('relatorio_financeiro', formatar_datas_df(financeiro))

with tabs[1]:
    st.subheader('Relatório de rebanho')
    if lotes.empty:
        st.info('Sem lotes de rebanho cadastrados.')
    else:
        col1, col2 = st.columns(2)
        por_categoria = lotes.groupby('categoria')['quantidade'].sum().reset_index()
        col1.plotly_chart(px.pie(por_categoria, names='categoria', values='quantidade', title='Cabeças por categoria'), use_container_width=True)
        por_potreiro = lotes.groupby('potreiro', dropna=False)['quantidade'].sum().reset_index()
        col2.plotly_chart(px.bar(por_potreiro, x='potreiro', y='quantidade', title='Cabeças por potreiro'), use_container_width=True)
        st.markdown('**Lotes atuais**')
        lotes_rel = lotes.copy()
        lotes_rel['valor_total'] = lotes_rel['quantidade'] * lotes_rel['valor_medio_cabeca']
        st.dataframe(formatar_datas_df(lotes_rel), use_container_width=True)
        baixar_csv('relatorio_rebanho_lotes', formatar_datas_df(lotes_rel))

    st.markdown('**Movimentações no período**')
    if mov_rebanho.empty:
        st.info('Sem movimentações no período.')
    else:
        resumo_mov = mov_rebanho.groupby('tipo')['quantidade'].sum().reset_index()
        st.plotly_chart(px.bar(resumo_mov, x='tipo', y='quantidade', title='Movimentações por tipo'), use_container_width=True)
        st.dataframe(formatar_datas_df(mov_rebanho), use_container_width=True)
        baixar_csv('relatorio_rebanho_movimentacoes', formatar_datas_df(mov_rebanho))

with tabs[2]:
    st.subheader('Relatório reprodutivo')
    if reproducao.empty:
        st.info('Sem registros reprodutivos no período.')
    else:
        total_expostas = reproducao['matrizes_expostas'].sum()
        total_prenhes = reproducao['matrizes_prenhes'].sum()
        taxa = (total_prenhes / total_expostas * 100) if total_expostas else 0
        nascimentos = reproducao['nascimentos'].sum()
        perdas = reproducao['perdas'].sum()
        a,b,c,d = st.columns(4)
        a.metric('Matrizes expostas', int(total_expostas))
        b.metric('Matrizes prenhes', int(total_prenhes))
        c.metric('Taxa prenhez', f'{numero_br(taxa, 2)}%')
        d.metric('Nascimentos', int(nascimentos))
        resumo_lote = reproducao.groupby('lote')[['matrizes_expostas','matrizes_prenhes','nascimentos','perdas','custo_total']].sum().reset_index()
        resumo_lote['taxa_prenhez_%'] = resumo_lote.apply(lambda x: (x['matrizes_prenhes'] / x['matrizes_expostas'] * 100) if x['matrizes_expostas'] else 0, axis=1)
        st.plotly_chart(px.bar(resumo_lote, x='lote', y=['matrizes_expostas','matrizes_prenhes','nascimentos'], barmode='group', title='Reprodução por lote'), use_container_width=True)
        st.dataframe(formatar_datas_df(reproducao), use_container_width=True)
        baixar_csv('relatorio_reprodutivo', formatar_datas_df(reproducao))

with tabs[3]:
    st.subheader('Relatório sanitário')
    if sanidade.empty:
        st.info('Sem registros sanitários no período.')
    else:
        a,b,c = st.columns(3)
        a.metric('Procedimentos', len(sanidade))
        b.metric('Cabeças tratadas', int(sanidade['quantidade_cabecas'].sum()))
        c.metric('Custo sanitário', moeda_br(custo_sanidade))
        resumo_proc = sanidade.groupby('procedimento')['custo_total'].sum().reset_index()
        st.plotly_chart(px.bar(resumo_proc, x='procedimento', y='custo_total', title='Custo por procedimento'), use_container_width=True)
        st.dataframe(formatar_datas_df(sanidade), use_container_width=True)
        baixar_csv('relatorio_sanidade', formatar_datas_df(sanidade))

with tabs[4]:
    st.subheader('Relatório do arroz')
    col1, col2 = st.columns(2)
    if not op_arroz.empty:
        resumo_oper = op_arroz.groupby('operacao')['custo_total'].sum().reset_index()
        col1.plotly_chart(px.bar(resumo_oper, x='operacao', y='custo_total', title='Custos por operação'), use_container_width=True)
    else:
        col1.info('Sem operações no período.')
    if not colheitas.empty:
        colheita_talhao = colheitas.groupby('talhao')[['area_colhida_ha','sacas']].sum().reset_index()
        colheita_talhao['sacas_por_ha'] = colheita_talhao.apply(lambda x: x['sacas'] / x['area_colhida_ha'] if x['area_colhida_ha'] else 0, axis=1)
        col2.plotly_chart(px.bar(colheita_talhao, x='talhao', y='sacas_por_ha', title='Produtividade sc/ha'), use_container_width=True)
    else:
        col2.info('Sem colheitas no período.')
    st.markdown('**Operações**')
    st.dataframe(formatar_datas_df(op_arroz), use_container_width=True)
    baixar_csv('relatorio_arroz_operacoes', formatar_datas_df(op_arroz))
    st.markdown('**Colheitas**')
    st.dataframe(formatar_datas_df(colheitas), use_container_width=True)
    baixar_csv('relatorio_arroz_colheitas', formatar_datas_df(colheitas))

with tabs[5]:
    st.subheader('Relatório de máquinas')
    a,b,c = st.columns(3)
    a.metric('Máquinas cadastradas', len(maquinas))
    b.metric('Manutenções no período', len(manutencoes))
    c.metric('Custo manutenção', moeda_br(custo_manut))
    if not manutencoes.empty:
        resumo_maq = manutencoes.groupby('maquina')['custo'].sum().reset_index()
        st.plotly_chart(px.bar(resumo_maq, x='maquina', y='custo', title='Custo de manutenção por máquina'), use_container_width=True)
    st.markdown('**Manutenções**')
    st.dataframe(formatar_datas_df(manutencoes), use_container_width=True)
    baixar_csv('relatorio_maquinas_manutencoes', formatar_datas_df(manutencoes))

with tabs[6]:
    st.subheader('Relatório de estoque')
    baixo = itens[itens['quantidade_atual'] <= itens['estoque_minimo']] if not itens.empty else pd.DataFrame()
    a,b,c = st.columns(3)
    a.metric('Itens cadastrados', len(itens))
    b.metric('Itens abaixo do mínimo', len(baixo))
    c.metric('Movimentações no período', len(est_mov))
    if not itens.empty:
        estoque_grupo = itens.groupby('grupo')['quantidade_atual'].sum().reset_index()
        st.plotly_chart(px.bar(estoque_grupo, x='grupo', y='quantidade_atual', title='Estoque atual por grupo'), use_container_width=True)
    st.markdown('**Itens em estoque**')
    st.dataframe(formatar_datas_df(itens), use_container_width=True)
    baixar_csv('relatorio_estoque_itens', formatar_datas_df(itens))
    st.markdown('**Movimentações**')
    st.dataframe(formatar_datas_df(est_mov), use_container_width=True)
    baixar_csv('relatorio_estoque_movimentacoes', formatar_datas_df(est_mov))

with tabs[7]:
    st.subheader('Resumo geral consolidado')
    resumo = pd.DataFrame([
        {'Indicador': 'Entradas financeiras', 'Valor': moeda_br(entradas)},
        {'Indicador': 'Saídas financeiras', 'Valor': moeda_br(saidas)},
        {'Indicador': 'Resultado financeiro', 'Valor': moeda_br(saldo)},
        {'Indicador': 'Cabeças no rebanho', 'Valor': int(cabecas)},
        {'Indicador': 'Valor estimado do rebanho', 'Valor': moeda_br(valor_rebanho)},
        {'Indicador': 'Custo sanitário', 'Valor': moeda_br(custo_sanidade)},
        {'Indicador': 'Sacas de arroz colhidas', 'Valor': numero_br(sacas, 0)},
        {'Indicador': 'Custo operacional arroz', 'Valor': moeda_br(custo_arroz)},
        {'Indicador': 'Custo manutenção máquinas', 'Valor': moeda_br(custo_manut)},
        {'Indicador': 'Movimentações de estoque', 'Valor': len(est_mov)},
    ])
    st.dataframe(resumo, use_container_width=True, hide_index=True)
    baixar_csv('relatorio_resumo_geral', resumo)
