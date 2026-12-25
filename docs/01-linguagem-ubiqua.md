# Linguagem Ubíqua

| Termo | Significado | No código |
|---|---|---|
| Veículo | Automóvel que a loja oferece ou já vendeu | `Veiculo` |
| Placa | Identificação única do veículo | `Placa` |
| Preço | Valor pedido pelo veículo, em reais, maior que zero | `preco` |
| À venda | Situação do veículo disponível para compra | `StatusVeiculo.A_VENDA` |
| Vendido | Situação do veículo já comprado | `StatusVeiculo.VENDIDO` |
| Vendedor | Funcionário que cadastra, edita e vende veículos | (ator) |
| Comprador | Pessoa que compra o veículo, identificada pelo CPF | `cpf_comprador` |
| CPF | Documento do comprador, com dígitos verificadores válidos | `CPF` |
| Venda | Registro da compra: CPF, data e preço de venda | `Venda` |
| Preço de venda | Valor fechado com o comprador, com desconto de até 10% | `preco_venda` |
| Desconto | Diferença entre o preço anunciado e o preço de venda | `DESCONTO_MAXIMO` |
| Cancelamento | Desfaz a venda e devolve o veículo à condição de à venda | `cancelar_venda` |
| Histórico | Todas as datas de cadastro, edição, venda e cancelamento do veículo | `RegistroHistorico` |

## Regras de negócio

1. Todo veículo cadastrado começa **à venda**.
2. Não podem existir dois veículos à venda com a mesma placa.
3. Só um veículo **à venda** pode ser editado ou vendido.
4. Um veículo vendido não pode ser vendido de novo, a não ser que a venda seja cancelada.
5. A data da venda não pode estar no futuro nem ser anterior ao cadastro.
6. Cadastro, edição, venda e cancelamento geram um registro no histórico.
7. As listagens são ordenadas do menor para o maior preço. Nos vendidos, vale o preço de venda.
8. O desconto máximo é de 10%, e a venda não pode superar o preço anunciado.
9. A venda pode ser cancelada em até 7 dias, com motivo obrigatório.
10. Um veículo vendido que volta à loja é um novo cadastro, com histórico próprio.
