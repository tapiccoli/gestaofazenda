# Gestão Fazenda - Streamlit

Sistema MVP para gestão online de propriedade rural com pecuária por rebanho/lotes e lavoura de arroz.

## Como rodar

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Módulos

- Dashboard geral
- Financeiro
- Rebanho por lotes
- Arroz: talhões, safras, operações e colheitas
- Máquinas e manutenções
- Estoque
- Cadastros gerais

## Próximas evoluções recomendadas

- Login e perfis de acesso
- Upload de notas, comprovantes, fotos e documentos
- Relatórios PDF
- Backup automático
- Migração de SQLite para PostgreSQL
- Deploy em servidor online
- Integração com clima, cotação de arroz e cotação do boi

## Atualização desta versão

- Datas padronizadas visualmente em DD/MM/AAAA nos formulários e nas tabelas.
- Novo módulo **Relatórios** com filtros por Hoje, Últimos 7 dias, Últimos 30 dias, Este mês, Este ano e Personalizado.
- Relatórios adicionados:
  - Financeiro
  - Rebanho por lotes
  - Movimentações do rebanho
  - Reprodução do rebanho
  - Sanidade
  - Arroz
  - Máquinas e manutenções
  - Estoque
  - Resumo geral consolidado
- Novo controle de **Reprodução** dentro do módulo Rebanho.
- Exportação dos relatórios em CSV.
