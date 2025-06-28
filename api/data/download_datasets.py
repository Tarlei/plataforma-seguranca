import kagglehub
import os
import requests

print("Iniciando download do dataset do Kaggle (mlg-ulb/creditcardfraud)...")
try:
    path = kagglehub.dataset_download("mlg-ulb/creditcardfraud")
    print("Download concluído.")
    print("Caminho dos arquivos do dataset:", path)
except Exception as e:
    print("Erro ao baixar o dataset do Kaggle:", e)
    print("Certifique-se de que o arquivo kaggle.json está em C:\\Users\\<SeuUsuario>\\.kaggle\\kaggle.json e que você tem acesso à internet.")

print("\nIniciando download do dataset de intrusão (NSL-KDD KDDTrain+.txt)...")
kdd_url = "https://raw.githubusercontent.com/defcom17/NSL_KDD/master/KDDTrain%2B.txt"
kdd_dest = os.path.join(os.path.dirname(__file__), "KDDTrain+.txt")
try:
    if not os.path.exists(kdd_dest):
        r = requests.get(kdd_url, timeout=60)
        r.raise_for_status()
        with open(kdd_dest, "wb") as f:
            f.write(r.content)
        print("Download de KDDTrain+.txt concluído.")
    else:
        print("KDDTrain+.txt já existe. Pulando download.")
except Exception as e:
    print("Erro ao baixar o KDDTrain+.txt:", e)
    print("Você pode baixar manualmente de:", kdd_url) 