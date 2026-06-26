import streamlit as st
from datetime import date
from database import inicializar_banco, executar, df
from utils import formatar_datas_df, moeda_br, numero_br

inicializar_banco()
st.title('📦 Estoque')

tab1, tab2 = st.tabs(['Itens', 'Movimentações'])
with tab1:
    with st.form('item'):
        nome = st.text_input('Item')
        c1,c2,c3,c4 = st.columns(4)
        grupo = c1.selectbox('Grupo', ['Diesel','Lubrificante','Defensivo','Adubo','Semente','Medicamento','Sal/Ração','Peça','Outro'])
        unidade = c2.text_input('Unidade', value='un')
        qtd = c3.number_input('Quantidade atual', min_value=0.0, step=1.0)
        minimo = c4.number_input('Estoque mínimo', min_value=0.0, step=1.0)
        obs = st.text_area('Observações')
        if st.form_submit_button('Salvar item') and nome:
            executar('INSERT OR REPLACE INTO estoque_itens (id,nome,grupo,unidade,quantidade_atual,estoque_minimo,observacoes) VALUES ((SELECT id FROM estoque_itens WHERE nome=?),?,?,?,?,?,?)',
                     (nome,nome,grupo,unidade,qtd,minimo,obs))
            st.success('Item salvo.')
            st.rerun()
    st.dataframe(formatar_datas_df(df('SELECT *, CASE WHEN quantidade_atual <= estoque_minimo THEN "Comprar" ELSE "OK" END AS alerta FROM estoque_itens ORDER BY grupo, nome')), use_container_width=True)

with tab2:
    itens = df('SELECT nome FROM estoque_itens ORDER BY nome')['nome'].tolist()
    with st.form('mov_estoque'):
        c1,c2,c3 = st.columns(3)
        data = c1.date_input('Data', value=date.today(), format='DD/MM/YYYY')
        item = c2.selectbox('Item', itens if itens else [''])
        tipo = c3.selectbox('Tipo', ['Entrada','Saída','Ajuste'])
        qtd = st.number_input('Quantidade', min_value=0.0, step=1.0)
        custo = st.number_input('Custo total R$', min_value=0.0, step=100.0)
        destino = st.text_input('Destino/origem')
        obs = st.text_area('Observações')
        if st.form_submit_button('Salvar movimentação') and item and qtd > 0:
            executar('INSERT INTO estoque_movimentacoes (data,item,tipo,quantidade,custo_total,destino_origem,observacoes) VALUES (?,?,?,?,?,?,?)',
                     (data.isoformat(),item,tipo,qtd,custo,destino,obs))
            if tipo == 'Entrada':
                executar('UPDATE estoque_itens SET quantidade_atual = quantidade_atual + ? WHERE nome=?', (qtd,item))
            elif tipo == 'Saída':
                executar('UPDATE estoque_itens SET quantidade_atual = quantidade_atual - ? WHERE nome=?', (qtd,item))
            else:
                executar('UPDATE estoque_itens SET quantidade_atual = ? WHERE nome=?', (qtd,item))
            st.success('Movimentação salva.')
            st.rerun()
    st.dataframe(formatar_datas_df(df('SELECT * FROM estoque_movimentacoes ORDER BY data DESC')), use_container_width=True)
