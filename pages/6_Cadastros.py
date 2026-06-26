import streamlit as st
from database import inicializar_banco, executar, df
from utils import formatar_datas_df, moeda_br, numero_br

inicializar_banco()
st.title('📋 Cadastros Gerais')

tab1, tab2, tab3 = st.tabs(['Centros de custo','Clientes','Fornecedores'])

with tab1:
    with st.form('cc'):
        nome = st.text_input('Nome')
        tipo = st.selectbox('Tipo', ['Operacional','Administrativo','Financeiro'])
        if st.form_submit_button('Salvar') and nome:
            executar('INSERT OR IGNORE INTO centros_custo (nome,tipo) VALUES (?,?)', (nome,tipo))
            st.success('Centro de custo salvo.')
            st.rerun()
    st.dataframe(formatar_datas_df(df('SELECT * FROM centros_custo ORDER BY nome')), use_container_width=True)

for tabela, tab in [('clientes', tab2), ('fornecedores', tab3)]:
    with tab:
        with st.form(tabela):
            nome = st.text_input('Nome', key=f'{tabela}_nome')
            c1,c2,c3 = st.columns(3)
            telefone = c1.text_input('Telefone', key=f'{tabela}_tel')
            email = c2.text_input('E-mail', key=f'{tabela}_email')
            documento = c3.text_input('Documento', key=f'{tabela}_doc')
            obs = st.text_area('Observações', key=f'{tabela}_obs')
            if st.form_submit_button('Salvar') and nome:
                executar(f'INSERT INTO {tabela} (nome,telefone,email,documento,observacoes) VALUES (?,?,?,?,?)', (nome,telefone,email,documento,obs))
                st.success('Cadastro salvo.')
                st.rerun()
        st.dataframe(formatar_datas_df(df(f'SELECT * FROM {tabela} ORDER BY nome')), use_container_width=True)
