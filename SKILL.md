---
name: habitica
description: Manage Habitica tasks, inventory, pets, mounts, spells, and more. Full-featured CLI with zero dependencies - works with Python 3 standard library only.
argument-hint: [action] [arguments]
---

# Habitica Task Management

This skill helps you manage your complete Habitica experience through a unified CLI.

## When to use

Activate this skill when the user:
- Wants to view their Habitica tasks, profile, or stats
- Wants to create, complete, or delete tasks
- Wants to manage task checklists
- Wants to manage tags
- Wants to view inventory, buy rewards, or equip items
- Wants to interact with pets (feed, hatch) or view mounts
- Wants to cast spells or view notifications
- Wants to browse or buy from shops

## Available Actions

### View Profile
Show user's level, HP, GP, XP, and class:
```bash
python ${CLAUDE_SKILL_DIR}/habitica user
```

### View Stats
Show detailed statistics including attributes:
```bash
python ${CLAUDE_SKILL_DIR}/habitica stats
```

### List Tasks
List all tasks or filter by type:
```bash
python ${CLAUDE_SKILL_DIR}/habitica list              # All tasks
python ${CLAUDE_SKILL_DIR}/habitica list todos         # To-dos only
python ${CLAUDE_SKILL_DIR}/habitica list dailys       # Daily tasks
python ${CLAUDE_SKILL_DIR}/habitica list habits        # Habits
python ${CLAUDE_SKILL_DIR}/habitica list rewards       # Rewards
```

### Create Tasks
```bash
# Basic todo
python ${CLAUDE_SKILL_DIR}/habitica add todo "Task description"

# With priority and notes
python ${CLAUDE_SKILL_DIR}/habitica add daily "Exercise" --priority 1.5 --notes "30 minutes"

# Other types
python ${CLAUDE_SKILL_DIR}/habitica add habit "Drink water"
python ${CLAUDE_SKILL_DIR}/habitica add reward "Watch movie" --priority 10
```

### Complete Tasks
```bash
# By title (fuzzy matching)
python ${CLAUDE_SKILL_DIR}/habitica complete "Buy groceries"

# By exact ID
python ${CLAUDE_SKILL_DIR}/habitica complete 7e10a547-4645-45cc-8f82-12e3e90d7411

# Specify type for better matching
python ${CLAUDE_SKILL_DIR}/habitica complete "Exercise" dailys
```

### Delete Tasks
```bash
python ${CLAUDE_SKILL_DIR}/habitica delete <task-id>
```

### Checklist Management
```bash
# View checklist items for a task
python ${CLAUDE_SKILL_DIR}/habitica checklist <taskId>

# Add a checklist item
python ${CLAUDE_SKILL_DIR}/habitica checklist-add <taskId> "New item"

# Update a checklist item (text or completion)
python ${CLAUDE_SKILL_DIR}/habitica checklist-update <taskId> <itemId> --text "Updated text"
python ${CLAUDE_SKILL_DIR}/habitica checklist-update <taskId> <itemId> --completed true

# Delete a checklist item
python ${CLAUDE_SKILL_DIR}/habitica checklist-delete <taskId> <itemId>

# Toggle checklist item completion
python ${CLAUDE_SKILL_DIR}/habitica checklist-complete <taskId> <itemId>
```

### Tags
```bash
# List all tags
python ${CLAUDE_SKILL_DIR}/habitica tags

# Create a new tag
python ${CLAUDE_SKILL_DIR}/habitica tag-create "Work"
```

### Inventory & Equipment
```bash
# Show full inventory
python ${CLAUDE_SKILL_DIR}/habitica inventory

# Equip an item (mount, pet, costume, equipped)
python ${CLAUDE_SKILL_DIR}/habitica equip mount Wolf-Base
python ${CLAUDE_SKILL_DIR}/habitica equip pet Wolf-Base

# Buy a custom reward
python ${CLAUDE_SKILL_DIR}/habitica buy-reward <reward-task-id>
```

### Pets
```bash
# Show all pets
python ${CLAUDE_SKILL_DIR}/habitica pets

# Feed a pet
python ${CLAUDE_SKILL_DIR}/habitica pet-feed Wolf-Base Meat

# Hatch a pet
python ${CLAUDE_SKILL_DIR}/habitica pet-hatch Wolf Base
```

### Mounts
```bash
# Show all mounts
python ${CLAUDE_SKILL_DIR}/habitica mounts
```

### Spells
```bash
# Cast a spell (requires class with MP)
python ${CLAUDE_SKILL_DIR}/habitica cast fireball

# Cast a spell on a target (party members)
python ${CLAUDE_SKILL_DIR}/habitica cast heal <user-id>
```

### Notifications
```bash
# Show notifications
python ${CLAUDE_SKILL_DIR}/habitica notifications

# Mark notification as read
python ${CLAUDE_SKILL_DIR}/habitica notification-read <notification-id>
```

### Shop
```bash
# View shop inventory (market, questShop, timeTravelersShop, seasonalShop)
python ${CLAUDE_SKILL_DIR}/habitica shop market
python ${CLAUDE_SKILL_DIR}/habitica shop questShop

# Buy an item from shop
python ${CLAUDE_SKILL_DIR}/habitica buy potion_red
python ${CLAUDE_SKILL_DIR}/habitica buy armor_warrior_1 3
```

## Task Types

Use these exact API type names:
- `todos` (not "todo")
- `dailys` (not "daily")
- `habits` (not "habit")
- `rewards` (not "reward")

## Priority Levels

- `0.1` - Low (🟢)
- `1` - Medium (🔵)
- `1.5` - High (🟡)
- `2` - Very High (🔴)

## Equipment Types

- `mount` - Mount creatures
- `pet` - Pet companions
- `costume` - Costume gear
- `equipped` - Normal gear

## Shop Types

- `market` - General market (default)
- `questShop` - Quest items
- `timeTravelersShop` - Limited time items
- `seasonalShop` - Seasonal specials

## Examples

User: "Show my tasks"
→ Run: `python ${CLAUDE_SKILL_DIR}/habitica list`

User: "Create a todo to study Python"
→ Run: `python ${CLAUDE_SKILL_DIR}/habitica add todo "Study Python"`

User: "I finished exercising"
→ Run: `python ${CLAUDE_SKILL_DIR}/habitica complete "exercise"`

User: "What's my Habitica level?"
→ Run: `python ${CLAUDE_SKILL_DIR}/habitica user`

User: "Delete task abc123"
→ Run: `python ${CLAUDE_SKILL_DIR}/habitica delete abc123`

User: "Show my pets"
→ Run: `python ${CLAUDE_SKILL_DIR}/habitica pets`

User: "Feed my wolf some meat"
→ Run: `python ${CLAUDE_SKILL_DIR}/habitica pet-feed Wolf-Base Meat`

User: "What quests are available?"
→ Run: `python ${CLAUDE_SKILL_DIR}/habitica shop questShop`

User: "Add a checklist item to my project task"
→ Run: `python ${CLAUDE_SKILL_DIR}/habitica checklist-add <taskId> "Research topic"`
