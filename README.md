# 🖥️ Monitor Produtor-Consumidor em Python

Este projeto é uma simulação em Python do clássico **Problema Produtor-Consumidor** (Producer-Consumer problem), um desafio fundamental em computação concorrente.

Ele utiliza o padrão de sincronização **Monitor**, como proposto em Sistemas Operacionais, para coordenar múltiplas threads (produtores e consumidores) que acessam um recurso compartilhado (um buffer limitado).

O script é focado em ser didático, com pausas (`time.sleep`) para tornar a simulação visível e uma saída de log formatada para facilitar o entendimento do que acontece em cada passo.

## ⚙️ Conceitos Implementados

O núcleo do projeto é a classe `MonitorBufferLimitado`, que implementa o padrão Monitor:

* **Monitor:** A própria classe encapsula os dados (o buffer) e a lógica de sincronização.
* **Exclusão Mútua:** Um `threading.Lock` (`trava`) garante que apenas uma thread (produtora ou consumidora) possa estar dentro de um método crítico (`produzir` ou `consumir`) por vez.
* **Variáveis de Condição:** Duas `threading.Condition` (`produtor_pode` e `consumidor_pode`) são usadas para permitir que as threads esperem (`wait()`) de forma eficiente (liberando a trava) até que uma condição seja atendida:
    * Produtores esperam se o buffer estiver **cheio**.
    * Consumidores esperam se o buffer estiver **vazio**.
* **Sinalização:** As threads usam `notify()` para "acordar" outras threads que estão esperando assim que o estado do buffer muda (ex: um consumidor acorda um produtor após esvaziar um espaço).

## ▶️ Como Executar

Este projeto não requer bibliotecas externas, apenas o Python 3.

1.  Clone este repositório ou salve o arquivo `.py`.
2.  Navegue até a pasta do projeto em seu terminal.
3.  Execute o script:

    ```bash
    python nome_do_arquivo.py
    ```

    (Substitua `nome_do_arquivo.py` pelo nome que você salvou, ex: `monitor_so.py`).

## 🛠️ Configurando a Simulação

Você pode alterar facilmente os parâmetros da simulação editando as constantes no bloco `if __name__ == "__main__":` do código:

* `NUM_PRODUTORES`: Número de threads produtoras.
* `NUM_CONSUMIDORES`: Número de threads consumidoras.
* `ITENS_POR_PRODUTOR`: Quantidade de itens que *cada* produtor irá criar.
* `CAPACIDADE_BUFFER`: Tamanho máximo do buffer compartilhado.

## 📊 Exemplo de Saída

O script usa uma trava de impressão (`print_lock`) e formatação para garantir que a saída do console seja "harmônica" e não misture linhas de threads diferentes.

```text
Iniciando simulação do Monitor (Produtor-Consumidor)...

Criando 2 produtores e 3 consumidores.
Capacidade do Buffer: 5
------------------------------------------------------------
  PRODUTOR  | Produziu item 1  | Buffer: [X][ ][ ][ ][ ] 
  PRODUTOR  | Produziu item 2  | Buffer: [X][X][ ][ ][ ] 
  CONSUMIDOR| Consumiu item 1  | Buffer: [X][ ][ ][ ][ ] 
  PRODUTOR  | Produziu item 3  | Buffer: [X][X][ ][ ][ ] 
  PRODUTOR  | Produziu item 4  | Buffer: [X][X][X][ ][ ] 
  PRODUTOR  | Produziu item 5  | Buffer: [X][X][X][X][ ] 
  CONSUMIDOR| Consumiu item 2  | Buffer: [X][X][X][ ][ ] 
  PRODUTOR  | Produziu item 6  | Buffer: [X][X][X][X][X] (Cheio)
  CONSUMIDOR| Consumiu item 3  | Buffer: [X][X][X][X][ ] 
  PRODUTOR  | Produziu item 7  | Buffer: [X][X][X][X][X] (Cheio)
  CONSUMIDOR| Consumiu item 4  | Buffer: [X][X][X][X][ ] 
...
------------------------------------------------------------

Simulação concluída.
Total de itens produzidos: 10
Total de itens consumidos: 10

------------------------------------------------------------