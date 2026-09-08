# M48 — estudo de caso de um sistema de gestão

Portfólio técnico de **Rafael Reiter** sobre a versão M48 de um gerenciador desktop para salões de beleza, criada antes da evolução do produto para o GereBem.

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

## Competências demonstradas

Python · arquitetura modular · regras de negócio · SQLite · Flask · testes · automação · integração com IA · evolução de produto · documentação técnica

## Contato

- [LinkedIn — Rafael Reiter](https://www.linkedin.com/in/rafaelreiter/)
- [GereBem](https://www.gerebem.com.br/)

## Uso do código

O material está disponível para avaliação profissional e portfólio. Consulte [LICENSE](LICENSE) antes de qualquer reutilização.
