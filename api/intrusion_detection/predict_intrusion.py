import pandas as pd
import joblib
import os
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def predict_intrusion(input_data):
    """
    Carrega o modelo salvo e faz a predição para um novo dado de entrada.
    input_data: dict ou DataFrame com as mesmas features usadas no treinamento.
    Retorna a predição ('normal' ou 'attack').
    """
    model_path = 'intrusion_detection/intrusion_detection_model.pkl'
    if not os.path.exists(model_path):
        logging.error(f"Modelo não encontrado em {model_path}. Treine o modelo primeiro.")
        raise FileNotFoundError(f"Modelo não encontrado em {model_path}. Treine o modelo primeiro.")
    model = joblib.load(model_path)
    if isinstance(input_data, dict):
        input_df = pd.DataFrame([input_data])
    elif isinstance(input_data, pd.DataFrame):
        input_df = input_data
    else:
        logging.error("input_data deve ser dict ou DataFrame.")
        raise ValueError("input_data deve ser dict ou DataFrame.")
    prediction = model.predict(input_df)
    logging.info(f"Predição realizada: {prediction[0]}")
    return prediction[0]

if __name__ == '__main__':
    # Exemplo fictício de dado de entrada (ajuste os valores conforme necessário)
    exemplo = {
        'duration': 0, 'protocol_type': 'tcp', 'service': 'http', 'flag': 'SF', 'src_bytes': 181, 'dst_bytes': 5450,
        'land': 0, 'wrong_fragment': 0, 'urgent': 0, 'hot': 0, 'num_failed_logins': 0, 'logged_in': 1,
        'num_compromised': 0, 'root_shell': 0, 'su_attempted': 0, 'num_root': 0, 'num_file_creations': 0,
        'num_shells': 0, 'num_access_files': 0, 'num_outbound_cmds': 0, 'is_host_login': 0, 'is_guest_login': 0,
        'count': 9, 'srv_count': 9, 'serror_rate': 0.00, 'srv_serror_rate': 0.00, 'rerror_rate': 0.00,
        'srv_rerror_rate': 0.00, 'same_srv_rate': 1.00, 'diff_srv_rate': 0.00, 'srv_diff_host_rate': 0.00,
        'dst_host_count': 9, 'dst_host_srv_count': 9, 'dst_host_same_srv_rate': 1.00, 'dst_host_diff_srv_rate': 0.00,
        'dst_host_same_src_port_rate': 1.00, 'dst_host_srv_diff_host_rate': 0.00, 'dst_host_serror_rate': 0.00,
        'dst_host_srv_serror_rate': 0.00, 'dst_host_rerror_rate': 0.00, 'dst_host_srv_rerror_rate': 0.00
    }
    try:
        resultado = predict_intrusion(exemplo)
        print(f"Predição para o exemplo: {resultado}")
    except Exception as e:
        print(f"Erro ao fazer predição: {e}") 