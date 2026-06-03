# scripts/01_descarga_limpieza.py
import pandas as pd
import os
from dotenv import load_dotenv

load_dotenv()

CSV_CRUDO = 'data/imss_crudo.csv'
CSV_LIMPIO = 'data/imss_asegurados_limpio.csv'

ENTIDADES = {
    1:'Aguascalientes', 2:'Baja California', 3:'Baja California Sur',
    4:'Campeche', 5:'Coahuila', 6:'Colima', 7:'Chiapas', 8:'Chihuahua',
    9:'Ciudad De Mexico', 10:'Durango', 11:'Guanajuato', 12:'Guerrero',
    13:'Hidalgo', 14:'Jalisco', 15:'Estado De Mexico', 16:'Michoacan',
    17:'Morelos', 18:'Nayarit', 19:'Nuevo Leon', 20:'Oaxaca',
    21:'Puebla', 22:'Queretaro', 23:'Quintana Roo', 24:'San Luis Potosi',
    25:'Sinaloa', 26:'Sonora', 27:'Tabasco', 28:'Tamaulipas',
    29:'Tlaxcala', 30:'Veracruz', 31:'Yucatan', 32:'Zacatecas'
}

SEXOS = {1:'Hombre', 2:'Mujer', 3:'No binario'}

def explorar_dataset(path):
    df = pd.read_csv(path, encoding='utf-8', nrows=5)
    print(f'Columnas: {list(df.columns)}')
    print(df.head(3).to_string())
    df_full = pd.read_csv(path, encoding='utf-8')
    print(f'Forma: {df_full.shape[0]:,} filas x {df_full.shape[1]} columnas')
    return df_full

def limpiar_dataset(df):
    print(f'Iniciando limpieza de {len(df):,} registros...')
    df = df.rename(columns={
        'PERIODO': 'periodo',
        'CVE_ENT': 'entidad',
        'SEXO': 'sexo',
        'SECTOR': 'sector_1',
        'SUBSECTOR': 'sector_2',
        'ACTIVIDAD': 'sector_4',
        'TOTAL': 'total_asegurados',
        'PERMANENTES_URBANOS': 'permanentes_urbanos',
        'PERMANENTES_DEL_CAMPO': 'permanentes_campo',
        'EVENTUALES_URBANOS': 'eventuales_urbanos',
        'EVENTUALES_DEL_CAMPO': 'eventuales_campo',
        'MASA_SALARIAL_TOTAL': 'masa_salarial_total',
    })
    antes = len(df)
    df = df.dropna(subset=['periodo','entidad','sexo','total_asegurados'])
    print(f'Filas eliminadas por nulos: {antes - len(df)}')
    df['entidad'] = df['entidad'].astype(int).map(ENTIDADES)
    df['sexo'] = df['sexo'].astype(int).map(SEXOS)
    df['periodo'] = pd.to_datetime(df['periodo'], format='%Y-%m')
    df['anio'] = df['periodo'].dt.year
    df['mes'] = df['periodo'].dt.month
    cols_int = ['total_asegurados','permanentes_urbanos',
                'permanentes_campo','eventuales_urbanos','eventuales_campo']
    for col in cols_int:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce').fillna(0).astype(int)
    df = df[df['total_asegurados'] > 0]
    norte = ['Baja California','Baja California Sur','Sonora','Chihuahua',
             'Coahuila','Nuevo Leon','Tamaulipas','Sinaloa','Durango']
    centro = ['Jalisco','Guanajuato','Michoacan','Queretaro','Aguascalientes',
              'Colima','Nayarit','San Luis Potosi','Zacatecas','Hidalgo',
              'Ciudad De Mexico','Estado De Mexico','Morelos','Tlaxcala','Puebla']
    df['region'] = df['entidad'].apply(
        lambda x: 'Norte' if x in norte
        else ('Centro' if x in centro else 'Sur-Sureste')
    )
    print(f'Registros tras limpieza: {len(df):,}')
    print(f'Entidades unicas: {df["entidad"].nunique()}')
    print(f'Anos disponibles: {df["anio"].min()} - {df["anio"].max()}')
    print(f'Regiones: {df["region"].value_counts().to_dict()}')
    return df

if __name__ == '__main__':
    print('Explorando dataset...')
    df = explorar_dataset(CSV_CRUDO)
    df_limpio = limpiar_dataset(df)
    df_limpio.to_csv(CSV_LIMPIO, index=False, encoding='utf-8')
    print(f'Dataset limpio guardado en: {CSV_LIMPIO}')
    print('Limpieza completada.')
