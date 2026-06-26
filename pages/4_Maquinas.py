import streamlit as st
from datetime import date
from database import inicializar_banco, executar, df
from utils import formatar_datas_df, moeda_br, numero_br

inicializar_banco()
st.title('⚙️ Máquinas e Manutenções')

tab1, tab2 = st.tabs(['Máquinas', 'Manutenções'])
with tab1:
    with st.form('maq'):
        nome = st.text_input('Nome da máquina')
        c1,c2,c3,c4 = st.columns(4)
        tipo = c1.text_input('Tipo')
        modelo = c2.text_input('Marca/modelo')
        ano = c3.number_input('Ano', min_value=1950, max_value=2100, value=2026)
        horimetro = c4.number_input('Horímetro atual', min_value=0.0, step=1.0)
        status = st.selectbox('Status', ['Ativa','Em manutenção','Inativa','Vendida'])
        obs = st.text_area('Observações')
        if st.form_submit_button('Salvar máquina') and nome:
            executar('INSERT OR REPLACE INTO maquinas (id,nome,tipo,marca_modelo,ano,horimetro_atual,status,observacoes) VALUES ((SELECT id FROM maquinas WHERE nome=?),?,?,?,?,?,?,?)',
                     (nome,nome,tipo,modelo,ano,horimetro,status,obs))
            st.success('Máquina salva.')
            st.rerun()
    st.dataframe(formatar_datas_df(df('SELECT * FROM maquinas ORDER BY nome')), use_container_width=True)

with tab2:
    maquinas = df('SELECT nome FROM maquinas ORDER BY nome')['nome'].tolist()
    with st.form('manut'):
        c1,c2,c3 = st.columns(3)
        data = c1.date_input('Data', value=date.today(), format='DD/MM/YYYY')
        maquina = c2.selectbox('Máquina', maquinas if maquinas else [''])
        tipo = c3.selectbox('Tipo', ['Preventiva','Corretiva','Troca de óleo','Pneus','Filtros','Outro'])
        horimetro = st.number_input('Horímetro', min_value=0.0, step=1.0)
        descricao = st.text_area('Descrição')
        custo = st.number_input('Custo R$', min_value=0.0, step=100.0)
        prox = st.date_input('Próxima manutenção', value=date.today(), format='DD/MM/YYYY')
        status = st.selectbox('Status', ['Realizada','Pendente','Cancelada'])
        if st.form_submit_button('Salvar manutenção') and maquina:
            executar('INSERT INTO manutencoes (data,maquina,tipo,horimetro,descricao,custo,proxima_manutencao,status) VALUES (?,?,?,?,?,?,?,?)',
                     (data.isoformat(),maquina,tipo,horimetro,descricao,custo,prox.isoformat(),status))
            st.success('Manutenção salva.')
            st.rerun()
    st.dataframe(formatar_datas_df(df('SELECT * FROM manutencoes ORDER BY data DESC')), use_container_width=True)
