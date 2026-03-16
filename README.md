# Habitica Skill for Claude Code

This is the "skills version" of https://github.com/iBreaker/habitica-mcp-server

Integrate Habitica task management directly into Claude Code.

## What is Habitica?

Habitica is a gamified task manager that turns your life into an RPG. Complete tasks to gain XP, gold, and level up your character!

> https://habitica.com/

## ✨ Zero Dependencies

This skill uses **only Python standard library** - no pip install required!

- ✅ No external packages (no httpx, requests, python-dotenv, etc.)
- ✅ Works with Python 3.7+ out of the box
- ✅ Cross-platform (Windows, macOS, Linux)

## Setup

### 1. Get Your Credentials

Go to https://habitica.com/user/settings/siteData and copy your **User ID** and **API Token**.

### 2. Clone this repository

Clone or copy this folder into your Claude skills directory:

```bash
# Windows
cd "C:\Users\YourUsername\.claude\skills"
git clone https://github.com/Rainbow-prince/habitica-claude-skills.git

# macOS/Linux
cd ~/.claude/skills
git clone https://github.com/Rainbow-prince/habitica-claude-skills.git
```

### 3. Create `.env` File

Create a `.env` file in the habitica folder with your credentials:

```env
HABITICA_USER_ID=your-actual-user-id
HABITICA_API_TOKEN=your-actual-api-token
```

### 4. Restart Claude Code

Restart to discover the skill. You should see it in `/skills`:

```
❯ /skills

────────────────────────────────────────────────────────────────────────
  Skills
  1 skill

  User skills (C:\Users\username\.claude\skills)
  habitica · ~8 description tokens
```

---

## Features

This skill supports **31 commands** covering:

- **Tasks**: Create, complete, delete, list tasks
- **Checklists**: Add, update, delete checklist items
- **Tags**: Create and manage tags
- **Inventory**: View items, equip gear, buy rewards
- **Pets**: Feed, hatch, and view pets
- **Mounts**: View owned mounts
- **Spells**: Cast class spells
- **Notifications**: View and mark as read
- **Shops**: Browse and buy from market, quest shop, etc.

## Natural Language Usage

Just talk to Claude naturally:

- "Show my tasks"
- "What's my level?"
- "Create a todo for studying Python"
- "I finished exercising"
- "Feed my wolf some meat"
- "What's in the quest shop?"


## File Structure

```
~/.claude/skills/habitica/
├── SKILL.md      # Skill definition (auto-discovered)
├── api.py        # API wrapper
├── habitica      # Main CLI
├── .env          # Your credentials (not in git, create it by yourself)
└── README.md     # This file
```

## Command Reference

```bash
# Core commands
python ${CLAUDE_SKILL_DIR}/habitica user              # Show profile
python ${CLAUDE_SKILL_DIR}/habitica stats             # Show detailed stats
python ${CLAUDE_SKILL_DIR}/habitica list [type]       # List tasks
python ${CLAUDE_SKILL_DIR}/habitica add <type> <text> # Create task
python ${CLAUDE_SKILL_DIR}/habitica complete <task>   # Complete task
python ${CLAUDE_SKILL_DIR}/habitica delete <id>       # Delete task

# Checklists
python ${CLAUDE_SKILL_DIR}/habitica checklist <id>                 # View checklist
python ${CLAUDE_SKILL_DIR}/habitica checklist-add <id> <text>      # Add item
python ${CLAUDE_SKILL_DIR}/habitica checklist-complete <id> <itemId>  # Toggle item

# Tags & Inventory
python ${CLAUDE_SKILL_DIR}/habitica tags              # List tags
python ${CLAUDE_SKILL_DIR}/habitica inventory         # Show inventory
python ${CLAUDE_SKILL_DIR}/habitica equip <type> <key>  # Equip item

# Pets & Mounts
python ${CLAUDE_SKILL_DIR}/habitica pets              # List pets
python ${CLAUDE_SKILL_DIR}/habitica pet-feed <pet> <food>    # Feed pet
python ${CLAUDE_SKILL_DIR}/habitica mounts            # List mounts

# Shop & Spells
python ${CLAUDE_SKILL_DIR}/habitica shop [type]       # Browse shop
python ${CLAUDE_SKILL_DIR}/habitica buy <itemKey>     # Buy item
python ${CLAUDE_SKILL_DIR}/habitica cast <spellId>    # Cast spell
```




## Troubleshooting

| Problem | Solution |
|---------|----------|
| "Authentication failed" | Check your User ID and API Token in `.env` |
| Skill not showing | Restart Claude Code |
| "Python not found" | Install Python 3.7+ from python.org |

## Links

- [Habitica Website](https://habitica.com)
- [API Documentation](https://habitica.com/apidoc)
