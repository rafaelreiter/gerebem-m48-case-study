> **O projeto evoluiu:** hoje o [GereBem](https://www.gerebem.com.br/) é um SaaS em operação com clientes ativos, lançado no mercado em 2026. Este repositório documenta sua origem técnica em 2024.
>
> [Portfólio com soluções e evidências](https://rafael-reiter-ia-portfolio.rafaelreiter.chatgpt.site) · [TCC em IA — nota 10](https://rafael-reiter-ia-portfolio.rafaelreiter.chatgpt.site/assets/Rafael-Reiter-TCC-IA-GereBem.pdf) · [Dados sintéticos e análise do estudo](https://rafael-reiter-ia-portfolio.rafaelreiter.chatgpt.site/assets/avaliacao-ia-relatorios.zip)

# M48 — estudo de caso de um sistema de gestão

Portfólio técnico de **Rafael Reiter** sobre a versão M48 de um gerenciador desktop para salões de beleza, criada antes da evolução do produto para o GereBem.

Rafael é graduando em Gestão Empresarial e Negócios pela Faculdade de Tecnologia de São Paulo e possui experiência empreendendo em diferentes setores. Seu trabalho combina visão de negócio, desenvolvimento de sistemas e uso coordenado de diferentes modelos de inteligência artificial.

> Este repositório é uma vitrine técnica. Não contém bancos, clientes, CPFs, telefones, e-mails, credenciais ou o código comercial atual do GereBem.

## O desafio

Centralizar em uma aplicação desktop rotinas que normalmente ficavam espalhadas entre agenda, papel e planilhas:

- agendamentos e disponibilidade;
- clientes e histórico;
- profissionais e serviços;
- produtos e estoque;
- caixa e controles financeiros;
- marketing e assistentes experimentais de IA.

## O que foi construído no M48

- Aplicação desktop modular com Python e Tkinter.
- Persistência local com SQLite.
- Carregamento independente de telas para isolar falhas.
- Regras de disponibilidade e conflitos de agenda.
- Experimentos com classificação, similaridade de texto e provedores de IA.
- API Flask auxiliar para integrações locais.

O snapshot original analisado possui **66 arquivos Python e aproximadamente 9.855 linhas**. Somente quatro arquivos representativos foram incluídos nesta vitrine.

## Arquitetura da versão

```mermaid
flowchart LR
    U[Usuário] --> UI[Tkinter / Views]
    UI --> BL[Regras de negócio]
    BL --> DB[(SQLite local)]
    UI --> AI[Camada experimental de IA]
    AI --> KB[(Base de perguntas)]
    AI --> OL[Ollama / provedores configuráveis]
    API[API Flask auxiliar] --> BL
```

## Código selecionado

| Arquivo | O que demonstra |
|---|---|
| `legacy_snapshot/main.py` | composição da aplicação, navegação modular e tratamento de falhas de módulos |
| `legacy_snapshot/views/agendamentos/business_logic.py` | disponibilidade, conflitos, criação e atualização de agendamentos |
| `legacy_snapshot/models/modelo_ia.py` | pipeline experimental de classificação com scikit-learn |
| `legacy_snapshot/views/IA/business/ai_router.py` | roteamento entre base local, similaridade, Ollama e provedores configuráveis |

Esses arquivos são um recorte histórico literal do M48. A pasta `public_samples` mostra como partes do domínio podem ser isoladas e testadas sem banco ou interface gráfica.

## Evolução do projeto

```mermaid
timeline
    title Evolução do produto
    M48 : Protótipo desktop amplo
        : Tkinter e múltiplos bancos SQLite
    M49 : Simplificação das regras principais
        : Agenda, clientes, caixa e operação real
    M49.app : Experiência móvel complementar
        : PWA e uso em celular
    GereBem : Produto web e nuvem
        : Autenticação, multissalão, PostgreSQL e implantação contínua
```

O objetivo desta evolução não foi apenas adicionar funções. Foi aprender com o uso, reduzir complexidade, proteger dados e transformar um protótipo de feira em um produto testável.

## Qualidade e segurança desta vitrine

- Amostras públicas testáveis apenas com dados em memória.
- CI executa testes unitários sem acessar rede ou banco.
- Dados e configurações reais estão bloqueados pelo `.gitignore`.
- O repositório não é a distribuição do produto comercial.

## Executar os testes

```bash
python -m unittest discover -s tests -v
```

## Como posso ajudar

- Diagnosticar processos manuais ou desorganizados.
- Desenvolver sistemas de gestão e aplicações web sob medida.
- Automatizar tarefas repetitivas e fluxos de informação.
- Estruturar e validar MVPs de novos produtos.
- Aplicar IA a problemas reais de atendimento, análise e operação.

## Competências demonstradas

Gestão empresarial · empreendedorismo · Python · arquitetura modular · regras de negócio · SQLite · Flask · testes · automação · integração com IA · evolução de produto · documentação técnica

## Contato

- [LinkedIn — Rafael Reiter](https://www.linkedin.com/in/rafaelreiter/)
- [GereBem](https://www.gerebem.com.br/)

Se sua empresa possui um processo manual, uma planilha que se tornou complexa ou uma ideia de produto, entre em contato pelo LinkedIn para uma conversa inicial.

## Uso do código

O material está disponível para avaliação profissional e portfólio. Consulte [LICENSE](LICENSE) antes de qualquer reutilização.
