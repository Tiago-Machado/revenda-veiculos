# Linguagem Ubíqua

| Termo | Significado | No código |
|---|---|---|
| Veículo | Automóvel que a loja oferece ou já vendeu | `Veiculo` |
| Placa | Identificação única do veículo | `Placa` |
| Preço | Valor pedido pelo veículo, em reais, maior que zero | `preco` |
| À venda | Situação do veículo disponível para compra | `StatusVeiculo.A_VENDA` |
| Vendido | Situação final do veículo já comprado | `StatusVeiculo.VENDIDO` |
| Vendedor | Funcionário que cadastra, edita e vende veículos | (ator) |
| Comprador | Pessoa que compra o veículo, identificada pelo CPF | `cpf_comprador` |
| CPF | Documento do comprador, com dígitos verificadores válidos | `CPF` |
| Venda | Registro da compra: CPF, data e preço de venda | `Venda` |
| Preço de venda | Preço do veículo no momento da venda | `preco_venda` |
| Histórico | Todas as datas de cadastro, edição e venda do veículo | `RegistroHistorico` |

## Regras de negócio

1. Todo veículo cadastrado começa **à venda**.
2. Não podem existir dois veículos com a mesma placa.
3. Só um veículo **à venda** pode ser editado ou vendido.
4. Um veículo só pode ser vendido uma vez.
5. A data da venda não pode estar no futuro nem ser anterior ao cadastro.
6. Cadastro, edição e venda geram um registro no histórico.
7. As listagens são ordenadas do menor para o maior preço.
