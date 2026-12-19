import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash import Dash, Input, Output, dcc, html

# 1. Leitura do arquivo CSV
df = pd.read_csv('ecommerce_estatistica.csv')

# Remove a coluna de índice exportada, se existir
if 'Unnamed: 0' in df.columns:
    df = df.drop(columns=['Unnamed: 0'])

# Opções para o filtro de Gênero
generos_disponiveis = sorted(df['Gênero'].dropna().unique().tolist())

# 2. Inicialização da aplicação Dash
app = Dash(__name__)
app.title = 'Dashboard Estatístico - E-commerce'

# Layout da aplicação
app.layout = html.Div(
    style={'fontFamily': 'Arial, sans-serif', 'margin': '20px', 'backgroundColor': '#f9f9f9', 'padding': '20px'},
    children=[
        html.H1(
            'Análise Estatística de E-commerce',
            style={'textAlign': 'center', 'color': '#2c3e50'}
        ),
        html.P(
            'Visualização interativa dos gráficos exploratórios gerados a partir do dataset ecommerce_estatistica.csv.',
            style={'textAlign': 'center', 'color': '#555'}
        ),

        # Filtro interativo
        html.Div(
            style={'width': '40%', 'margin': '20px auto'},
            children=[
                html.Label('Filtrar por Gênero:', style={'fontWeight': 'bold'}),
                dcc.Dropdown(
                    id='filtro-genero',
                    options=[{'label': 'Todos', 'value': 'Todos'}] +
                            [{'label': g, 'value': g} for g in generos_disponiveis],
                    value='Todos',
                    clearable=False
                )
            ]
        ),

        # Linha 1: Histograma e Dispersão
        html.Div(
            style={'display': 'flex', 'flexWrap': 'wrap', 'gap': '20px'},
            children=[
                html.Div(dcc.Graph(id='grafico-histograma'), style={'flex': '1', 'minWidth': '450px'}),
                html.Div(dcc.Graph(id='grafico-dispersao'), style={'flex': '1', 'minWidth': '450px'}),
            ]
        ),

        # Linha 2: Mapa de Calor e Regressão
        html.Div(
            style={'display': 'flex', 'flexWrap': 'wrap', 'gap': '20px', 'marginTop': '20px'},
            children=[
                html.Div(dcc.Graph(id='grafico-heatmap'), style={'flex': '1', 'minWidth': '450px'}),
                html.Div(dcc.Graph(id='grafico-regressao'), style={'flex': '1', 'minWidth': '450px'}),
            ]
        ),

        # Linha 3: Barras e Pizza
        html.Div(
            style={'display': 'flex', 'flexWrap': 'wrap', 'gap': '20px', 'marginTop': '20px'},
            children=[
                html.Div(dcc.Graph(id='grafico-barras'), style={'flex': '1', 'minWidth': '450px'}),
                html.Div(dcc.Graph(id='grafico-pizza'), style={'flex': '1', 'minWidth': '450px'}),
            ]
        ),

        # Linha 4: Densidade (Violino)
        html.Div(
            style={'marginTop': '20px'},
            children=[
                dcc.Graph(id='grafico-densidade')
            ]
        )
    ]
)


@app.callback(
    Output('grafico-histograma', 'figure'),
    Output('grafico-dispersao', 'figure'),
    Output('grafico-heatmap', 'figure'),
    Output('grafico-regressao', 'figure'),
    Output('grafico-barras', 'figure'),
    Output('grafico-pizza', 'figure'),
    Output('grafico-densidade', 'figure'),
    Input('filtro-genero', 'value')
)
def atualizar_graficos(genero_selecionado):
    df_filtrado = df if genero_selecionado == 'Todos' else df[df['Gênero'] == genero_selecionado]

    # 1. Histograma: Distribuição das Notas
    fig_hist = px.histogram(
        df_filtrado,
        x='Nota',
        nbins=15,
        title='Distribuição das Notas dos Produtos',
        labels={'Nota': 'Nota', 'count': 'Frequência'},
        color_discrete_sequence=['#3498db']
    )

    # 2. Gráfico de Dispersão: Preço vs. Nota
    fig_disp = px.scatter(
        df_filtrado,
        x='Preço',
        y='Nota',
        size='N_Avaliações',
        color='Desconto',
        hover_name='Título',
        title='Relação entre Preço, Nota e Desconto',
        labels={'Preço': 'Preço (R$)', 'Nota': 'Nota', 'Desconto': 'Desconto (%)'}
    )

    # 3. Mapa de Calor: Correlação entre variáveis numéricas
    colunas_corr = ['Nota', 'N_Avaliações', 'Desconto', 'Preço', 'Qtd_Vendidos_Cod']
    corr = df_filtrado[colunas_corr].corr()
    fig_heat = px.imshow(
        corr,
        text_auto='.2f',
        color_continuous_scale='RdBu_r',
        zmin=-1,
        zmax=1,
        title='Mapa de Calor de Correlação'
    )

    # 4. Gráfico de Regressão: Desconto vs. Preço
    fig_reg = px.scatter(
        df_filtrado,
        x='Preço',
        y='Desconto',
        hover_name='Título',
        title='Regressão Linear: Preço vs. Desconto (%)',
        labels={'Preço': 'Preço (R$)', 'Desconto': 'Desconto (%)'},
        color_discrete_sequence=['#2ecc71']
    )
    if len(df_filtrado) >= 2 and df_filtrado['Preço'].nunique() > 1:
        coef_angular, coef_linear = np.polyfit(df_filtrado['Preço'], df_filtrado['Desconto'], 1)
        x_linha = np.linspace(df_filtrado['Preço'].min(), df_filtrado['Preço'].max(), 100)
        y_linha = coef_angular * x_linha + coef_linear
        fig_reg.add_trace(
            go.Scatter(
                x=x_linha,
                y=y_linha,
                mode='lines',
                name='Tendência Linear',
                line=dict(color='#e74c3c', width=2)
            )
        )

    # 5. Gráfico de Barras: Top 10 Marcas com mais produtos
    top_marcas = df_filtrado['Marca'].value_counts().head(10).reset_index()
    top_marcas.columns = ['Marca', 'Quantidade']
    fig_bar = px.bar(
        top_marcas,
        x='Marca',
        y='Quantidade',
        title='Top 10 Marcas com Mais Produtos',
        color='Quantidade',
        color_continuous_scale='Viridis'
    )

    # 6. Gráfico de Pizza: Distribuição por Temporada
    temp_counts = df_filtrado['Temporada'].value_counts().reset_index()
    temp_counts.columns = ['Temporada', 'Quantidade']
    fig_pizza = px.pie(
        temp_counts,
        names='Temporada',
        values='Quantidade',
        title='Distribuição de Produtos por Temporada',
        hole=0.3
    )

    # 7. Gráfico de Densidade (Violino): Distribuição de Preços por Faixa de Vendas
    fig_dens = px.violin(
        df_filtrado,
        x='Qtd_Vendidos',
        y='Preço',
        box=True,
        points='all',
        title='Densidade de Preços por Faixa de Quantidade Vendida',
        labels={'Qtd_Vendidos': 'Quantidade Vendida', 'Preço': 'Preço (R$)'},
        color_discrete_sequence=['#9b59b6']
    )

    return fig_hist, fig_disp, fig_heat, fig_reg, fig_bar, fig_pizza, fig_dens


if __name__ == '__main__':
    app.run(debug=True)