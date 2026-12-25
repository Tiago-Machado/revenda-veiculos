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
    E3 --> E4["Venda cancelada"]
    E4 --> E2
    E4 --> E3
    classDef evento fill:#ffb74d,stroke:#e65100,color:#000
    class E1,E2,E3,E4 evento
```

A edição é opcional e pode ocorrer várias vezes. Uma venda cancelada devolve o
veículo à condição de à venda, e ele pode ser editado ou vendido de novo.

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
    G -.-> X["Já vendido, CPF, data ou desconto inválido"]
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

## Fluxo 4: cancelar venda

```mermaid
flowchart LR
    A["Vendedor"] --> C["Cancelar venda"] --> G["Veículo"] --> E["Venda cancelada"]
    E --> P["Registrar data e motivo no histórico"]
    E --> L["Veículos à venda"]
    G -.-> X["Não vendido, sem motivo ou fora do prazo"]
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
| Como distinguir dois carros iguais? | Placa única entre os veículos à venda |
| E se dois vendedores venderem o mesmo carro juntos? | O banco trava o veículo durante a venda |
| O preço da venda pode mudar depois? | Não, ele é gravado no momento da venda |
| O vendedor pode negociar o preço? | Sim, com desconto de até 10% |
| E se o comprador desistir? | A venda pode ser cancelada em até 7 dias, com motivo |
| Um veículo vendido pode voltar à loja? | Sim, como novo cadastro, com histórico próprio |
| E se ele voltou e a venda antiga for cancelada? | O cancelamento é recusado, pois a placa já está à venda |

## Dos eventos ao código

| Evento | Método | Registro no histórico |
|---|---|---|
| Veículo cadastrado | `Veiculo.cadastrar` | `CADASTRO` |
| Veículo editado | `Veiculo.editar` | `EDICAO` |
| Veículo vendido | `Veiculo.vender` | `VENDA` |
| Venda cancelada | `Veiculo.cancelar_venda` | `CANCELAMENTO` |
