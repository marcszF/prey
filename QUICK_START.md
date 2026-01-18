# Guia Rápido de Uso / Quick Start Guide

## Instalação / Installation

```bash
# Clone o repositório
git clone https://github.com/marcszF/prey.git
cd prey
```

## Uso Rápido / Quick Usage

### 1. Analisar um único slot / Analyze a single slot

```bash
python3 prey_selector.py --creatures "Demon,Dragon,Rat,Orc,Hydra,Medusa,Wyrm,Vampire,Hero"
```

### 2. Analisar 3 slots ao mesmo tempo / Analyze 3 slots at once

```bash
python3 prey_selector.py \
  --slot1 "Demon,Dragon,Rat,Orc,Hydra,Medusa,Wyrm,Vampire,Hero" \
  --slot2 "Cobra,Asura,Skeleton,Giant Spider,Ferumbras,Warlock,Behemoth,Spectre,Vampire" \
  --slot3 "Glooth Bandit,Plaguesmith,Dragon Lord,Carniphila,Elder Wyrm,Frost Dragon,Juggernaut,Blood Beast,Grim Reaper"
```

### 3. Modo Interativo / Interactive Mode

```bash
python3 prey_selector.py --interactive
```

## Personalização / Customization

### Editar lista de criaturas preferidas / Edit preferred creatures list

Edite o arquivo `config.json`:

```json
{
  "preferred_creatures": [
    "Cobra",
    "Ferumbras",
    "Asura",
    "Glooth Bandit",
    "Plaguesmith"
  ]
}
```

### Editar lista negra / Edit blacklist

Adicione criaturas que você nunca quer selecionar:

```json
{
  "blacklist": [
    "Rat",
    "Orc",
    "Skeleton",
    "Giant Spider"
  ]
}
```

### Ajustar prioridade mínima / Adjust minimum priority

```json
{
  "min_priority": 7
}
```

## Exemplos Práticos / Practical Examples

### Cenário 1: Focado em Profit / Profit-focused

Edite `config.json`:
```json
{
  "preferred_creatures": [
    "Glooth Bandit",
    "Cobra",
    "Asura",
    "Plaguesmith"
  ],
  "min_priority": 8
}
```

### Cenário 2: Focado em Experiência / Experience-focused

Edite `config.json`:
```json
{
  "preferred_creatures": [
    "Cobra",
    "Ferumbras",
    "Demon",
    "Spawn of Urgith"
  ],
  "bonus_preferences": {
    "experience": 10,
    "loot": 5
  }
}
```

## Solução de Problemas / Troubleshooting

### Erro: Arquivo não encontrado / File not found error

Certifique-se de estar no diretório correto:
```bash
cd /caminho/para/prey
```

### Erro: Python não encontrado / Python not found

Instale Python 3:
```bash
# Ubuntu/Debian
sudo apt-get install python3

# macOS
brew install python3
```

## Suporte / Support

Para bugs ou sugestões, abra uma issue no GitHub:
https://github.com/marcszF/prey/issues
