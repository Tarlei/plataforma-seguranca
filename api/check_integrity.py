import os
import hashlib
import json
import sys

# Arquivos e pastas essenciais
REQUIRED_PATHS = [
    'api/app/main.py',
    'frontend/package.json',
    'api/fraud_detection/detect_fraud.py',
    'api/fraud_detection/fraud_detection_model.pkl',
    'api/intrusion_detection/detect_intrusion.py',
    'api/intrusion_detection/intrusion_detection_model.pkl',
    'api/blockchain_integrity/blockchain.py',
    'api/data/creditcard.csv',
    'api/data/KDDTrain+.txt',
]

# Arquivos para checar hash (integridade)
HASH_FILES = [
    'api/fraud_detection/fraud_detection_model.pkl',
    'api/intrusion_detection/intrusion_detection_model.pkl',
    'api/blockchain_integrity/blockchain.py',
    'api/app/main.py',
]

PROGRESS_FILE = 'progress_status.json'


def file_hash(path, algo='sha256'):
    h = hashlib.new(algo)
    try:
        with open(path, 'rb') as f:
            while True:
                chunk = f.read(8192)
                if not chunk:
                    break
                h.update(chunk)
        return h.hexdigest()
    except Exception as e:
        return None

def check_paths():
    missing = []
    for p in REQUIRED_PATHS:
        if not os.path.exists(p):
            missing.append(p)
    return missing

def check_hashes():
    hashes = {}
    for f in HASH_FILES:
        if os.path.exists(f):
            hashes[f] = file_hash(f)
        else:
            hashes[f] = None
    return hashes

def save_progress(status):
    with open(PROGRESS_FILE, 'w') as f:
        json.dump(status, f, indent=2)

def main():
    print('=== Verificação de Integridade do Projeto ===')
    missing = check_paths()
    hashes = check_hashes()
    status = {
        'missing': missing,
        'hashes': hashes,
        'all_ok': len(missing) == 0 and all(hashes.values()),
    }
    save_progress(status)
    if missing:
        print('\n[ERRO] Arquivos/pastas ausentes:')
        for m in missing:
            print('  -', m)
    else:
        print('[OK] Todos os arquivos e pastas essenciais encontrados.')
    print('\nHashes dos arquivos críticos:')
    for f, h in hashes.items():
        print(f'  {f}: {h or "[NÃO ENCONTRADO]"}')
    if not status['all_ok']:
        print('\n[ERRO] Integridade comprometida. Corrija os problemas acima antes de continuar.')
        sys.exit(1)
    print('\n[OK] Integridade verificada com sucesso!')
    sys.exit(0)

if __name__ == '__main__':
    main() 