import hashlib
import time
import json
import logging
from typing import Any

# Configuração do logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class Block:
    """
    Classe que representa um bloco da blockchain.
    """
    def __init__(self, index: int, timestamp: float, data: Any, previous_hash: str):
        """
        Inicializa um bloco.
        """
        self.index = index
        self.timestamp = timestamp
        self.data = data
        self.previous_hash = previous_hash
        self.nonce = 0
        # O hash é calculado após todos os atributos serem definidos
        self.hash = self.calculate_hash()

    def calculate_hash(self) -> str:
        """
        Calcula o hash do bloco.
        """
        block_string = json.dumps(self.to_dict(include_hash=False), sort_keys=True).encode()
        return hashlib.sha256(block_string).hexdigest()

    def to_dict(self, include_hash=True) -> dict:
        """
        Retorna o bloco como dicionário.
        """
        d = {
            'index': self.index,
            'timestamp': self.timestamp,
            'data': self.data,
            'previous_hash': self.previous_hash,
            'nonce': self.nonce
        }
        if include_hash and hasattr(self, 'hash'):
            d['hash'] = self.hash
        return d

class Blockchain:
    """
    Classe que representa a blockchain.
    """
    def __init__(self, chain_file='blockchain_integrity/blockchain_data.json'):
        self.chain_file = chain_file
        self.chain = self.load_chain()
        self.difficulty = 2 # Ex: o hash deve começar com '00'

    def load_chain(self):
        try:
            with open(self.chain_file, 'r') as f:
                chain_data = json.load(f)
                chain = [Block(b['index'], b['timestamp'], b['data'], b['previous_hash']) for b in chain_data]
                logging.info(f"Blockchain carregada de '{self.chain_file}'.")
                return chain if chain else [self.create_genesis_block()]
        except (FileNotFoundError, json.JSONDecodeError):
            logging.warning(f"Arquivo '{self.chain_file}' não encontrado ou corrompido. Criando nova blockchain.")
            return [self.create_genesis_block()]

    def save_chain(self):
        with open(self.chain_file, 'w') as f:
            chain_data = [block.to_dict() for block in self.chain]
            json.dump(chain_data, f, indent=4)
        logging.info(f"Blockchain salva em '{self.chain_file}'.")

    def create_genesis_block(self) -> Block:
        """
        Cria o bloco gênesis.
        """
        return Block(0, time.time(), "Genesis Block", "0")

    def get_latest_block(self) -> Block:
        """
        Retorna o último bloco da cadeia.
        """
        return self.chain[-1]

    def add_block(self, new_block: Block):
        """
        Adiciona um novo bloco à cadeia.
        """
        try:
            new_block.previous_hash = self.get_latest_block().hash
            self.mine_block(new_block)
            self.chain.append(new_block)
            self.save_chain() # Salva a cada bloco adicionado
            logging.info(f"Bloco #{new_block.index} adicionado à blockchain.")
        except Exception as e:
            logging.exception(f"Erro ao adicionar bloco: {e}")

    def mine_block(self, block):
        """
        Minera um bloco até que um hash válido seja encontrado (Proof of Work).
        """
        while block.hash[:self.difficulty] != '0' * self.difficulty:
            block.nonce += 1
            block.hash = block.calculate_hash()
        logging.info(f"Bloco minerado: {block.hash}")

    def is_chain_valid(self) -> bool:
        """
        Verifica a integridade da cadeia de blocos.
        """
        for i in range(1, len(self.chain)):
            current = self.chain[i]
            previous = self.chain[i - 1]
            if current.hash != current.calculate_hash():
                logging.error(f"Hash inválido no bloco {i}.")
                return False
            if current.previous_hash != previous.hash:
                logging.error(f"Hash anterior inválido no bloco {i}.")
                return False
        return True

if __name__ == '__main__':
    my_blockchain = Blockchain()
    
    print(f"A blockchain tem {len(my_blockchain.chain)} blocos.")
    print(f"A blockchain é válida? {my_blockchain.is_chain_valid()}\n")

    if len(my_blockchain.chain) < 3:
        logging.info("Adicionando novos blocos à cadeia...")
        my_blockchain.add_block(Block(len(my_blockchain.chain), time.time(), {"data": f"Log de alerta de fraude #{int(time.time())}"}, ""))
        my_blockchain.add_block(Block(len(my_blockchain.chain), time.time(), {"data": f"Log de alerta de intrusão #{int(time.time())}"}, ""))
    else:
        logging.info("Blockchain já contém blocos suficientes para demonstração.")

    print(f"\nA blockchain final é válida? {my_blockchain.is_chain_valid()}")

    # Demonstração de adulteração
    if len(my_blockchain.chain) > 1:
        print("\n--- Teste de Adulteração ---")
        print(f"Dados originais do bloco 1: {my_blockchain.chain[1].data}")
        my_blockchain.chain[1].data = {"data": "DADOS MALICIOSAMENTE ALTERADOS"}
        print(f"Dados alterados do bloco 1: {my_blockchain.chain[1].data}")
        print(f"A blockchain é válida após a adulteração? {my_blockchain.is_chain_valid()}") 