# Drenesse: histórico do estudo dos sábados (fechar/abrir e rodízio com 50% da equipe)

Resumo feito a partir do histórico da conversa (29/09 a 23/10/2026). Só entra o que está registrado nas mensagens. Os temas de descontos, validade de planos, contrato, custo da drenagem e sociedade ficaram de fora, exceto quando tocam no sábado.

Unidades: Petrópolis, Lagoa Nova, Capim Macio e Norte Shopping (no roteiro da superior, "Zona Norte"). A Laser aparece só na primeira planilha. Há também 1 escritório (administrativo, vendedoras e estagiários).

Período analisado: os **13 sábados de 04/07 a 26/09/2026**, com dados do Belle Software (API).

---

## A) Linha do tempo

### 29/09/2026: levantamento inicial dos sábados
- **Pedido:** lista das consultas de 26/09 em Lagoa Nova (atendidas, faltas, desmarcadas).
- **Entregue:** 26/09 em Lagoa Nova teve 31 atendidas, 8 faltas e 54 desmarcadas.
- **Pedido (12:42):** "calcule e crie uma tabela de excel com os clientes atendidos e os serviços ofertados e o preço faturado por cada serviço e o total no dia. Crie uma tabela com os sábados dos últimos 90 dias e com espaço para acrescentar as outras unidades. Também deixe em observação quantos faltas ocorreram."
- **Entregue (13:02):** planilha com Lagoa Nova nos 13 sábados: 453 atendimentos, R$ 39.785,62 e 111 faltas.
  - Abas: Resumo, Atendimentos, Faltas e Por Serviço.
  - Regra do valor: sessão de plano = preço final do plano ÷ sessões; avulso = venda do mesmo dia; avulso sem venda = R$ 0.
  - O script `belle_sabados.py` foi para a branch `claude/belle-software-api-0zipdd`.
- **Pedido (13:21):** "puxa os dados das outras unidades também".
  - **Entregue (13:28):** as 5 unidades preenchidas. Total: 1.430 atendimentos, R$ 136.659,85 e 374 faltas.
- **Pedido (13:40):** com a planilha "CLASSIFICAÇÃO POR UNIDADE E FUNÇÃO", listar os custos de operar aos sábados (folha, benefícios, operacional, imóvel, custo total por unidade).
  - **Resposta:** quem atende aos sábados por unidade, uma proposta de cálculo (valor-hora = salário ÷ 220) e uma lista de perguntas para o usuário.
- **Pedido (22:07):** "só coloque os planos que tenham o status aprovado e verifique se as parcelas foram pagas. Faça isso em ambas tabelas, as dos sabados e a de setembro".
  - **Entregue:** a planilha dos sábados caiu para R$ 135.188,73.
- **Pedido (22:12):** "só desconte as parcelas vencidas e não pagas".
  - **Entregue:** a planilha dos sábados ficou em **R$ 135.190,38**.

### 01/10/2026: aba "Sábados" no relatório HTML de auditoria
- **Contexto dado pelo usuário (13:20):** "comecei pedindo para você os dados dos sábados porque eu estava querendo saber se seria viável abrir as clínicas nesses dias". Ele destacou 26/09:
  - Petrópolis atendeu 21 clientes e faturou R$ 7.173,62;
  - Norte Shopping atendeu 24 e faturou R$ 859;
  - o maior ticket médio do sábado foi o do Crioturbo Harmonização Completa.
- **Pedido (14:44):** "No HTML, crie uma aba (sem mexer nas desenvolvidas) sobre os dados que conseguimos sobre o Faturamento dos Sabados [...] Além disso, faça uma comparação dos sábados com os outros dias da semana antecedente a ele dos últimos 90 dias. Também compare com a média de segunda a sexta antecedente ao sábado comparado (ex: sábado do dia 26/09, comparar com média da semana dos dias 21/09 a 25/09)".
- **Entregue (14:56):** abas "Sábados" e "Validade dos planos" no relatório https://claude.ai/artifact/TZiv3LFtGRrUFKtC8QoKiQ.
  - Totais: 4 unidades, R$ 134.112,25 e 1.389 atendimentos.
- **16:02:** o usuário adiou os custos dos sábados ("amanhã voltamos para o levantamento dos custos dos sábados").

### 02/10/2026: projeto de viabilidade e relatório v1/v2
- **Pedido (13:48), com o `Roteiro_Abertura_Sabados.pdf` da superior:** "o intuito do projeto é saber se é viável ou não para a empresa abrir as clínicas aos sábados".
  - Levantar faturamento, atendimentos, faltas e serviços por unidade, e comparar com a semana anterior.
  - O usuário pediu: "por enquanto só quero que você levante esses dados, não precisa me mostrar".
- **Resposta:** dados levantados e roteiro analisado. A assistente alertou que **as 4 unidades já atendem aos sábados**, então a pergunta real seria manter, ampliar ou avaliar se o sábado se paga.
- **Pedido (14:35):** o usuário mandou a CLASSIFICAÇÃO_1, o Gerenciamento_Colaboradores_RH e um PDF de folha de ponto (Zorya). Definições dele:
  - "o intuito é avaliar se o sábado se paga";
  - "número de salas não é usado";
  - "na taxa de ocupação, compare a maior quantidade de atendimentos realizados em um único dia na unidade nos últimos 90 dias e use isso como 'ocupação máxima'".
  - Pediu também os nomes de quem trabalha aos sábados, para levar ao financeiro.
- **Resposta:**
  - O PDF cobre só julho e um único CNPJ.
  - O sábado (4h) já faz parte da jornada de 44h, então não é hora extra.
  - Lista de quem trabalha aos sábados por unidade e tabela de ocupação máxima.
- **Pedido (14:42):** "Acho melhor você ver quem trabalhos aos sábados no belle, na área de agendamentos e depois comparar com os dados que tem na folha. na folha eu queria que você visse a quantidade de hora extra que cada menina fez aos sábados para fazer o cálculo".
  - **Entregue:** planilha **Sabados_Equipe_Hora_Extra.xlsx** (cruzamento Belle × ponto e hora extra de julho).
- **Pedido (15:01):** o usuário enviou o `salário_2026.xlsx`, a última folha paga, em valor líquido: "as funcionárias que não estiverem ai você desconsidera". Perguntou: "CASO FECHE NOS SÁBADOS, AS ESTETICISTAS FICARÃO COM 4 HORAS A MAIS DE TRABALHO. O QUE FAZER? PONTO DE VISTA LEGALMENTE E COMO REALOCAR ESSE TEMPO DELAS?"
  - **Resposta:** opções legais e dados de horário e produtividade, com a sugestão de um caminho intermediário (rodízio). A planilha foi atualizada com a folha.
- **Pedido (15:15):** "monte o relatório completo sem erros. valores que não temos, você pode usar aproximado (por exemplo salário de ASG). coloque lado a lado as três situações e também mostre qual é a mais vantajosa [...] lembre-se de explicar bem como chegou em tal número, pois os relatórios anteriores você botou muitos dados mas pouco texto".
  - **Acréscimos do usuário:** "há 4 unidades + 1 escritório no qual fica a parte administrativa, as vendedoras e estagiários" e "o escritório irá continuar aberto aos sábados independente do estudo".
- **Entregue (15:50): relatório v1**, https://claude.ai/artifact/TFQz2TEEw4DCWSVJGN72B4.
  - Decisão: "manter os sábados abertos", com o Norte Shopping como exceção (fechar, se o contrato permitir, ou fazer rodízio).
  - A frase "A manhã de sábado é o horário mais cheio da semana nas três unidades de rua" foi ajustada, porque só é exata em Lagoa Nova.
- **Pedido (16:18):** "Aqui, quais dados estimados você se refere?" (com print).
  - **Entregue: v2** (mesmo link). A seção 1 foi reescrita e ganhou o quadro "Medido nos dados × Estimado".
- **Pedido (16:22):** "Se essa pesquisa for feita, te ajuda?" (pesquisa com clientes do roteiro).
  - **Resposta:** sugestão de pesquisa reformulada, com 3 perguntas, enviada às 530 clientes de sábado.
- **Pedido (16:28):** "monte uma mensagem pequena de umas 4 linhas para eu mandar para a minha chefe resumindo o que fizemos e o resultado. Também diga que foram usados dados estimados pois vimos que é indiferente, que vale a pena deixar as clinicas abertas de todo jeito".
  - **Entregue:** mensagem de 4 linhas. O Norte Shopping ficou como exceção para não contradizer o relatório.

### 06/10/2026: virada para fechar com a escala 5x2 (v3 a v6) e o Norte em rodízio
- **Pedido (11:36):** "meu chefe está pensando mais em não abrir aos sábados do que abrir (com exceção do Norte Shopping, o qual vamos fazer o rodízio [...]). esse pensamento vem devido à alteração da escala de trabalho para a 5x2."
  - Destrinchar a importância das clientes de sábado pelo ticket médio.
  - Comentar atendimentos × ticket por unidade ("petrópolis teve o menor número de atendimentos, porém, teve um faturamento bem alto [...] lagoa nova teve mais atendimentos e menor faturamento").
  - Correção do usuário: "não falta cliente, mas sim esteticistas nesses horários para atender, desse modo, aquela nossa ideia de realocar as esteticistas do sábado para esses horários é uma ideia acertada."
- **Entregue (12:11): v3**, mesmo link.
  - Avalia a 5x2: fechar as 3 unidades de rua e fazer rodízio no Norte.
  - Texto das pontas corrigido ("falta esteticista, não cliente").
  - Nova seção 2 (atendimentos e ticket por unidade) e nova seção 3 (importância das clientes pelo ticket).
  - Explicada a diferença de R$ 86,67 em Lagoa Nova: uma sessão de 04/07 que a planilha antiga deixou em R$ 0.
- **Pedidos (13:40 a 14:08): contas a pagar das 4 unidades.**
  - Respostas do usuário às perguntas sobre Petrópolis: comissão "sim, está em anexo as metas e bonificaçõess"; Bosque das Palmeiras "pode tirar. é outra coisa"; DOIS A "pode tirar. considere só os ultimos 90 dias"; frutas "provavelmente sim".
  - Regra: "leve em consideração as contas dos últimos 90 dias" e "Tudo que for 'Bosque' ou 'Bosque das Palmeiras' pode desconsiderar."
  - Comissão de 7%: "sim, se isso for uma média do quanto elas fazem nos sábados". A assistente confirmou a média ponderada de cerca de 6,7%.
- **Pedido (14:26):** "Na unidade do Norte Shopping lembre que não vamos fechar. iremos realizar o rodízio de funcionárias." Também: "inicialmente, fechar somente uma ou duas unidades (lagoa nova, petrópolis ou capim macio) e remanejar os atendimentos dos sábados para a que ficar aberta. Fechar a que fatura menos e deixar aberta a que fatura mais e tem mais atendimento. Acrescente esse cálculo também."
  - **Entregue (14:42): v4**, mesmo link.
    - Nova seção 7 com a opção de fechar 1 ou 2 unidades.
    - Custos medidos nas contas dos últimos 90 dias.
    - Comissão de 7%.
    - Norte só com rodízio.
- **Pedido (14:56):**
  - Sobre o item 4 (captação): "Um plano vendido no sábado (pelo escritório), não necessariamente esse pessoa irá ser atendida no sábado, ela pode ser atendida em dia de semana. ou estou errado?"
  - "'O que mudou nesta versão': tire essa aba"
  - "Não consigo ler tudo até o final. Está muito grande. [...] Tente resumir mais, sem perder os pontos e indicadores importantes"
  - **Entregue (15:03): v5 enxuta**, mesmo link.
    - Caixa "O que mudou nesta versão" removida.
    - Página principal de cerca de 10.600 para cerca de 1.500 palavras, com 5 anexos recolhíveis.
    - Perda de captação recalculada (cerca de 26% central).
    - Nova recomendação: fechar Petrópolis primeiro e Capim Macio depois de 3 meses, mantendo Lagoa Nova aberta.
- **Pedido (15:23):**
  - "No título tire: 'escala 5x2' e deixe só: 'Estudo de viabilidade dos sábados'"
  - "tire: 'A ideia de fechar vem da escala 5x2, e não de prejuízo.'"
  - "5. A maioria das clientes novas consegue vir na semana.: tire a frase ', e não metade'"
  - "Também acrescente um anexo sobre o rodízio no Norte Shopping. Falando como é atualmente, com quantas funcionárias, o custo de lá e compare com a nova situação com rodízio"
  - **Entregue (15:26): v6**, mesmo link.
    - Título "Estudo de viabilidade dos sábados" e linha superior "Drenesse · outubro de 2026".
    - As duas frases removidas.
    - **Novo anexo C (rodízio no Norte Shopping).** Os anexos seguintes viraram D (cenários alternativos), E (pontas do dia útil) e F (lei).
- **Pergunta (15:44):** "Certeza que o rodízio melhora o resultado do Norte só em R$ 117 por mês? Achei uma economia tão baixa".
  - **Resposta:** confirmou os +R$ 117 e explicou por que o valor é baixo. Sugeriu que o ganho maior estaria no tamanho da equipe.
- **Pedido (15:55):** "Será que é possível desligar uma esteticista da unidade do norte shopping ? As outras dão conta de todos atendimentos? faça esses cálculos. não precisa adicionar ao relatório, só me mostre aqui".
  - **Resposta só no chat:** dá para fazer nos dias úteis, mas fica no limite nas férias e no sábado com rodízio. A opção mais segura é não repor a próxima que sair. O relatório não foi alterado.

### 07/10/2026: dúvidas sobre os números (só no chat)
- "Se os sábados se pagam (Nas unidades de rua, ele deixa +R$ 18.733 por mês depois de todos os custos), porque é mais vantajoso fechar petropolis e capim macio e deixar lagoa nova aberta?"
  - Resposta com a tabela por unidade. O ganho de fechar Petrópolis e Capim Macio é quase empate e só se justifica por motivo operacional (5x2).
- "então, tirando a ideia da escala 5x2, hoje é mais vantajoso deixar as 3 abertas? do que só lagoa nova"
  - Resposta: sim. Manter as três é a opção mais segura.
- "Esses R$565 a mais [...] é além dos R$ 18.733?"
  - Resposta: sim, é a mais sobre o lucro total de hoje, que já inclui os R$ 18.733. Não é uma soma de dois ganhos do sábado.

### 08/10/2026: decisão do chefe e relatório do rodízio de 50%
- **Pedido (14:32):** "Meu chefe chegou a uma ideia e quer implementar. Ele disse que quer reduzir em 50% a capacidade das 4 unidades aos sábados. Isso é, uma esteticista vem um sábado sim e outro não, reduz os agendamentos e remarca para a semana. metade dos horários e equipes. Também temos que ver a questão das recepcionistas e ASG, se pode suportar isso. Monte um relatório completo de viabilidade desse novo plano."
- **Entregue (14:50): relatório do rodízio v1**, https://claude.ai/artifact/AnhSK5Cs1yWKSUcPug5JBj.
  - Conclusão: "dá para fazer, mas o ganho em dinheiro é pequeno".
  - Usou os agendamentos já marcados para os próximos 8 sábados.
- **Pedido (15:14):** "Tire esse 'Dá para fazer', pois já é uma decisão acertada. E tire também de todo relatório que o ganho é pequeno ou algo do tipo, pq o intuito desse rodízio é motivar mais as esteticistas dando um dia de folga."
  - **Entregue (15:15): v2**, mesmo link.
    - O quadro virou "Recomendação": "Começar por Lagoa Nova e Norte Shopping em 07/11 e levar o rodízio para Capim Macio e Petrópolis depois de quatro sábados."
    - O texto de abertura começa pelo objetivo: "Cada esteticista passa a ter um sábado de folga a cada dois, sem mudar o salário."
    - Saíram todas as menções a "ganho pequeno": o primeiro motivo virou "O salário não muda", Capim Macio ficou "Resultado de +R$ 45" e Petrópolis ficou "o resultado fica praticamente igual ao de hoje".
    - "Perda que zera o ganho" virou "Limite de perda".
    - Saiu a seção inteira "Comparado às outras opções".
    - Ficou em "Premissas" a nota de que o rodízio aparecia com +R$ 612 no estudo anterior.

### 08 e 09/10/2026: sábado no contrato e na apresentação de validade
- No parecer sobre o contrato (08/10), a assistente comentou a Cláusula 4: "Com o rodízio dos sábados, vale oferecer horários na semana e guardar o registro."
- No item 4 dos pontos para a gerência, propôs definir "horário razoável" com o texto: "a preferência do CONTRATANTE por dia ou horário específico, inclusive o sábado, não caracteriza indisponibilidade". O motivo dado foi "com o rodízio, o sábado terá metade dos horários".
- Esse item está no documento "Alterações no Contrato", https://claude.ai/artifact/L9v2wWCPJ7dhQ82sXT49wB.

### 23/10/2026: pedido atual
- "Voltando um pouco para o conteúdo sobre o rodízio aos sábados. Crie um Repositório no pedrovictorferreira089-create resumindo tudo que fizemos sobre o Sábado com metade da equipe, todas as alterações e como está no momento. Irei iniciar uma conversa em outro chat para dar continuidade para essa demanda."

### 23/10 a 12/11/2026: custos reais e v3 do relatório do rodízio (novo chat)
- **Pergunta:** "Os impostos e insumos reais eu já não havia lhe passado?"
  - **Resposta:** não com valor real. O modelo usava insumos de 10% e impostos e taxas de 12%, ambos estimados.
- **Enviado (link do Drive):** backups do GestãoClick de 18/09/2026 (admin, estoque e as 4 unidades).
  - **Insumos medidos:** 4,5% do valor atendido (Petrópolis 4,6%, Lagoa Nova 4,3%, Capim Macio 4,0%, Norte 6,2%).
  - A conta usa as transferências do estoque da DOIS A sem cápsulas e chá, que são revenda, mais as compras diretas de insumo, de ago/25 a jul/26.
  - Os backups não têm o imposto mensal: a guia do Simples só aparece em out/25 e jan/26, além de um parcelamento antigo de R$ 4.140 por unidade.
- **Informado pelo usuário:** "alíquota efetiva do Simples por CNPJ: considere 13% (ISS)". Mandou também:
  - as tabelas de taxas da maquininha (POS e link);
  - a planilha com as operações reais de ago-set/26 (5 CNPJs, dois em Lagoa Nova);
  - a regra: "Nós só trabalhamos com até 12x sem juros".
  - **Taxa efetiva medida:** 10,8% do vendido no cartão, porque mais de 80% do valor é parcelado em 7 a 12 vezes.
  - **Peso no faturamento:** o cartão é cerca de 80% dos recebimentos, então a taxa fica em 8,7% do faturado. O Pix foi considerado sem taxa.
- **Nova margem:** 66,7% (100 − 7 de comissão − 13 de imposto − 8,7 de cartão − 4,5 de insumos), de 65,7% no Norte a 67,3% em Capim Macio.
  - Com margem menor, cada cliente perdida custa menos e o rodízio melhora.
  - **Resultados:** 4 unidades +R$ 435 (de −R$ 1.504 a +R$ 1.205); Lagoa Nova + Norte +R$ 369; sem compensar as 4 h, −R$ 820; limite de perda de 22%.
  - **Por unidade:** Petrópolis +R$ 5, Lagoa Nova +R$ 242, Capim Macio +R$ 61, Norte +R$ 127.
- **Pedido (12/11):** "pode atualizar o relatório e o repositório. Também me mande todos materiais que criamos sobre (atualizados), para eu apresentar para meu chefe". O usuário informou que o rodízio **ainda não começou**.
- **Entregue (12/11): v3 do relatório** (mesmo link), com:
  - margem real por unidade;
  - nova seção de premissas sobre os custos;
  - agenda consultada no Belle em 12/11, com os sábados de 14/11 a 02/01 (21/11 é feriado em Natal);
  - novo cronograma:
    - turmas e acordo até 20/11;
    - comunicar a equipe em 23/11;
    - remarcações de 23/11 a 04/12;
    - primeiro sábado em Lagoa Nova e no Norte em 05/12;
    - avaliação em 29/12;
    - Capim Macio e Petrópolis a partir de 09/01/2027.
  - Na agenda nova, 77% das clientes marcadas já vêm em dia útil (eram 83%). O texto passou de "Quase todas essas clientes já vêm na semana" para "A maioria dessas clientes já vem na semana".
  - Arquivos: PDF do relatório e a planilha `Custos_Reais_Margem_Drenesse.xlsx` (margem, maquininhas, insumos e o comparativo antes × agora).
- **Pedido (12/11):** "Confira realmente na agenda do Belle se a quantidade de esteticistas e supervisoras nos sábados estão corretas. Pegue os últimos 8 sábados para comparar."
  - Conferência feita de 19/09 a 07/11. Em 03/10 todos os agendamentos foram desmarcados, então o dia ficou fora.
  - **Por sábado, em média:** Petrópolis 4,7 esteticistas + 1,1 sênior; Lagoa Nova 9,7 + 1,0; Capim Macio 7,9 + 1,4; Norte 6,9 + 1,0. Total de 33,7 pessoas, contra 33,6 na base de jul–set.
  - Os cargos vieram da planilha "CLASSIFICAÇÃO POR UNIDADE E FUNÇÃO" (aba CLASSIFICAÇÃO) e da "Gerenciamento Colaboradores RH" (aba Férias).
  - As supervisoras comerciais não aparecem na agenda do Belle.
- **Regra definida pelo usuário:** "As supervisoras (sênior e comercial) entram no rodízio, mas a clínica não pode ficar sem elas aos sábados [...] se for só uma não faz, pois tem que ter supervisora aos sábados."
  - Com a regra, ficam cerca de 18,6 pessoas por sábado no rodízio, em vez de 16,8.
  - O resultado estimado muda menos de R$ 15 por mês (cerca de +R$ 426 em vez de +R$ 435). Os números do relatório foram mantidos.
  - O texto "Montar as turmas A e B" passou a trazer a regra, e as premissas ganharam a nota da conferência.

---

## B) Decisões tomadas e premissas

### Decisões e definições do usuário e do chefe
1. **O objetivo inicial era** "saber se é viável ou não para a empresa abrir as clínicas aos sábados". Depois o usuário redefiniu: "o intuito é avaliar se o sábado se paga".
2. **O escritório continua aberto aos sábados**, independentemente do estudo, e fica fora da conta.
3. **Ocupação máxima** = maior número de atendimentos num único dia da unidade nos últimos 90 dias. Número de salas não é usado.
4. **Valores que faltam podem ser aproximados** (por exemplo, o salário de ASG).
5. **Folha:** vale a última folha paga (líquida). Quem não está nela é desconsiderado.
6. **Contas a pagar:** só as dos últimos 90 dias (vencimento de 21/06 a 18/09). Ficam fora tudo que é "Bosque" ou "Bosque das Palmeiras" e as retiradas da DOIS A. As frutas da equipe contam no sábado.
7. **As esteticistas recebem comissão**, conforme a política de metas e bonificações. A comissão central é de 7%, a média ponderada das vendas do sábado (cerca de 6,7%).
8. **Pontas do dia útil:** segundo o usuário, falta esteticista, e não cliente. Realocar as esteticistas do sábado para as pontas é "uma ideia acertada".
9. **06/10, primeira direção do chefe:** inclinação a não abrir aos sábados, por causa da mudança para a **escala 5x2**. O Norte Shopping seria exceção, com rodízio.
10. **Norte Shopping não fecha:** "iremos realizar o rodízio de funcionárias".
11. **Ideia do usuário:** fechar inicialmente 1 ou 2 unidades de rua e remanejar o sábado para a que ficar aberta.
12. **Decisão final do chefe (08/10):** reduzir em **50% a capacidade das 4 unidades aos sábados**.
    - Cada esteticista trabalha um sábado sim, outro não.
    - Os agendamentos são reduzidos e remarcados para a semana: metade dos horários e das equipes.
    - O usuário chamou isso de "decisão acertada".
13. **O objetivo do rodízio não é financeiro:** "o intuito desse rodízio é motivar mais as esteticistas dando um dia de folga". Por isso o relatório não pode dizer "dá para fazer" nem que o ganho é pequeno.
14. O usuário não trabalha aos sábados. Isso foi dito no plano de descontos, ao remarcar uma reunião que caía em 10/10.

### Premissas do modelo (registradas nas respostas)
- **Jornada:** o sábado de 4h (08h–12h; no Norte, 10h–14h ou à tarde) faz parte da jornada de 44h. Fechar não reduz salário: as 4h vão para a semana.
- **Opções legais (CLT)**, com a ressalva de validar com a contabilidade ou o jurídico:
  - redistribuir as 4h de segunda a sexta (8h48 por dia), pela compensação do art. 59 e da Súmula 85 do TST, com limite de 10h por dia;
  - reduzir para 40h mantendo o salário;
  - reduzir jornada e salário, só por acordo ou convenção coletiva.
  - Não dá para lançar as horas como dívida no banco de horas. Estagiárias têm limite de 6h por dia e 30h por semana.
- **Economia ao fechar ou folgar:** só vale-transporte, hora extra e energia/água. Salário não.
- **Margem por atendimento:** de 68% na v1 (comissão 10%, insumos 10%, impostos e taxas 12%) para **71%** a partir da v4 (comissão 7%, insumos 10%, impostos 12%).
- **Encargos:** 29% (Simples), mais 17% de reflexo no DSR sobre a hora extra.
- **Hora extra:** horas × (salário-base ÷ 220) × 1,5, com base na folha de ponto de julho. Estagiárias ficam sem valor.
- **Fator mensal:** 52/12 = 4,33 sábados por mês.
- **Taxas de perda de clientes se o sábado fechar** (otimista / central / pessimista):

  | Grupo | Otimista | Central | Pessimista |
  |---|---|---|---|
  | Clientes que também vêm em dia útil | 5% | 15% | 30% |
  | Só vêm no sábado, com histórico em dia útil no último ano | 30% | 50% | 70% |
  | Só vêm no sábado, sem histórico | 60% | 80% | 100% |
  | Clientes novas (captação) | 30% | 50% | 80% |

  Na v5, a perda de captação passou a seguir o comportamento real das clientes: cerca de 26% central, faixa de 14% a 44%.
- **Preenchimento das pontas do dia útil** com as horas do sábado: 80% central, testado de 50% a 100%.
- **Fechar 1 ou 2 unidades:** 50% das clientes que deixariam de vir aceitam ir à unidade aberta (testado com 30% e 70%).
- **Rodízio:** quem folga compensa as 4h na semana, com acordo de compensação. No Belle fica aberta só a agenda da turma do dia. Clientes novas ficam garantidas no sábado, e as clientes antigas vão para a semana.
- **Valores estimados**, que a assistente pediu para confirmar com o Financeiro:
  - comissão (depois 7%), insumos de 10% e impostos de 12%;
  - encargos de 29%;
  - energia (estimada em R$ 15 por hora aberta, depois trocada pelas contas reais);
  - taxas de perda de clientes;
  - recepção de Lagoa Nova (2 pessoas por 4h), que não está no ponto;
  - hora extra das sêniores, contada como zero.

---

## C) Números-chave (versão mais recente indicada)

### Faturamento dos 13 sábados (04/07 a 26/09/2026)
**Planilha Excel, versão final de 29/09** (só planos aprovados; desconta só parcelas vencidas e não pagas):

| Unidade | Atendimentos | Faturado | Faltas |
|---|---|---|---|
| Petrópolis | 243 | R$ 35.259,62 | 61 |
| Lagoa Nova | 453 | R$ 39.153,43 | 111 |
| Capim Macio | 408 | R$ 48.330,30 | 93 |
| Norte Shopping | 285 | R$ 11.282,23 | 99 |
| Laser | 41 | R$ 1.164,80 | 10 |
| **Total** | **1.430** | **R$ 135.190,38** | **374** |

O total da planilha mudou duas vezes:
- primeira versão: R$ 136.659,85;
- depois da regra de planos aprovados: R$ 135.188,73;
- depois da regra das parcelas vencidas: R$ 135.190,38.

**Base do relatório: 4 unidades, sem Laser, com a correção das parcelas repetidas:**
- **R$ 134.112,25** faturados, **1.389 atendimentos**, 1.035 clientes atendidos (soma por dia), **364 faltas (20,8%)** e ticket médio de R$ 96,55.
- Lagoa Nova no relatório: R$ 39.240,10. São R$ 86,67 a mais que no Excel, por uma sessão de 04/07.

| Unidade | % do faturado | Ticket sábado | Ticket dia útil | Taxa de faltas | Sábado × dia útil |
|---|---|---|---|---|---|
| Capim Macio | 36% | R$ 118,46 | R$ 89,50 | 18,6% | −30% |
| Lagoa Nova | 29% | R$ 86,62 | R$ 80,54 | 19,7% | −44% |
| Petrópolis | 26% | R$ 145,10 | R$ 82,71 | 20,1% | −25% |
| Norte Shopping | 8% | R$ 39,59 | R$ 69,09 | 25,8% | −64% |

**Sábado comparado com a semana:**
- Em média, um sábado fatura 61% de um dia útil (R$ 10.316 contra R$ 16.810).
- Só o sábado 05/09 superou a média de segunda a sexta.
- O ticket de sábado em Capim Macio é 32% maior que o dos dias úteis.

**Serviços no sábado:**
- Crioturbo Harmonização Completa: 35% do faturado, com 26 sessões.
- Drenagem Método Drenesse: 23%, com 505 sessões.
- Todo o Crioturbo: R$ 56.281,71, ou 42% do faturado, vindo de 36 clientes.

**Mix por unidade:**
- **Petrópolis:** o Crioturbo é 7% dos atendimentos e 57% do faturado.
- **Lagoa Nova:** a Drenagem é 49% dos atendimentos e o Crioturbo, 25% do faturado.
- **Capim Macio:** o Crioturbo é 14% dos atendimentos e 55% do faturado.
- **Norte Shopping:** 41% dos atendimentos de sábado não têm valor (na v6, "49% não têm valor").

**Horário e equipe por sábado:**
- Petrópolis, Lagoa Nova e Capim Macio: das 8h às 12h.
- Norte Shopping: horário do shopping, das 10h às 22h.
- Profissionais por sábado, em média: Petrópolis cerca de 7, Lagoa Nova cerca de 11, Capim Macio cerca de 8 e Norte cerca de 7 (7,4 no anexo C).

**Ocupação máxima (maior dia nos 90 dias):**

| Unidade | Maior dia | Média por sábado |
|---|---|---|
| Petrópolis | 61 (11/09) | 18,7 |
| Lagoa Nova | 88 (22/09) | 34,8 |
| Capim Macio | 79 (25/09) | 31,4 |
| Norte Shopping | 54 (01/09) | 21,9 |

- Na v1, a agenda do sábado aparecia entre 93% e 105% ocupada nas unidades de rua.
- Ocupação do sábado: Petrópolis 85% e Norte 74%. A semana do Norte tem 65% de ocupação, a menor das quatro.

**Atendimentos por profissional por hora (sábado com 4h, dia útil com 8h):**

| Unidade | Sábado | Dia útil |
|---|---|---|
| Petrópolis | 0,69 | 0,62 |
| Lagoa Nova | 0,79 | 0,61 |
| Capim Macio | 0,94 | 0,77 |
| Norte Shopping | 0,74 | 0,56 |

- Entre 8h e 12h, o sábado tem de 25% a 47% mais atendimentos por hora do que a média dos dias úteis no mesmo horário.
- Depois das 17h, nos dias úteis, ficam 2 de 6 esteticistas em Petrópolis, 4 de 9 em Lagoa Nova e 2 de 6 em Capim Macio (só 1 às 18h).

### Quem vem no sábado

| Tipo de cliente | Clientes | Atendimentos | Faturado | % |
|---|---|---|---|---|
| Antigas que também vêm em dia útil | 273 | 903 | R$ 92.219 | 69% |
| Antigas que só vêm no sábado | 59 | 131 | R$ 6.163 | 5% |
| Novas | 198 | 355 | R$ 35.731 | 27% |
| **Total** | **530** | **1.389** | **R$ 134.112** | 100% |

- **Ticket no sábado por tipo:** mista R$ 102,12; nova R$ 100,65; só sábado com histórico R$ 55,85; só sábado sem histórico R$ 33,66. O dia útil fica em R$ 81,64.
- **Concentração:**
  - as 94 clientes com ticket de R$ 100 ou mais fazem 62% do faturado;
  - os 5% de clientes que mais faturam (26) fazem 43,5%.
- **Antes de separar as clientes novas (02/10):** 166 de 530 clientes só tinham vindo aos sábados.
- **Captação:**
  - 133 clientes fizeram o primeiro atendimento num sábado;
  - 39 planos foram vendidos a clientes novas nos sábados (R$ 90.044); 37 deles foram fechados na unidade;
  - 68% das sessões posteriores dessas clientes foram em dia útil;
  - Lagoa Nova vendeu 15 planos a clientes novas (R$ 42.825);
  - ao todo, 84 planos foram vendidos nos 13 sábados (R$ 156.731).

### Equipe, hora extra e folha
- **Belle × ponto:** 58 profissionais atenderam em pelo menos 1 sábado. 35 delas estão na folha de ponto de julho e 23 não estão (outro CNPJ ou desligadas).
- **Última folha paga:** 79 pessoas, R$ 130.837,09 líquidos.
- **Hora extra nos 4 sábados de julho** (só a parte que passou da escala de 4h; nenhuma hora a 100%):

| Unidade | Pessoas | Hora extra 50% | Valor | Por sábado |
|---|---|---|---|---|
| Petrópolis | 8 | 13h18 | R$ 159,28 | R$ 39,82 |
| Lagoa Nova | 14 | 19h16 | R$ 150,25 | R$ 37,56 |
| Capim Macio | 9 | 15h57 | R$ 218,92 | R$ 54,73 |
| Norte Shopping | 12 | 16h29 | R$ 156,62 | R$ 39,16 |
| Administrativo | 7 | 25h28 | R$ 327,82 | R$ 81,95 |
| **Total** | **50** | **90h28** | **R$ 1.012,88** | **R$ 253,22** |

### Custos de consumo por sábado (contas pagas nos últimos 90 dias, versão de 06/10)

| | Petrópolis | Lagoa Nova | Capim Macio | Norte Shopping |
|---|---|---|---|---|
| Energia | R$ 23,35 | R$ 30,94 | R$ 49,64 | sem conta própria |
| Água | R$ 3,60 | sem conta no período | R$ 9,03 | sem conta própria |
| Lavanderia | R$ 5,38 | R$ 4,98 | R$ 6,55 | R$ 7,51 |
| Frutas da equipe | R$ 12,64 | R$ 14,25 | R$ 14,43 | R$ 16,61 |
| **Total** | **R$ 45** | **R$ 50** | **R$ 80** | **R$ 24** |

- A estimativa anterior era de R$ 75 nas unidades de rua e R$ 180 no Norte.
- No fechamento, só energia e água contam como economia.
- No Norte, os pagamentos ao Partage (aluguel, condomínio, fundo de promoção e cessão de direitos) não mudam com o sábado. A energia de lá foi estimada em R$ 7,67 por hora × 12h.

### Resultados das situações (por mês, comparado com hoje) e como mudaram

**v1 (02/10)**
- A, manter: o sábado deixa +R$ 15.999.
- B, fechar e passar as 4h para a semana: −R$ 9.119 (de −R$ 18.656 a −R$ 2.665).
- C, rodízio com metade das profissionais: −R$ 645 (de −R$ 2.310 a +R$ 505).
- Fechar economiza R$ 5.040 por mês e perde R$ 14.159 de margem.

**v3 (06/10)**
- Fechar as 3 unidades de rua, com as horas nas pontas: cerca de −R$ 5,0 mil. Sem levar as horas para as pontas, cerca de −R$ 9,5 mil.
- Norte em rodízio: +R$ 125. Plano todo: −R$ 4,8 mil.
- Resultado do sábado nas ruas: R$ 17,3 mil.

**v4 (06/10):** resultado do sábado nas ruas de **+R$ 18.733 por mês**.

| Opção | Central | Faixa |
|---|---|---|
| Fechar só Petrópolis | +R$ 40 | −R$ 1.427 a +R$ 589 |
| Fechar Petrópolis e Capim Macio | −R$ 329 | −R$ 4.537 a +R$ 1.253 |
| Fechar Petrópolis e Lagoa Nova | −R$ 1.279 | −R$ 6.520 a +R$ 872 |
| Fechar as três | −R$ 5.796 | −R$ 14.671 a −R$ 1.312 |
| Norte em rodízio | +R$ 117 | — |

**v5/v6 (06/10), números finais do estudo de fechar:**

| Opção | Central | Faixa |
|---|---|---|
| Fechar as três unidades de rua | −R$ 2,0 mil (−R$ 2.031) | — |
| Fechar só Petrópolis | +R$ 297 | pior cenário −R$ 805 |
| Fechar Petrópolis e Capim Macio (Lagoa Nova aberta) | **+R$ 565** | −R$ 2.376 a +R$ 1.597 |
| Fechar Petrópolis e Lagoa Nova | +R$ 21 | — |
| Rodízio nas três unidades de rua | +R$ 495 | — |
| Norte Shopping em rodízio | +R$ 117 | +R$ 1 a +R$ 204 |

**Por unidade, cenário central (07/10):**

| | Petrópolis | Lagoa Nova | Capim Macio |
|---|---|---|---|
| Resultado do sábado hoje | +5.635 | +5.163 | +7.939 |
| Economia ao fechar (VT, hora extra, energia) | +814 | +1.081 | +1.123 |
| Atendimentos perdidos | −1.129 | −1.262 | −1.228 |
| Clientes novas perdidas | −678 | −2.658 | −1.839 |
| Horas do sábado nos picos da semana | +893 | +1.342 | +1.503 |
| **Fechar só essa unidade** | **−100** | **−1.497** | **−441** |
| Fechar com transferência para Lagoa Nova | +296 | — | +265 |

- Sem a escala 5x2 (horas não vão para os picos), fechar Petrópolis e Capim Macio daria cerca de −R$ 640 por mês.
- Com só 30% das clientes migrando para Lagoa Nova, o ganho cai para cerca de R$ 124.

**Pontos de empate citados ao longo das versões:**
- v2: fechar uma unidade de rua só empata se a perda ficar abaixo de 11% a 14% da margem do sábado.
- v3: o fechamento só empata se menos de 17% das clientes novas se perderem (12% em Lagoa Nova).
- v4: "Fechar as três só empata se a perda ficar abaixo de 13%".
- Rodízio de 50%: dá prejuízo se mais de **20%** das clientes remarcadas deixarem de vir. Esse é o "Limite de perda" da versão atual.

### Norte Shopping (anexo C do relatório de viabilidade, v6)
**Hoje, por sábado:**
- Horário das 10h às 22h.
- 7,4 esteticistas, entre as 9 da folha que trabalham aos sábados, com 4h cada (a maioria das 10h às 14h).
- 2 recepcionistas (cerca de 7h40 cada) e 1 ASG (4h).
- 21,9 atendimentos, 72% deles antes das 14h.
- Custo de R$ 823 para um faturado de R$ 868. O resultado é **−R$ 207 por sábado, ou −R$ 897 por mês**.
- Composição do custo: esteticistas R$ 341, recepção e ASG R$ 189, hora extra R$ 72, VT R$ 105, energia R$ 92, lavanderia e frutas R$ 24.

**Com rodízio:**
- 3,7 esteticistas por sábado.
- VT e hora extra das esteticistas de R$ 583 para R$ 292 por mês.
- Margem perdida de R$ 174 (cerca de 7,5 atendimentos por sábado mudam de dia ou horário).
- Resultado de −R$ 780 por mês, ou **+R$ 117**.
- Se as horas sumissem de fato, com redução de jornada e de salário por acordo coletivo, a economia seria de cerca de R$ 855 por mês.

**Desligar 1 esteticista do Norte (análise só no chat):**
- Economia bruta de cerca de R$ 2.665 por mês: PLENA R$ 1.900 + 29% = R$ 2.451, mais VT de R$ 214.
- Economia líquida de cerca de R$ 2.200 a R$ 2.450. A rescisão custa de R$ 3 a 5 mil.
- Nos dias úteis cabe. Com rodízio, o sábado fica com 3 pessoas e cerca de 5 atendimentos que não cabem.
- Recomendação: não repor a próxima que sair.

### Rodízio de 50% nas 4 unidades (relatório AnhSK5Cs1yWKSUcPug5JBj, versão atual)
- **Resultado:** +R$ 369 por mês no cenário central, de −R$ 1.693 a +R$ 1.190.
  - O número anterior, que o chefe já viu, era +R$ 612 (+R$ 495 das ruas e +R$ 117 do Norte).
  - Foi refeito com mais rigor: clientes novas garantidas no sábado e economia de recepção e ASG incluída.
- **Por unidade:**
  - Petrópolis: −R$ 18, "praticamente igual ao de hoje";
  - Capim Macio: +R$ 45;
  - Lagoa Nova e Norte Shopping: juntas dão 93% do ganho com um quarto do risco.
- **Economia de VT e hora extra:** R$ 1.434 por mês.
- **Remarcação:** cerca de 50 atendimentos por sábado vão para a semana, cerca de R$ 22 mil de faturado por mês. 83% das clientes já marcadas para os próximos sábados também vêm em dia útil.
- **Limite de perda:** 20% das clientes remarcadas.
- **Sem compensar as 4h na semana:** −R$ 962 por mês.
- **Recepção e ASG:**
  - basta 1 recepcionista e 1 ASG por sábado nas unidades de rua (Capim Macio já atende 31 clientes por sábado assim);
  - Petrópolis e Lagoa Nova alternam a recepção, e Lagoa Nova também as ASG;
  - no total, de 12 para 9 pessoas por sábado;
  - o Norte mantém 2 recepcionistas, porque abre das 10h às 22h.
- **Cronograma recomendado (v2):** começar por Lagoa Nova e Norte Shopping em **07/11** e levar a Capim Macio e Petrópolis depois de quatro sábados.
  - Na v1 estava "a partir de 12/12, se a perda ficar abaixo de 20%".

---

## D) Relatórios, planilhas e artifacts entregues

| Entrega | Data | Situação |
|---|---|---|
| Planilha de faturamento dos sábados, **Faturamento_Sabados_Drenesse.xlsx** (abas Resumo, Atendimentos, Faltas e Por Serviço; 5 unidades) | 29/09, atualizada 2× no mesmo dia | Última versão: 22:13 de 29/09 (R$ 135.190,38). É a "tabela anterior" que o usuário anexou em 06/10. |
| Script `belle_sabados.py` (branch `claude/belle-software-api-0zipdd`) | 29/09 | Gera a planilha acima. A chave foi tirada do código. |
| Relatório HTML de auditoria com a aba **"Sábados"**: https://claude.ai/artifact/TZiv3LFtGRrUFKtC8QoKiQ | aba criada em 01/10 | Dados de faturamento e comparação com a semana. Não foi mais atualizado para o estudo de viabilidade. |
| **Sabados_Equipe_Hora_Extra.xlsx** (Belle × ponto, hora extra dos sábados de julho) | 02/10, atualizada às 15:04 com a última folha | Válida. Cobre só julho. |
| **Relatório "Estudo de viabilidade dos sábados"** (`viabilidade_sabados.html`): https://claude.ai/artifact/TFQz2TEEw4DCWSVJGN72B4 | v1 e v2 em 02/10; v3, v4, v5 e v6 em 06/10 | **Versão vigente: v6 de 06/10 (15:26)**, com o título sem "escala 5x2" e o anexo C do Norte. As versões anteriores foram substituídas no mesmo link. A conclusão dele (fechar Petrópolis e depois Capim Macio) foi **superada pela decisão do chefe de 08/10** (rodízio de 50% nas 4 unidades). |
| Mensagem de 4 linhas para a chefe | 02/10 | Baseada na v2 ("manter abertas"). Superada pelas decisões seguintes. |
| **Relatório do rodízio de 50% nos sábados**: https://claude.ai/artifact/AnhSK5Cs1yWKSUcPug5JBj | v1 em 08/10 (14:50); v2 em 08/10 (15:15) | **Mais recente e válido para o rodízio: v2**. Recomendação: Lagoa Nova e Norte em 07/11, depois Capim Macio e Petrópolis após quatro sábados. Resultado de +R$ 369 por mês. |
| Documento "Alterações no Contrato": https://claude.ai/artifact/L9v2wWCPJ7dhQ82sXT49wB, também em `Alteracoes_no_Contrato.docx` | 08 e 09/10 | Tema do contrato. Só o item 4 (o sábado não caracteriza indisponibilidade de horário) se liga ao rodízio. |

Arquivos de apoio citados no histórico (scratchpad), que não são entregas ao usuário:
- `viab_modelo.py` e `viab_modelo.json`;
- `gera_rel3.py` e `gera_rel6.py`, `rel3.css` e `rel3.js`;
- `pontas.json`, `captacao.json`, `cp_sabado_4un.json`, `equipe_sabado.json`, `sab_prof.json`, `sabados.json`;
- `desliga_norte.py`.

---

## E) Estado atual e pendências do rodízio

**Estado atual (último registro sobre o tema: 08/10)**
- A decisão do chefe está tomada: rodízio com 50% da capacidade nas 4 unidades aos sábados. Cada esteticista trabalha um sábado sim, outro não, e o salário não muda.
- O objetivo declarado é motivar a equipe com a folga, não o ganho financeiro.
- O relatório do rodízio está na v2 (https://claude.ai/artifact/AnhSK5Cs1yWKSUcPug5JBj), sem "dá para fazer" e sem menções a "ganho pequeno".
- **Proposta de implantação:** Lagoa Nova e Norte Shopping a partir de 07/11, e depois Capim Macio e Petrópolis. **Atualizado em 12/11 (v3):** o rodízio ainda não tinha começado; a nova data é 05/12, com Capim Macio e Petrópolis a partir de 09/01/2027.
- Em 23/10, o usuário pediu para documentar tudo num repositório e continuar o tema em outro chat.

**Pendências e pontos em aberto registrados**
1. **Nota do +R$ 612 em "Premissas":** a assistente perguntou se tirava também ("Se preferir, tiro também"). Não houve resposta.
2. **Validar a compensação das 4h** de quem folga (acordo de compensação, art. 59 da CLT, Súmula 85, limite de 10h por dia) com a contabilidade ou o jurídico. A convenção coletiva pode ter regras próprias.
3. **Configurar a escala e a agenda:** levar as 4h de quem folga para os horários mais cheios da semana e, no Belle, abrir só a agenda da turma do dia. Sem compensar as horas, o resultado passa a −R$ 962 por mês.
4. **Medir a perda real** nas primeiras unidades. O "Limite de perda" é de 20% das clientes remarcadas, e é ele que define a expansão para Capim Macio e Petrópolis.
5. **Recepção e ASG:** montar a alternância em Petrópolis e Lagoa Nova (de 12 para 9 pessoas por sábado). O Norte mantém 2 recepcionistas.
6. **Norte Shopping:**
   - confirmar se o contrato com o shopping obriga a abrir no horário dele (pedido desde 02/10, sem resposta registrada);
   - decidir entre desligar uma esteticista ou não repor a próxima que sair. Foi só uma análise no chat; a recomendação foi não repor. Se desligar, fazer antes do rodízio e manter 4 por sábado no primeiro mês.
   - Evelyn (SÊNIOR) não está na escala do RH, então não entrou na capacidade.
7. **Contrato:** o item 4 (sábado não caracteriza indisponibilidade de horário) depende da decisão da gerência e do advogado.
8. **Dados que a assistente pediu e que não aparecem como enviados no histórico:**
   - folhas de ponto de agosto e setembro;
   - ponto das profissionais do outro CNPJ;
   - recepção de Lagoa Nova;
   - alíquota real de impostos e insumos para o sábado. **Recebidos em 12/11**: imposto de 13%, cartão de 8,7% e insumos de 4,5%. O relatório do rodízio passou a usar margem de 66,7%; o estudo de viabilidade antigo continua com 71%.
9. **Ofertas da assistente sem resposta:**
   - montar a lista das 530 clientes de sábado para a pesquisa;
   - montar a lista das 94 clientes de maior ticket para a recepção remarcar uma a uma;
   - acrescentar ao anexo do Norte a explicação de por que a economia do rodízio é pequena e a estimativa do tamanho da equipe. Não foi pedido; o desligamento ficou só no chat.
10. **Relatório de viabilidade (TFQz2TEEw4DCWSVJGN72B4):** ainda traz a recomendação de fechar Petrópolis e Capim Macio, anterior à decisão do rodízio de 08/10. Não há registro de pedido para alinhá-lo à decisão final.
