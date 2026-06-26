import streamlit as st
from datetime import date
from database import inicializar_banco, executar, df
from utils import formatar_datas_df, moeda_br, numero_br

inicializar_banco()
st.title('🐄 Rebanho por lotes')

tab1, tab2, tab3, tab4, tab5 = st.tabs(['Lotes', 'Movimentações', 'Sanidade', 'Pesagens', 'Reprodução'])

with tab1:
    with st.form('lote'):
        st.subheader('Cadastrar/atualizar lote')
        c1, c2, c3 = st.columns(3)
        nome = c1.text_input('Nome do lote')
        categoria = c2.selectbox('Categoria', ['Vacas', 'Novilhas', 'Terneiros', 'Bois', 'Touros', 'Misto'])
        finalidade = c3.selectbox('Finalidade', ['Cria', 'Recria', 'Engorda', 'Descarte', 'Misto'])
        c4, c5, c6 = st.columns(3)
        potreiro = c4.text_input('Potreiro')
        raca = c5.text_input('Raça predominante')
        quantidade = c6.number_input('Quantidade de cabeças', min_value=0, step=1)
        c7, c8 = st.columns(2)
        peso = c7.number_input('Peso médio kg', min_value=0.0, step=1.0)
        valor = c8.number_input('Valor médio/cabeça R$', min_value=0.0, step=100.0)
        obs = st.text_area('Observações')
        if st.form_submit_button('Salvar lote') and nome:
            executar('''INSERT OR REPLACE INTO lotes_rebanho
                (id,nome,categoria,finalidade,potreiro,raca_predominante,quantidade,peso_medio,valor_medio_cabeca,data_atualizacao,observacoes)
                VALUES ((SELECT id FROM lotes_rebanho WHERE nome=?),?,?,?,?,?,?,?,?,?,?)''',
                (nome,nome,categoria,finalidade,potreiro,raca,quantidade,peso,valor,date.today().isoformat(),obs))
            st.success('Lote salvo.')
            st.rerun()
    st.dataframe(formatar_datas_df(df('SELECT *, quantidade * valor_medio_cabeca AS valor_total FROM lotes_rebanho ORDER BY nome')), use_container_width=True)

with tab2:
    lotes = df('SELECT nome FROM lotes_rebanho ORDER BY nome')['nome'].tolist()
    with st.form('mov'):
        c1, c2, c3 = st.columns(3)
        data = c1.date_input('Data', value=date.today(), format='DD/MM/YYYY', key='data_mov')
        lote = c2.selectbox('Lote', lotes if lotes else [''])
        tipo = c3.selectbox('Tipo', ['Nascimento', 'Compra', 'Venda', 'Morte', 'Transferência', 'Mudança de categoria', 'Ajuste'])
        quantidade = st.number_input('Quantidade', min_value=1, step=1)
        valor_total = st.number_input('Valor total R$', min_value=0.0, step=100.0)
        destino = st.text_input('Destino/origem')
        obs = st.text_area('Observações', key='obs_mov')
        if st.form_submit_button('Salvar movimentação') and lote:
            executar('INSERT INTO movimentacoes_rebanho (data,lote,tipo,quantidade,valor_total,destino_origem,observacoes) VALUES (?,?,?,?,?,?,?)',
                     (data.isoformat(), lote, tipo, quantidade, valor_total, destino, obs))
            st.success('Movimentação salva.')
            st.rerun()
    st.dataframe(formatar_datas_df(df('SELECT * FROM movimentacoes_rebanho ORDER BY data DESC')), use_container_width=True)

with tab3:
    lotes = df('SELECT nome FROM lotes_rebanho ORDER BY nome')['nome'].tolist()
    with st.form('sanidade'):
        c1, c2, c3 = st.columns(3)
        data = c1.date_input('Data', value=date.today(), format='DD/MM/YYYY', key='data_san')
        lote = c2.selectbox('Lote', lotes if lotes else [''], key='lote_san')
        procedimento = c3.selectbox('Procedimento', ['Vacina', 'Vermífugo', 'Tratamento', 'Exame', 'Outro'])
        produto = st.text_input('Produto')
        cabecas = st.number_input('Cabeças tratadas', min_value=0, step=1)
        custo = st.number_input('Custo total R$', min_value=0.0, step=50.0)
        proxima = st.date_input('Próxima data', value=date.today(), format='DD/MM/YYYY')
        responsavel = st.text_input('Responsável')
        obs = st.text_area('Observações', key='obs_san')
        if st.form_submit_button('Salvar sanidade') and lote:
            executar('INSERT INTO sanidade_rebanho (data,lote,procedimento,produto,quantidade_cabecas,custo_total,proxima_data,responsavel,observacoes) VALUES (?,?,?,?,?,?,?,?,?)',
                     (data.isoformat(), lote, procedimento, produto, cabecas, custo, proxima.isoformat(), responsavel, obs))
            st.success('Registro salvo.')
            st.rerun()
    st.dataframe(formatar_datas_df(df('SELECT * FROM sanidade_rebanho ORDER BY data DESC')), use_container_width=True)

with tab4:
    lotes = df('SELECT nome FROM lotes_rebanho ORDER BY nome')['nome'].tolist()
    with st.form('pesagem'):
        c1, c2 = st.columns(2)
        data = c1.date_input('Data', value=date.today(), format='DD/MM/YYYY', key='data_pes')
        lote = c2.selectbox('Lote', lotes if lotes else [''], key='lote_pes')
        qtd = st.number_input('Quantidade pesada', min_value=0, step=1)
        peso = st.number_input('Peso médio kg', min_value=0.0, step=1.0, key='peso_pes')
        obs = st.text_area('Observações', key='obs_pes')
        if st.form_submit_button('Salvar pesagem') and lote:
            executar('INSERT INTO pesagens_rebanho (data,lote,quantidade_pesada,peso_medio,observacoes) VALUES (?,?,?,?,?)',
                     (data.isoformat(), lote, qtd, peso, obs))
            executar('UPDATE lotes_rebanho SET peso_medio=?, data_atualizacao=? WHERE nome=?', (peso, data.isoformat(), lote))
            st.success('Pesagem salva.')
            st.rerun()
    st.dataframe(formatar_datas_df(df('SELECT * FROM pesagens_rebanho ORDER BY data DESC')), use_container_width=True)

with tab5:
    lotes = df('SELECT nome FROM lotes_rebanho ORDER BY nome')['nome'].tolist()
    with st.form('reproducao'):
        c1, c2, c3 = st.columns(3)
        data = c1.date_input('Data', value=date.today(), format='DD/MM/YYYY', key='data_rep')
        lote = c2.selectbox('Lote', lotes if lotes else [''], key='lote_rep')
        tipo = c3.selectbox('Tipo', ['Estação de monta', 'IATF', 'IA', 'Diagnóstico de prenhez', 'Partos', 'Desmame', 'Outro'])
        c4, c5, c6, c7 = st.columns(4)
        expostas = c4.number_input('Matrizes expostas', min_value=0, step=1)
        prenhes = c5.number_input('Matrizes prenhes', min_value=0, step=1)
        nascimentos = c6.number_input('Nascimentos', min_value=0, step=1)
        perdas = c7.number_input('Perdas', min_value=0, step=1)
        protocolo = st.text_input('Touro/protocolo')
        custo = st.number_input('Custo total R$', min_value=0.0, step=100.0)
        obs = st.text_area('Observações', key='obs_rep')
        if st.form_submit_button('Salvar reprodução') and lote:
            executar('''INSERT INTO reproducao_rebanho
                (data,lote,tipo,matrizes_expostas,matrizes_prenhes,nascimentos,perdas,touro_ou_protocolo,custo_total,observacoes)
                VALUES (?,?,?,?,?,?,?,?,?,?)''',
                (data.isoformat(), lote, tipo, expostas, prenhes, nascimentos, perdas, protocolo, custo, obs))
            st.success('Registro reprodutivo salvo.')
            st.rerun()
    st.dataframe(formatar_datas_df(df('SELECT *, CASE WHEN matrizes_expostas > 0 THEN ROUND((matrizes_prenhes * 100.0) / matrizes_expostas, 2) ELSE 0 END AS taxa_prenhez_percentual FROM reproducao_rebanho ORDER BY data DESC')), use_container_width=True)
