import streamlit as st
from datetime import date
from database import inicializar_banco, executar, df
from utils import formatar_datas_df, moeda_br, numero_br

inicializar_banco()
st.title('🌾 Arroz')

tab1, tab2, tab3, tab4 = st.tabs(['Talhões', 'Safras', 'Operações', 'Colheitas'])

with tab1:
    with st.form('talhao'):
        nome = st.text_input('Nome do talhão')
        c1, c2, c3 = st.columns(3)
        area = c1.number_input('Área ha', min_value=0.0, step=1.0)
        solo = c2.text_input('Tipo de solo')
        irrigacao = c3.text_input('Sistema de irrigação')
        obs = st.text_area('Observações')
        if st.form_submit_button('Salvar talhão') and nome and area > 0:
            executar('INSERT OR REPLACE INTO talhoes (id,nome,area_ha,tipo_solo,sistema_irrigacao,observacoes) VALUES ((SELECT id FROM talhoes WHERE nome=?),?,?,?,?,?)',
                     (nome,nome,area,solo,irrigacao,obs))
            st.success('Talhão salvo.')
            st.rerun()
    st.dataframe(formatar_datas_df(df('SELECT * FROM talhoes ORDER BY nome')), use_container_width=True)

with tab2:
    with st.form('safra'):
        nome = st.text_input('Safra', placeholder='Ex: Safra 2026/2027')
        c1, c2, c3 = st.columns(3)
        inicio = c1.date_input('Início', value=date.today(), format='DD/MM/YYYY')
        fim = c2.date_input('Fim previsto', value=date.today(), format='DD/MM/YYYY')
        status = c3.selectbox('Status', ['Planejada','Em andamento','Finalizada'])
        if st.form_submit_button('Salvar safra') and nome:
            executar('INSERT OR REPLACE INTO safras (id,nome,inicio,fim,status) VALUES ((SELECT id FROM safras WHERE nome=?),?,?,?,?)',
                     (nome,nome,inicio.isoformat(),fim.isoformat(),status))
            st.success('Safra salva.')
            st.rerun()
    st.dataframe(formatar_datas_df(df('SELECT * FROM safras ORDER BY nome DESC')), use_container_width=True)

with tab3:
    safras = df('SELECT nome FROM safras ORDER BY nome DESC')['nome'].tolist()
    talhoes = df('SELECT nome FROM talhoes ORDER BY nome')['nome'].tolist()
    maquinas = df('SELECT nome FROM maquinas ORDER BY nome')['nome'].tolist()
    with st.form('op_arroz'):
        c1, c2, c3, c4 = st.columns(4)
        data = c1.date_input('Data', value=date.today(), format='DD/MM/YYYY', key='op_data')
        safra = c2.selectbox('Safra', safras if safras else [''])
        talhao = c3.selectbox('Talhão', talhoes if talhoes else [''])
        operacao = c4.selectbox('Operação', ['Preparo de solo','Plantio','Adubação','Herbicida','Inseticida','Fungicida','Irrigação','Colheita','Outro'])
        produto = st.text_input('Cultivar/produto')
        c5, c6, c7 = st.columns(3)
        qtd = c5.number_input('Quantidade', min_value=0.0, step=1.0)
        unidade = c6.text_input('Unidade', placeholder='kg, L, sc, ha')
        custo = c7.number_input('Custo total R$', min_value=0.0, step=100.0)
        operador = st.text_input('Operador')
        maquina = st.selectbox('Máquina', maquinas if maquinas else [''])
        obs = st.text_area('Observações', key='op_obs')
        if st.form_submit_button('Salvar operação') and safra and talhao:
            executar('INSERT INTO operacoes_arroz (data,safra,talhao,operacao,cultivar_produto,quantidade,unidade,custo_total,operador,maquina,observacoes) VALUES (?,?,?,?,?,?,?,?,?,?,?)',
                     (data.isoformat(),safra,talhao,operacao,produto,qtd,unidade,custo,operador,maquina,obs))
            st.success('Operação salva.')
            st.rerun()
    st.dataframe(formatar_datas_df(df('SELECT * FROM operacoes_arroz ORDER BY data DESC')), use_container_width=True)

with tab4:
    safras = df('SELECT nome FROM safras ORDER BY nome DESC')['nome'].tolist()
    talhoes = df('SELECT nome FROM talhoes ORDER BY nome')['nome'].tolist()
    with st.form('colheita'):
        c1, c2, c3 = st.columns(3)
        data = c1.date_input('Data', value=date.today(), format='DD/MM/YYYY', key='col_data')
        safra = c2.selectbox('Safra', safras if safras else [''], key='col_safra')
        talhao = c3.selectbox('Talhão', talhoes if talhoes else [''], key='col_talhao')
        c4, c5, c6, c7 = st.columns(4)
        area = c4.number_input('Área colhida ha', min_value=0.0, step=1.0)
        sacas = c5.number_input('Sacas', min_value=0.0, step=10.0)
        umidade = c6.number_input('Umidade %', min_value=0.0, step=0.1)
        preco = c7.number_input('Preço médio R$/saca', min_value=0.0, step=1.0)
        destino = st.text_input('Destino/armazém/cliente')
        obs = st.text_area('Observações', key='col_obs')
        if st.form_submit_button('Salvar colheita') and safra and talhao:
            executar('INSERT INTO colheitas_arroz (data,safra,talhao,area_colhida_ha,sacas,umidade,preco_medio,destino,observacoes) VALUES (?,?,?,?,?,?,?,?,?)',
                     (data.isoformat(),safra,talhao,area,sacas,umidade,preco,destino,obs))
            st.success('Colheita salva.')
            st.rerun()
    st.dataframe(formatar_datas_df(df('SELECT *, CASE WHEN area_colhida_ha > 0 THEN sacas/area_colhida_ha ELSE 0 END AS sacas_por_ha FROM colheitas_arroz ORDER BY data DESC')), use_container_width=True)
