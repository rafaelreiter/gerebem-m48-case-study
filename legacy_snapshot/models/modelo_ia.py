import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
import joblib

class ModeloIA:
    """Classe para o modelo de IA."""

    def __init__(self, dados_historicos_path):
        self.model = RandomForestClassifier()
        self.encoder = LabelEncoder()
        self.dados_historicos_path = dados_historicos_path

    def treinar(self, dados):
        """Treina o modelo de IA com os dados fornecidos.

        :param dados: DataFrame contendo as colunas 'servico', 'horario_inicio', 'horario_fim' e 'status'.
        """
        try:
            dados = dados.copy()
            dados['servico'] = self.encoder.fit_transform(dados['servico'])
            dados['horario_inicio'] = pd.to_datetime(dados['horario_inicio'], format='%H:%M').dt.hour
            dados['horario_fim'] = pd.to_datetime(dados['horario_fim'], format='%H:%M').dt.hour

            X = dados[['servico', 'horario_inicio', 'horario_fim']]
            y = dados['status']
            self.model.fit(X, y)
            print("Modelo treinado com sucesso.")
        except KeyError as e:
            print(f"Erro na coluna de dados: {e}")
        except Exception as e:
            print(f"Ocorreu um erro durante o treinamento: {e}")

    def prever(self, dados_novos):
        """Faz previsões com base nos dados novos fornecidos.

        :param dados_novos: DataFrame contendo as colunas 'servico', 'horario_inicio' e 'horario_fim'.
        :return: Array de previsões.
        """
        try:
            dados_novos = dados_novos.copy()
            dados_novos['servico'] = self.encoder.transform(dados_novos['servico'])
            previsoes = self.model.predict(dados_novos)
            return previsoes
        except KeyError as e:
            print(f"Erro na coluna de dados: {e}")
        except Exception as e:
            print(f"Ocorreu um erro durante a previsão: {e}")
            return []

    def salvar_modelo(self, caminho_modelo, caminho_encoder):
        """Salva o modelo treinado e o encoder em arquivos.

        :param caminho_modelo: Caminho para salvar o arquivo do modelo.
        :param caminho_encoder: Caminho para salvar o arquivo do encoder.
        """
        try:
            joblib.dump(self.model, caminho_modelo)
            joblib.dump(self.encoder, caminho_encoder)
            print("Modelo e encoder salvos com sucesso.")
        except Exception as e:
            print(f"Ocorreu um erro ao salvar o modelo: {e}")

    def carregar_modelo(self, caminho_modelo, caminho_encoder):
        """Carrega o modelo treinado e o encoder de arquivos.

        :param caminho_modelo: Caminho do arquivo do modelo.
        :param caminho_encoder: Caminho do arquivo do encoder.
        """
        try:
            self.model = joblib.load(caminho_modelo)
            self.encoder = joblib.load(caminho_encoder)
            print("Modelo e encoder carregados com sucesso.")
        except Exception as e:
            print(f"Ocorreu um erro ao carregar o modelo: {e}")

if __name__ == "__main__":
    dados = pd.read_csv('data/dados_historicos.csv')
    modelo_ia = ModeloIA(dados_historicos_path='data/dados_historicos.csv')
    modelo_ia.treinar(dados)

    # Salvar modelo e encoder
    modelo_ia.salvar_modelo('models/modelo_rf.pkl', 'models/encoder.pkl')

    # Carregar modelo e encoder
    modelo_ia.carregar_modelo('models/modelo_rf.pkl', 'models/encoder.pkl')

    # Fazer previsões
    novos_dados = pd.DataFrame({
        'servico': ['Corte de Cabelo', 'Manicure'],
        'horario_inicio': ['10:00', '15:00'],
        'horario_fim': ['11:00', '16:00']
    })
    previsoes = modelo_ia.prever(novos_dados)
    print(previsoes)
