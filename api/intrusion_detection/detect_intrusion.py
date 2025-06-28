import pandas as pd
import joblib
import logging
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report

# Configuração do logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Nomes das colunas para o dataset NSL-KDD
kdd_column_names = [
    'duration', 'protocol_type', 'service', 'flag', 'src_bytes', 'dst_bytes',
    'land', 'wrong_fragment', 'urgent', 'hot', 'num_failed_logins',
    'logged_in', 'num_compromised', 'root_shell', 'su_attempted', 'num_root',
    'num_file_creations', 'num_shells', 'num_access_files', 'num_outbound_cmds',
    'is_host_login', 'is_guest_login', 'count', 'srv_count', 'serror_rate',
    'srv_serror_rate', 'rerror_rate', 'srv_rerror_rate', 'same_srv_rate',
    'diff_srv_rate', 'srv_diff_host_rate', 'dst_host_count', 'dst_host_srv_count',
    'dst_host_same_srv_rate', 'dst_host_diff_srv_rate', 'dst_host_same_src_port_rate',
    'dst_host_srv_diff_host_rate', 'dst_host_serror_rate', 'dst_host_srv_serror_rate',
    'dst_host_rerror_rate', 'dst_host_srv_rerror_rate', 'label', 'difficulty'
]

def train_intrusion_detection_model():
    """
    Treina e salva um modelo de detecção de intrusão de rede.
    O modelo é salvo em 'intrusion_detection/intrusion_detection_model.pkl'.
    """
    logging.info("Iniciando o treinamento do modelo de detecção de intrusão.")
    try:
        df = pd.read_csv('data/KDDTrain+.txt', header=None, names=kdd_column_names)
        logging.info("Dataset 'KDDTrain+.txt' carregado com sucesso.")
    except FileNotFoundError:
        logging.error("Dataset 'KDDTrain+.txt' não encontrado. Por favor, baixe o dataset NSL-KDD e coloque-o na pasta 'data/'.")
        return
    except Exception as e:
        logging.exception(f"Erro ao carregar o dataset: {e}")
        return

    # A coluna 'difficulty' geralmente não é usada como feature
    df = df.drop('difficulty', axis=1)

    # Converter a label para binária (normal vs. ataque) para simplificar
    df['label'] = df['label'].apply(lambda x: 'normal' if x == 'normal' else 'attack')

    # Identificar features categóricas e numéricas
    categorical_features = df.select_dtypes(include=['object']).columns.drop('label')
    numeric_features = df.select_dtypes(include=['number']).columns

    logging.info(f"Features Categóricas: {list(categorical_features)}")
    logging.info(f"Features Numéricas: {list(numeric_features)}")
    
    # Pipeline de pré-processamento
    preprocessor = ColumnTransformer(
        transformers=[
            ('num', StandardScaler(), numeric_features),
            ('cat', OneHotEncoder(handle_unknown='ignore'), categorical_features)
        ])

    # Pipeline completo com modelo
    model_pipeline = Pipeline(steps=[('preprocessor', preprocessor),
                                     ('classifier', RandomForestClassifier(random_state=42, n_jobs=-1))])

    # Separar features e target
    X = df.drop('label', axis=1)
    y = df['label']

    # Dividir em treino e teste
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # Treinar o modelo
    logging.info("Treinando o pipeline do modelo...")
    model_pipeline.fit(X_train, y_train)
    logging.info("Treinamento concluído.")

    # Avaliar o modelo
    logging.info("Avaliando o modelo no conjunto de teste.")
    y_pred = model_pipeline.predict(X_test)
    logging.info("\n" + classification_report(y_test, y_pred))

    # Salvar o modelo
    model_path = 'intrusion_detection/intrusion_detection_model.pkl'
    joblib.dump(model_pipeline, model_path)
    logging.info(f"Modelo salvo em '{model_path}'.")

if __name__ == '__main__':
    train_intrusion_detection_model() 