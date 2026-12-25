# Event Storming

## Legenda

| Cor | Elemento | Significado |
|---|---|---|
| 🟨 Amarelo | Ator | Quem inicia a ação |
| 🟦 Azul | Comando | A ação pedida ao sistema |
| ⬜ Cinza | Agregado | Quem aplica as regras |
| 🟧 Laranja | Evento | O que aconteceu, no passado |
| 🟪 Roxo | Política | O que sempre ocorre após um evento |
| 🟩 Verde | Modelo de leitura | O que pode ser consultado |
| 🟥 Rosa | Exceção | Quando a regra impede a ação |

## Linha do tempo

```mermaid
flowchart LR
    E1["Veículo cadastrado"] --> E2["Veículo editado"] --> E3["Veículo vendido"]
    E1 --> E3
    E2 --> E2
    classDef evento fill:#ffb74d,stroke:#e65100,color:#000
    class E1,E2,E3 evento
```

A edição é opcional e pode ocorrer várias vezes. A venda encerra o ciclo.

## Fluxo 1: cadastrar veículo

```mermaid
flowchart LR
    A["Vendedor"] --> C["Cadastrar veículo"] --> G["Veículo"] --> E["Veículo cadastrado"]
    E --> P["Registrar data no histórico"]
    E --> L["Veículos à venda"]
    G -.-> X["Placa repetida ou dados inválidos"]
    classDef ator fill:#fff59d,stroke:#f9a825,color:#000
    classDef comando fill:#90caf9,stroke:#1565c0,color:#000
    classDef agregado fill:#e0e0e0,stroke:#616161,color:#000
    classDef evento fill:#ffb74d,stroke:#e65100,color:#000
    classDef politica fill:#ce93d8,stroke:#6a1b9a,color:#000
    classDef leitura fill:#a5d6a7,stroke:#2e7d32,color:#000
    classDef excecao fill:#f48fb1,stroke:#ad1457,color:#000
    class A ator
    class C comando
    class G agregado
    class E evento
    class P politica
    class L leitura
    class X excecao
```

## Fluxo 2: editar veículo

```mermaid
flowchart LR
    A["Vendedor"] --> C["Editar veículo"] --> G["Veículo"] --> E["Veículo editado"]
    E --> P["Registrar data no histórico"]
    E --> L["Veículos à venda"]
    G -.-> X["Veículo já vendido ou dados inválidos"]
    classDef ator fill:#fff59d,stroke:#f9a825,color:#000
    classDef comando fill:#90caf9,stroke:#1565c0,color:#000
    classDef agregado fill:#e0e0e0,stroke:#616161,color:#000
    classDef evento fill:#ffb74d,stroke:#e65100,color:#000
    classDef politica fill:#ce93d8,stroke:#6a1b9a,color:#000
    classDef leitura fill:#a5d6a7,stroke:#2e7d32,color:#000
    classDef excecao fill:#f48fb1,stroke:#ad1457,color:#000
    class A ator
    class C comando
    class G agregado
    class E evento
    class P politica
    class L leitura
    class X excecao
```

## Fluxo 3: vender veículo

```mermaid
flowchart LR
    A["Vendedor"] --> C["Vender veículo"] --> G["Veículo"] --> E["Veículo vendido"]
    E --> P["Registrar data no histórico"]
    E --> L["Veículos vendidos"]
    G -.-> X["Já vendido, CPF inválido ou data inválida"]
    classDef ator fill:#fff59d,stroke:#f9a825,color:#000
    classDef comando fill:#90caf9,stroke:#1565c0,color:#000
    classDef agregado fill:#e0e0e0,stroke:#616161,color:#000
    classDef evento fill:#ffb74d,stroke:#e65100,color:#000
    classDef politica fill:#ce93d8,stroke:#6a1b9a,color:#000
    classDef leitura fill:#a5d6a7,stroke:#2e7d32,color:#000
    classDef excecao fill:#f48fb1,stroke:#ad1457,color:#000
    class A ator
    class C comando
    class G agregado
    class E evento
    class P politica
    class L leitura
    class X excecao
```

## Pontos de atenção e decisões

| Dúvida | Decisão |
|---|---|
| Como distinguir dois carros iguais? | Placa única |
| E se dois vendedores venderem o mesmo carro juntos? | O banco trava o veículo durante a venda |
| O preço da venda pode mudar depois? | Não, ele é gravado no momento da venda |
| Um veículo vendido pode voltar à loja? | Fora do escopo desta versão |

## Dos eventos ao código

| Evento | Método | Registro no histórico |
|---|---|---|
| Veículo cadastrado | `Veiculo.cadastrar` | `CADASTRO` |
| Veículo editado | `Veiculo.editar` | `EDICAO` |
| Veículo vendido | `Veiculo.vender` | `VENDA` |
