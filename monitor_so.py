import threading
import time
import collections # Usaremos um 'deque' para uma fila mais eficiente

# Trava de Impressão: Garante que as linhas de status não se misturem
# e sejam impressas atomicamente (uma de cada vez).
print_lock = threading.Lock()

def formatar_buffer(buffer, capacidade):
    """Cria uma representação visual em string do buffer."""
    itens = ['X'] * len(buffer)
    vazios = [' '] * (capacidade - len(buffer))
    
    # Cria a string visual: [X][X][ ]...
    status_visual = "".join([f"[{i}]" for i in (itens + vazios)])
    
    status_texto = ""
    if len(buffer) == 0:
        status_texto = "(Vazio)"
    elif len(buffer) == capacidade:
        status_texto = "(Cheio)"
        
    return f"{status_visual} {status_texto}"

# Esta classe é a nossa implementação do Monitor
class MonitorBufferLimitado:
    def __init__(self, capacidade):
        self.capacidade = capacidade
        # O 'deque' é uma fila otimizada para adicionar e remover de ambas as pontas
        self.buffer = collections.deque()
        
        # 1. O Mutex (trava) que garante a exclusão mútua
        self.trava = threading.Lock()
        
        # 2. As Variáveis de Condição
        # Elas são "amarradas" à trava principal.
        self.produtor_pode = threading.Condition(self.trava)
        self.consumidor_pode = threading.Condition(self.trava)

    def produzir(self, item):
        # 'with self.produtor_pode' adquire a trava (mutex)
        # É análogo ao 'unique_lock' do C++
        with self.produtor_pode:
            
            # Espera ENQUANTO o buffer estiver cheio
            while len(self.buffer) == self.capacidade:
                # O .wait() libera a trava e faz a thread dormir
                self.produtor_pode.wait()
            
            # --- Início da Região Crítica ---
            self.buffer.append(item)
            
            # O bloco 'with print_lock' garante que a impressão
            # não será interrompida por outra thread
            with print_lock:
                buffer_str = formatar_buffer(self.buffer, self.capacidade)
                # f-string alinha o item (item:<2) para a saída ficar harmônica
                print(f"  PRODUTOR  | Produziu item {item:<2} | Buffer: {buffer_str}")
            # --- Fim da Regaão Crítica ---
            
            # Acorda uma thread consumidora que possa estar esperando
            self.consumidor_pode.notify()
        
        # A trava 'self.produtor_pode' é liberada automaticamente aqui

    def consumir(self):
        # Adquire a trava (a mesma trava do produtor)
        with self.consumidor_pode:
            
            # Espera ENQUANTO o buffer estiver vazio
            while len(self.buffer) == 0:
                # O .wait() libera a trava e faz a thread dormir
                self.consumidor_pode.wait()
            
            # --- Início da Região Crítica ---
            item = self.buffer.popleft() # Pega o item mais antigo
            
            with print_lock:
                buffer_str = formatar_buffer(self.buffer, self.capacidade)
                print(f"  CONSUMIDOR| Consumiu item {item:<2} | Buffer: {buffer_str}")
            # --- Fim da Regaão Crítica ---
            
            # Acorda uma thread produtora que possa estar esperando
            self.produtor_pode.notify()
            
            return item
        
        # A trava 'self.consumidor_pode' é liberada automaticamente aqui

# --- Funções que serão executadas pelas Threads ---

item_counter = 0
counter_lock = threading.Lock() # Trava para o contador global de itens

def tarefa_produtor(monitor, items_para_produzir):
    global item_counter
    for _ in range(items_para_produzir):
        # Garante que a geração de um novo item seja atômica
        with counter_lock:
            item_counter += 1
            item = item_counter
        
        monitor.produzir(item)
        # Simula o tempo de processamento do produtor
        time.sleep(0.25)

def tarefa_consumidor(monitor, items_para_consumir):
    for _ in range(items_para_consumir):
        monitor.consumir()
        # Simula o tempo de processamento do consumidor
        time.sleep(0.5)

# --- Função Principal (Ponto de Entrada) ---
if __name__ == "__main__":
    print("Iniciando simulação do Monitor (Produtor-Consumidor)...\n")
    
    # --- Configurações da Simulação ---
    NUM_PRODUTORES = 2
    NUM_CONSUMIDORES = 3
    ITENS_POR_PRODUTOR = 5
    CAPACIDADE_BUFFER = 5
    # -----------------------------------

    TOTAL_ITENS = NUM_PRODUTORES * ITENS_POR_PRODUTOR
    
    # Lógica para distribuir os itens de forma justa entre os consumidores
    itens_consumidor = [0] * NUM_CONSUMIDORES
    for i in range(TOTAL_ITENS):
        itens_consumidor[i % NUM_CONSUMIDORES] += 1

    # 1. Cria o Monitor
    monitor = MonitorBufferLimitado(CAPACIDADE_BUFFER)
    
    # 2. Cria a lista para guardar as threads
    threads = []

    print(f"Criando {NUM_PRODUTORES} produtores e {NUM_CONSUMIDORES} consumidores.")
    print(f"Capacidade do Buffer: {CAPACIDADE_BUFFER}\n")
    print("-" * 60)
    
    # 3. Inicia as threads Produtoras
    for i in range(NUM_PRODUTORES):
        # 'target' é a função que a thread vai rodar
        # 'args' são os argumentos passados para a função 'target'
        t = threading.Thread(target=tarefa_produtor, args=(monitor, ITENS_POR_PRODUTOR))
        threads.append(t)
        t.start() # Inicia a execução da thread

    # 4. Inicia as threads Consumidoras
    for i in range(NUM_CONSUMIDORES):
        if itens_consumidor[i] > 0:
            t = threading.Thread(target=tarefa_consumidor, args=(monitor, itens_consumidor[i]))
            threads.append(t)
            t.start()

    # 5. Espera todas as threads terminarem (join)
    # O script principal só continua após todas as threads finalizarem
    for t in threads:
        t.join()

    print("-" * 60)
    print("\nSimulação concluída.")
    print(f"Total de itens produzidos: {TOTAL_ITENS}")
    print(f"Total de itens consumidos: {sum(itens_consumidor)}")