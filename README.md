# Desafio dos quadradinhos

Metas de poupança no formato "quadradinhos numerados": cada quadradinho vale o próprio número em reais. Você guarda o valor, risca o quadradinho e acompanha quanto entrou e quanto falta.

## O que tem aqui

| Pasta | O que tem |
|---|---|
| `dashboard/` | Código do dashboard "Desafio dos quadradinhos" no Claude ([abrir](https://claude.ai/artifact/AeThVWk7SVgx4ZQNeCkwrb)): criar metas, riscar quadradinhos, ver o que entrou e quanto falta, zerar, apagar, compartilhar e salvar em PDF e Excel |
| `docs/` | Site do desafio para abrir por link no celular (GitHub Pages): https://lusilvacontabil-creator.github.io/desafio-poupanca/ |
| `metas/` | Meta de 10 mil para 2027: imagem para o WhatsApp, folha A4 em PDF e página que funciona sozinha no celular (cria outras metas, zera, apaga, faz backup e compartilha ou salva em PDF e Excel) |
| `.claude/skills/desafio-meta-poupanca/` | Skill do Claude Code que monta o desafio para qualquer meta e ano |

## Como a tabela é montada

Os quadradinhos vão de 1 a N, e N é o menor número em que 1 + 2 + … + N alcança a meta.

| Meta | Quadradinhos | Total da tabela |
|---|---|---|
| R$ 10.000 | 141 | R$ 10.011 |
| R$ 20.000 | 200 | R$ 20.100 |
| R$ 50.000 | 316 | R$ 50.086 |

Com a opção de fechar no valor exato, o último quadradinho é ajustado para a soma dar exatamente a meta.

## Gerar a tabela de outra meta

```bash
python3 .claude/skills/desafio-meta-poupanca/scripts/gerar_desafio.py --meta 20000 --ano 2027 --saida metas
```

Precisa de Python com Pillow e reportlab. Cria o PNG, o PDF e o HTML em `metas/`. Acrescente `--exato` para fechar no valor exato.

## Link para o celular (GitHub Pages)

A pasta `docs/` é a mesma página do desafio, pronta para virar site. Para ligar (uma vez só):

1. No GitHub, abra o repositório > **Settings** > **General** > **Danger Zone** > **Change visibility** > **Public**. No plano gratuito, o GitHub Pages só funciona com o repositório público. O que fica público é o código e os arquivos de exemplo; o progresso de cada pessoa fica só no celular dela.
2. **Settings** > **Pages** > em *Build and deployment*, escolha **Deploy from a branch**, branch **main**, pasta **/docs** e **Save**.
3. Em um ou dois minutos o site fica em https://lusilvacontabil-creator.github.io/desafio-poupanca/

Para refazer o site depois de mudar a página: `python3 .claude/skills/desafio-meta-poupanca/scripts/gerar_desafio.py --saida metas --site docs`
