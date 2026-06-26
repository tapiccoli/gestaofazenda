import streamlit as st
from datetime import date
from database import inicializar_banco, executar, df
from utils import formatar_datas_df, moeda_br, numero_br

inicializar_banco()
st.title('💰 Financeiro')

centros = df('SELECT nome FROM centros_custo WHERE ativo = 1 ORDER BY nome')['nome'].tolist()

with st.form('novo_lancamento'):
    st.subheader('Novo lançamento')
    c1, c2, c3 = st.columns(3)
    data = c1.date_input('Data', value=date.today(), format='DD/MM/YYYY')
    tipo = c2.selectbox('Tipo', ['Entrada', 'Saída'])
    status = c3.selectbox('Status', ['Pendente', 'Pago/Recebido', 'Cancelado'])
    descricao = st.text_input('Descrição / histórico')
    c4, c5, c6 = st.columns(3)
    categoria = c4.text_input('Categoria')
    centro = c5.selectbox('Centro de custo', centros if centros else [''])
    valor = c6.number_input('Valor R$', min_value=0.0, step=100.0)
    vencimento = st.date_input('Vencimento', value=date.today(), format='DD/MM/YYYY')
    observacoes = st.text_area('Observações')
    salvar = st.form_submit_button('Salvar lançamento')
    if salvar and descricao and valor > 0:
        executar('''INSERT INTO financeiro (data,tipo,descricao,categoria,centro_custo,valor,vencimento,status,observacoes)
                   VALUES (?,?,?,?,?,?,?,?,?)''',
                (data.isoformat(), tipo, descricao, categoria, centro, valor, vencimento.isoformat(), status, observacoes))
        st.success('Lançamento salvo.')
        st.rerun()

st.subheader('Lançamentos')
st.dataframe(formatar_datas_df(df('SELECT * FROM financeiro ORDER BY data DESC, id DESC')), use_container_width=True)
