# Prey Creature Selection Automation

Programa para automatizar a escolha de criaturas no sistema Prey do Open Tibia Client (OTC).

## Descrição

Este projeto fornece uma ferramenta de automação para ajudar jogadores a selecionar as melhores criaturas no sistema Prey do Tibia/OTC. O sistema analisa as criaturas disponíveis e recomenda a melhor escolha baseada em prioridade, valor de loot e experiência.

## Funcionalidades

- ✅ Seleção automática baseada em prioridades configuráveis
- ✅ Lista de criaturas preferidas personalizável
- ✅ Lista negra para criaturas indesejadas
- ✅ Análise de múltiplos slots de prey simultaneamente
- ✅ Recomendações de reroll baseadas em limiares de prioridade
- ✅ Modo interativo para entrada de dados
- ✅ Exportação de recomendações em JSON
- ✅ Base de dados extensiva de criaturas

## Instalação

```bash
# Clone o repositório
git clone https://github.com/marcszF/prey.git
cd prey

# O script requer Python 3.6 ou superior (já incluído na maioria dos sistemas)
python3 --version
```

## Uso

### Modo Básico - Analisar um slot

```bash
python3 prey_selector.py --creatures "Demon,Dragon,Rat,Orc,Hydra,Medusa,Wyrm,Vampire,Hero"
```

### Modo Múltiplos Slots

```bash
python3 prey_selector.py \
  --slot1 "Demon,Dragon,Rat,Orc,Hydra,Medusa,Wyrm,Vampire,Hero" \
  --slot2 "Cobra,Asura,Skeleton,Giant Spider,Ferumbras,Warlock,Behemoth,Spectre,Vampire" \
  --slot3 "Glooth Bandit,Plaguesmith,Dragon Lord,Rotworm,Elder Wyrm,Frost Dragon,Juggernaut,Medusa,Grim Reaper"
```

### Modo Interativo

```bash
python3 prey_selector.py --interactive
```

O modo interativo permite que você insira as criaturas para cada slot manualmente.

### Exportar Resultados

```bash
python3 prey_selector.py --creatures "Demon,Dragon,Rat" --export resultados.json
```

## Configuração

### config.json

Personalize suas preferências editando o arquivo `config.json`:

```json
{
  "selection_mode": "priority",
  "preferred_creatures": [
    "Cobra",
    "Ferumbras",
    "Asura",
    "Glooth Bandit",
    "Plaguesmith"
  ],
  "min_priority": 7,
  "bonus_preferences": {
    "damage": 10,
    "defense": 8,
    "experience": 9,
    "loot": 10
  },
  "auto_reroll": true,
  "max_reroll_attempts": 3,
  "blacklist": [
    "Rat",
    "Orc",
    "Skeleton",
    "Giant Spider"
  ]
}
```

- **selection_mode**: Modo de seleção ("priority" para baseado em prioridade)
- **preferred_creatures**: Lista de criaturas preferidas (sempre selecionadas primeiro)
- **min_priority**: Prioridade mínima aceitável (1-10)
- **bonus_preferences**: Peso para cada tipo de bônus
- **auto_reroll**: Se deve recomendar reroll quando não há boas opções
- **max_reroll_attempts**: Máximo de tentativas de reroll
- **blacklist**: Criaturas que nunca devem ser selecionadas

### creatures_database.json

A base de dados contém informações sobre cada criatura:

- **name**: Nome da criatura
- **category**: Categoria (low_profit, medium_profit, high_profit, boss)
- **priority**: Prioridade de 1-10
- **loot_value**: Valor do loot (very_low, low, medium, high, very_high)
- **exp_value**: Valor da experiência (very_low, low, medium, high, very_high)

Você pode adicionar ou modificar criaturas editando este arquivo.

## Exemplos de Saída

```
============================================================
PREY CREATURE SELECTION AUTOMATION
============================================================

============================================================
Analyzing Prey Slot 1
============================================================
Available creatures: Demon, Dragon, Rat, Orc, Hydra, Medusa, Wyrm, Vampire, Hero

Creature Details:
  - Demon (Priority: 9, Loot: very_high, Exp: high) 
  - Dragon (Priority: 5, Loot: medium, Exp: medium) 
  - Rat (Priority: 1, Loot: very_low, Exp: very_low) ✗ BLACKLISTED
  - Hydra (Priority: 7, Loot: high, Exp: medium) 
  - Medusa (Priority: 8, Loot: high, Exp: high) 
  - Wyrm (Priority: 7, Loot: high, Exp: high) 
  - Vampire (Priority: 6, Loot: medium, Exp: medium) 
  - Hero (Priority: 5, Loot: medium, Exp: high) 

✓ Selected best creature: Demon (Priority: 9)

✓ RECOMMENDATION: Select 'Demon'

============================================================
SUMMARY
============================================================
Slot 1: SELECT 'Demon'
============================================================
```

## Como Funciona

1. **Carregamento de Dados**: O script carrega a base de dados de criaturas e suas configurações
2. **Filtragem**: Remove criaturas da lista negra
3. **Priorização**: Busca primeiro por criaturas preferidas
4. **Seleção**: Se não houver preferidas, seleciona a criatura com maior prioridade
5. **Recomendação**: Sugere selecionar ou fazer reroll baseado nos limiares configurados

## Contribuindo

Contribuições são bem-vindas! Sinta-se à vontade para:

- Adicionar mais criaturas à base de dados
- Melhorar os algoritmos de seleção
- Reportar bugs ou sugerir melhorias
- Adicionar novos modos de seleção

## Licença

Este projeto é open source e está disponível para uso livre.

## Avisos

- Esta ferramenta é apenas para análise e recomendação
- O uso de automação pode violar os termos de serviço de alguns servidores
- Sempre verifique as regras do seu servidor antes de usar ferramentas de automação
- Use por sua conta e risco