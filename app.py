import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from dash import Dash, Input, Output, dcc, html

# 1. Carregamento e limpeza básica dos dados
df = pd.read_csv('ecommerce_estatistica.csv')

if 'Unnamed: 0' in df.columns:
    df = df.drop(columns=['Unnamed: 0'])

generos_disponiveis = sorted(df['Gênero'].dropna().unique().tolist())
temporadas_disponiveis = sorted(df['Temporada'].dropna().unique().tolist())

# 2. Inicialização do app Dash
app = Dash(__name__)
app.title = 'Dashboard Estatístico | E-commerce'


def aplicar_estilo_grafico(fig):
    """Padroniza margens, fundo e fontes dos gráficos Plotly."""
    fig.update_layout(
        template='plotly_white',
        margin=dict(l=30, r=20, t=50, b=30),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(family='Segoe UI, Arial, sans-serif', color='#1e293b', size=12),
        title_font=dict(size=15, color='#0f172a')
    )
    return fig


# 3. Layout da interface
app.layout = html.Div(
    className='container',
    children=[
        # Cabeçalho
        html.Header(
            className='header',
            children=[
                html.H1('Análise Estatística de E-commerce'),
                html.P('Painel exploratório de preços, avaliações, descontos e volume de vendas.')
            ]
        ),

        # Barra de Filtros
        html.Section(
            className='filters-bar',
            children=[
                html.Div(
                    className='filter-item',
                    children=[
                        html.Label('Gênero', className='filter-label'),
                        dcc.Dropdown(
                            id='filtro-genero',
                            options=[{'label': 'Todos os Gêneros', 'value': 'Todos'}] +
                                    [{'label': g, 'value': g} for g in generos_disponiveis],
                            value='Todos',
                            clearable=False
                        )
                    ]
                ),
                html.Div(
                    className='filter-item',
                    children=[
                        html.Label('Temporada', className='filter-label'),
                        dcc.Dropdown(
                            id='filtro-temporada',
                            options=[{'label': 'Todas as Temporadas', 'value': 'Todas'}] +
                                    [{'label': t, 'value': t} for t in temporadas_disponiveis],
                            value='Todas',
                            clearable=False
                        )
                    ]
                ),
            ]
        ),

        # Cards de KPIs
        html.Section(
            className='kpi-grid',
            children=[
                html.Div(className='kpi-card', children=[
                    html.Div('Produtos Filtrados', className='kpi-title'),
                    html.Div(id='kpi-total', className='kpi-value')
                ]),
                html.Div(className='kpi-card', children=[
                    html.Div('Preço Médio', className='kpi-title'),
                    html.Div(id='kpi-preco', className='kpi-value')
                ]),
                html.Div(className='kpi-card', children=[
                    html.Div('Nota Média', className='kpi-title'),
                    html.Div(id='kpi-nota', className='kpi-value')
                ]),
                html.Div(className='kpi-card', children=[
                    html.Div('Desconto Médio', className='kpi-title'),
                    html.Div(id='kpi-desconto', className='kpi-value')
                ]),
            ]
        ),

        # Grid de Gráficos
        html.Section(
            className='charts-grid',
            children=[
                html.Div(className='chart-card', children=[dcc.Graph(id='grafico-histograma')]),
                html.Div(className='chart-card', children=[dcc.Graph(id='grafico-dispersao')]),
                html.Div(className='chart-card', children=[dcc.Graph(id='grafico-heatmap')]),
                html.Div(className='chart-card', children=[dcc.Graph(id='grafico-regressao')]),
                html.Div(className='chart-card', children=[dcc.Graph(id='grafico-barras')]),
                html.Div(className='chart-card', children=[dcc.Graph(id='grafico-pizza')]),
                html.Div(className='chart-card full-width', children=[dcc.Graph(id='grafico-densidade')]),
            ]
        ),

        # Rodapé
        html.Footer(
            className='footer',
            children='Desenvolvido com Python, Pandas, Plotly e Dash • Dataset: ecommerce_estatistica.csv'
        )
    ]
)


# 4. Callbacks para atualização dinâmica
@app.callback(
    Output('kpi-total', 'children'),
    Output('kpi-preco', 'children'),
    Output('kpi-nota', 'children'),
    Output('kpi-desconto', 'children'),
    Output('grafico-histograma', 'figure'),
    Output('grafico-dispersao', 'figure'),
    Output('grafico-heatmap', 'figure'),
    Output('grafico-regressao', 'figure'),
    Output('grafico-barras', 'figure'),
    Output('grafico-pizza', 'figure'),
    Output('grafico-densidade', 'figure'),
    Input('filtro-genero', 'value'),
    Input('filtro-temporada', 'value')
)
def atualizar_dashboard(genero, temporada):
    df_f = df.copy()
    if genero != 'Todos':
        df_f = df_f[df_f['Gênero'] == genero]
    if temporada != 'Todas':
        df_f = df_f[df_f['Temporada'] == temporada]

    # Cálculo dos KPIs
    total_produtos = f'{len(df_f)}'
    preco_medio = f"R$ {df_f['Preço'].mean():.2f}" if not df_f.empty else 'R$ 0.00'
    nota_media = f"{df_f['Nota'].mean():.2f} / 5.0" if not df_f.empty else '0.00'
    desconto_medio = f"{df_f['Desconto'].mean():.1f}%" if not df_f.empty else '0.0%'

    # 1. Histograma: Distribuição das Notas
    fig_hist = px.histogram(
        df_f, x='Nota', nbins=15,
        title='Distribuição das Notas dos Produtos',
        labels={'Nota': 'Nota', 'count': 'Quantidade'},
        color_discrete_sequence=['#2563eb']
    )

    # 2. Dispersão: Preço vs. Nota
    fig_disp = px.scatter(
        df_f, x='Preço', y='Nota',
        size='N_Avaliações', color='Desconto',
        hover_name='Título',
        title='Relação entre Preço, Nota e Desconto',
        labels={'Preço': 'Preço (R$)', 'Nota': 'Nota', 'Desconto': 'Desconto (%)'},
        color_continuous_scale='Blues'
    )

    # 3. Mapa de Calor: Correlação
    cols_corr = ['Nota', 'N_Avaliações', 'Desconto', 'Preço', 'Qtd_Vendidos_Cod']
    corr = df_f[cols_corr].corr() if len(df_f) > 1 else pd.DataFrame(0, index=cols_corr, columns=cols_corr)
    fig_heat = px.imshow(
        corr, text_auto='.2f',
        color_continuous_scale='RdBu_r', zmin=-1, zmax=1,
        title='Mapa de Calor de Correlação'
    )

    # 4. Regressão Linear: Preço vs. Desconto
    fig_reg = px.scatter(
        df_f, x='Preço', y='Desconto',
        hover_name='Título',
        title='Regressão Linear: Preço vs. Desconto (%)',
        labels={'Preço': 'Preço (R$)', 'Desconto': 'Desconto (%)'},
        color_discrete_sequence=['#0ea5e9']
    )
    if len(df_f) >= 2 and df_f['Preço'].nunique() > 1:
        m, b = np.polyfit(df_f['Preço'], df_f['Desconto'], 1)
        x_line = np.linspace(df_f['Preço'].min(), df_f['Preço'].max(), 100)
        fig_reg.add_trace(
            go.Scatter(
                x=x_line, y=m * x_line + b,
                mode='lines', name='Tendência Linear',
                line=dict(color='#ef4444', width=2)
            )
        )

    # 5. Barras: Top 10 Marcas
    top_marcas = df_f['Marca'].value_counts().head(10).reset_index()
    top_marcas.columns = ['Marca', 'Quantidade']
    fig_bar = px.bar(
        top_marcas, x='Marca', y='Quantidade',
        title='Top 10 Marcas com Mais Produtos',
        color='Quantidade', color_continuous_scale='Blues'
    )

    # 6. Pizza (Rosca): Distribuição por Temporada
    temp_counts = df_f['Temporada'].value_counts().reset_index()
    temp_counts.columns = ['Temporada', 'Quantidade']
    fig_pizza = px.pie(
        temp_counts, names='Temporada', values='Quantidade',
        title='Distribuição por Temporada',
        hole=0.4, color_discrete_sequence=px.colors.qualitative.Set2
    )

    # 7. Densidade (Violino): Preço por Faixa de Vendas
    fig_dens = px.violin(
        df_f, x='Qtd_Vendidos', y='Preço',
        box=True, points='all',
        title='Densidade de Preços por Faixa de Quantidade Vendida',
        labels={'Qtd_Vendidos': 'Quantidade Vendida', 'Preço': 'Preço (R$)'},
        color_discrete_sequence=['#6366f1']
    )

    # Aplica o estilo padronizado em todos os gráficos
    figs = [aplicar_estilo_grafico(f) for f in [
        fig_hist, fig_disp, fig_heat, fig_reg, fig_bar, fig_pizza, fig_dens
    ]]

    return (total_produtos, preco_medio, nota_media, desconto_medio, *figs)


if __name__ == '__main__':
    app.run(debug=True)