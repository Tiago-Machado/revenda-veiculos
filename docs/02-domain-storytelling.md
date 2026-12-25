# Domain Storytelling

Leitura: siga os números. Pessoas são os atores e os retângulos são os objetos de trabalho.

## História 1: colocar um veículo à venda

```mermaid
flowchart LR
    V(["👤 Vendedor"])
    F["📄 Dados do veículo"]
    E["🚗 Veículo à venda"]
    H["🕒 Histórico"]

    V -->|"1. informa placa, marca, modelo, ano, cor e preço"| F
    F -->|"2. dão origem ao"| E
    E -->|"3. registra a data de cadastro no"| H
    V -->|"4. corrige dados ou preço do"| E
    E -->|"5. registra a data de edição no"| H
```

## História 2: vender um veículo

```mermaid
flowchart LR
    C(["👤 Comprador"])
    V(["👤 Vendedor"])
    L["📋 Lista de veículos à venda"]
    E["🚗 Veículo"]
    S["🤝 Venda"]
    H["🕒 Histórico"]

    V -->|"1. consulta, do mais barato ao mais caro"| L
    V -->|"2. apresenta ao"| C
    C -->|"3. escolhe o"| E
    C -->|"4. informa o CPF ao"| V
    V -->|"5. registra CPF, data e preço negociado na"| S
    S -->|"6. muda para vendido o"| E
    S -->|"7. registra a data da venda no"| H
```

## História 3: acompanhar as vendas

```mermaid
flowchart LR
    V(["👤 Vendedor"])
    L["📋 Lista de veículos vendidos"]
    S["🤝 Vendas"]

    V -->|"1. consulta, do mais barato ao mais caro"| L
    L -->|"2. mostra preço e data das"| S
```

## História 4: cancelar uma venda

```mermaid
flowchart LR
    C(["👤 Comprador"])
    V(["👤 Vendedor"])
    S["🤝 Venda"]
    E["🚗 Veículo"]
    H["🕒 Histórico"]

    C -->|"1. desiste e informa o motivo ao"| V
    V -->|"2. cancela, em até 7 dias, a"| S
    S -->|"3. devolve à venda o"| E
    S -->|"4. registra data e motivo no"| H
```
