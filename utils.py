from datetime import date, datetime, timedelta
import pandas as pd


def data_br(valor):
    if valor in (None, ""):
        return ""
    try:
        return pd.to_datetime(valor).strftime("%d/%m/%Y")
    except Exception:
        return str(valor)


def data_iso(valor):
    if isinstance(valor, (date, datetime)):
        return valor.isoformat()[:10]
    if not valor:
        return None
    try:
        return pd.to_datetime(valor, dayfirst=True).date().isoformat()
    except Exception:
        return str(valor)


def moeda_br(valor):
    try:
        return f"R$ {float(valor):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except Exception:
        return "R$ 0,00"


def numero_br(valor, casas=2):
    try:
        return f"{float(valor):,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    except Exception:
        return "0"


def formatar_datas_df(df: pd.DataFrame) -> pd.DataFrame:
    if df is None or df.empty:
        return df
    novo = df.copy()
    for col in novo.columns:
        col_lower = str(col).lower()
        if col_lower == "data" or "data" in col_lower or col_lower in ["inicio", "fim", "vencimento", "pagamento_recebimento", "proxima_manutencao"]:
            novo[col] = novo[col].apply(data_br)
    return novo


def intervalo_periodo(tipo_periodo: str):
    hoje = date.today()
    if tipo_periodo == "Hoje":
        return hoje, hoje
    if tipo_periodo == "Últimos 7 dias":
        return hoje - timedelta(days=6), hoje
    if tipo_periodo == "Últimos 30 dias":
        return hoje - timedelta(days=29), hoje
    if tipo_periodo == "Este mês":
        return hoje.replace(day=1), hoje
    if tipo_periodo == "Este ano":
        return hoje.replace(month=1, day=1), hoje
    return hoje - timedelta(days=29), hoje
