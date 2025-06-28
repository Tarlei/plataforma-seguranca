import pandas as pd
import joblib
import logging
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report
from imblearn.over_sampling import SMOTE

# Configuração do logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def train_fraud_detection_model():
    """
    Treina e salva um modelo de detecção de fraude em transações financeiras.
    O modelo é salvo em 'fraud_detection/fraud_detection_model.pkl'.
    """
    logging.info("Iniciando o treinamento do modelo de detecção de fraude.")
    try:
        df = pd.read_csv('data/creditcard.csv')
        logging.info("Dataset 'creditcard.csv' carregado com sucesso.")
    except FileNotFoundError:
        logging.error("Dataset 'creditcard.csv' não encontrado. Por favor, coloque-o na pasta 'data/'.")
        return
    except Exception as e:
        logging.exception(f"Erro ao carregar o dataset: {e}")
        return

    # Pré-processamento
    logging.info("Iniciando o pré-processamento dos dados.")
    scaler = StandardScaler()
    df['scaled_amount'] = scaler.fit_transform(df['Amount'].values.reshape(-1, 1))
    df['scaled_time'] = scaler.fit_transform(df['Time'].values.reshape(-1, 1))
    df = df.drop(['Time', 'Amount'], axis=1)
    logging.info("Colunas 'Time' e 'Amount' normalizadas.")

    # Separar features e target
    X = df.drop('Class', axis=1)
    y = df['Class']

    # Dividir em treino e teste antes de aplicar SMOTE
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    # Tratamento do desbalanceamento com SMOTE
    logging.info("Aplicando SMOTE para tratar o desbalanceamento das classes...")
    smote = SMOTE(random_state=42)
    X_train_res, y_train_res = smote.fit_resample(X_train, y_train)
    logging.info("SMOTE aplicado. Nova distribuição de classes no treino: %s", pd.Series(y_train_res).value_counts())

    # Treinar o modelo com RandomForest
    logging.info("Treinando o modelo RandomForestClassifier.")
    model = RandomForestClassifier(random_state=42, n_jobs=-1)
    model.fit(X_train_res, y_train_res)
    logging.info("Treinamento do modelo concluído.")

    # Avaliar o modelo
    logging.info("Avaliando o modelo no conjunto de teste.")
    y_pred = model.predict(X_test)
    print("\nRelatório de Classificação:\n")
    print(classification_report(y_test, y_pred))

    # Salvar o modelo
    model_path = 'fraud_detection/fraud_detection_model.pkl'
    joblib.dump(model, model_path)
    logging.info(f"Modelo salvo em '{model_path}'.")

if __name__ == '__main__':
    train_fraud_detection_model() 