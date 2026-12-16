---
name: desafio-meta-poupanca
description: Monta o desafio de poupança dos "quadradinhos numerados" (cada quadradinho vale o próprio número em reais) para uma meta e um ano, por exemplo meta de 10 mil para 2027. Gera a imagem para mandar no WhatsApp, a folha em PDF para imprimir e riscar e uma página interativa que soma o que já foi guardado. Use quando a pessoa falar em meta de 10 mil, 20 mil, 50 mil, desafio de juntar dinheiro, tabela de quadradinhos, desafio para 2027, "quanto falta pra minha meta", ou mandar a imagem de um desafio desses do Instagram pedindo uma versão com outro valor.
---

# Desafio de poupança: quadradinhos numerados

## Como o desafio funciona

- A tabela tem quadradinhos numerados de 1 a N. Cada um vale o próprio número em reais.
- A pessoa guarda o valor de um quadradinho e risca. Vale qualquer ordem: no mês com folga, números grandes; no mês apertado, pequenos.
- N é o menor número em que 1 + 2 + … + N alcança a meta. Fórmula: soma = N × (N + 1) ÷ 2.

| Meta | Quadradinhos | Total da tabela |
|---|---|---|
| R$ 10.000 | 141 | R$ 10.011 |
| R$ 20.000 | 200 | R$ 20.100 |
| R$ 50.000 | 316 | R$ 50.086 |

A tabela passa um pouco da meta (como no desafio de 50 mil que circula no Instagram, com 316 quadradinhos). Se a pessoa quiser fechar no valor exato, use `--exato`: o último quadradinho é ajustado (na meta de 10 mil, ele vale 130 em vez de 141 e o total fica R$ 10.000).

Ritmo da meta de 10 mil em 2027 (365 dias, começa numa sexta-feira): cerca de R$ 834 por mês, R$ 192 por semana, R$ 27 por dia, ou uns 2,7 quadradinhos por semana.

## Passo a passo

1. Confirme a **meta** e o **ano**. Se não disserem, use R$ 10.000 e 2027. Pergunte só se a pessoa quiser o valor exato (`--exato`).
2. Rode o gerador (só usa Pillow e reportlab):

   ```bash
   python3 .claude/skills/desafio-meta-poupanca/scripts/gerar_desafio.py \
     --meta 10000 --ano 2027 --saida metas
   ```

   Ele imprime o resumo (quadradinhos, total, por mês, por semana, por dia) e cria:
   - `desafio_<meta>_<ano>.png`: imagem 1080 × 1350 para mandar no WhatsApp ou Instagram;
   - `desafio_<meta>_<ano>.pdf`: folha A4 com campo para o nome, para imprimir e riscar à caneta;
   - `desafio_<meta>_<ano>.html`: página que funciona sozinha no celular (o modelo é `scripts/app.html`). Já abre com a meta pedida e tem as mesmas opções do dashboard: riscar quadradinhos com data, ver o que entrou e quanto falta, ritmo do ano, gráfico por mês, criar outras metas, trocar, zerar, apagar a meta, apagar tudo, fazer backup do progresso e compartilhar ou salvar em PDF e Excel (o código de exportar está em `scripts/exportar.js` e entra dentro da página).
   Com `--site docs` ele também monta o site para link (index.html, icon.png e .nojekyll em `docs/`), que o GitHub Pages publica em https://lusilvacontabil-creator.github.io/desafio-poupanca/ (o Pages precisa estar ligado em Settings > Pages, branch main, pasta /docs). Esse é o jeito que funciona bem no iPhone: no Safari, "Adicionar à Tela de Início" vira um app.
3. Olhe a imagem PNG antes de entregar, para ver se os números e a faixa "META ALCANÇADA!" couberam.
4. Entregue os três arquivos e o resumo em reais, no formato brasileiro (R$ 10.011).

## Dashboard (metas, o que entrou e quanto falta)

O dashboard "Desafio dos quadradinhos" fica no Claude: https://claude.ai/artifact/AeThVWk7SVgx4ZQNeCkwrb. O código da página está em `dashboard/index.html` deste repositório. Nele a pessoa:

- cria quantas metas quiser (nome, valor de R$ 10 a R$ 500.000, ano e, se quiser, fechar no valor exato). Os quadradinhos se montam conforme a meta, com a mesma conta deste guia;
- troca a meta em uso na lista "Meta em uso";
- risca os quadradinhos com a data do depósito e vê quanto já entrou, quanto falta, a % da meta, o ritmo esperado até hoje, o gráfico do acumulado no ano, o gráfico por mês contra a média necessária e a lista dos depósitos;
- zera a meta em uso (apaga os depósitos dela), apaga a meta em uso ou apaga tudo. Tudo pede confirmação antes;
- envia o resumo pelo WhatsApp e baixa a meta em PDF ou Excel (no app do Claude no celular, abre o menu de compartilhar). A página carrega `dashboard/exportar.js`, cópia de `scripts/exportar.js`: ao mudar um, copie para o outro.

Cada pessoa que abre vê e mexe só nas próprias metas e depósitos.

O PDF tem o resumo, a tabela de quadradinhos (riscados em verde), os meses e a lista do que entrou. O Excel tem as abas Resumo (com fórmulas), Depósitos, Quadradinhos e Por mês.

## Se a pessoa perguntar "quanto falta?"

Peça os números já riscados (ou o valor já guardado) e calcule: falta = total da tabela − soma dos riscados. Compare com o ritmo esperado: total × (dias passados no ano ÷ dias do ano).

## Cuidados

- A página HTML salva o progresso no próprio navegador (localStorage). Não sincroniza entre celulares e some se limparem os dados do navegador: lembre a pessoa do botão "Baixar backup". Cada pessoa do grupo marca o seu.
- Não prometa rendimento nem indique aplicação. Se perguntarem onde deixar o dinheiro, diga que é bom conferir taxas e condições atuais direto no banco ou numa fonte oficial, porque isso muda.
- Não atribua o desafio a uma pessoa ou perfil específico sem a pessoa ter dito de onde veio.
