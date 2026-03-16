"""
Habitica API Wrapper - Pure HTTP Implementation

This module provides a clean interface to the Habitica API without any
external dependencies. Uses only Python standard library.

Environment Variables (can be set in .env file):
    HABITICA_USER_ID: Your Habitica user ID
    HABITICA_API_TOKEN: Your Habitica API token
"""

import os
import sys
import json
import urllib.request
import urllib.error
from typing import Optional, List, Dict, Any
from dataclasses import dataclass
from pathlib import Path

# Load .env file manually (no dotenv dependency)
def _load_env_file(path: Path) -> None:
    """Load environment variables from a .env file."""
    if not path.exists():
        return
    with open(path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            # Skip comments and empty lines
            if not line or line.startswith('#'):
                continue
            # Parse KEY=VALUE format
            if '=' in line:
                key, value = line.split('=', 1)
                key = key.strip()
                value = value.strip()
                # Remove quotes if present
                if value.startswith('"') and value.endswith('"'):
                    value = value[1:-1]
                elif value.startswith("'") and value.endswith("'"):
                    value = value[1:-1]
                # Only set if not already in environment
                if key not in os.environ:
                    os.environ[key] = value

# Look for .env in the skill directory or project root
skill_dir = Path(__file__).parent
env_paths = [
    skill_dir / ".env",
    skill_dir.parent.parent / ".env",  # Project root
    Path.home() / ".habitica.env",  # User home
]
for env_path in env_paths:
    if env_path.exists():
        _load_env_file(env_path)
        break


# ============================================================================
# Configuration
# ============================================================================

API_BASE = "https://habitica.com/api/v3"

# Read credentials from environment variables
USER_ID = os.getenv("HABITICA_USER_ID")
API_TOKEN = os.getenv("HABITICA_API_TOKEN")

if not USER_ID or not API_TOKEN:
    print("Error: HABITICA_USER_ID and HABITICA_API_TOKEN must be set.")
    print("\nYou can set them via:")
    print("  1. Environment variables:")
    print("     export HABITICA_USER_ID='your-user-id'")
    print("     export HABITICA_API_TOKEN='your-api-token'")
    print("  2. .env file (create one in project root or ~/.habitica.env):")
    print("     HABITICA_USER_ID=your-user-id")
    print("     HABITICA_API_TOKEN=your-api-token")
    print("\nGet your credentials at: https://habitica.com/user/settings/tools")
    sys.exit(1)

HEADERS = {
    "x-api-user": USER_ID,
    "x-api-key": API_TOKEN,
    "x-client": f"{USER_ID}-claude-code-skill",
    "Content-Type": "application/json",
}


# ============================================================================
# Data Classes
# ============================================================================

@dataclass
class Task:
    """Represents a Habitica task."""
    id: str
    text: str
    type: str
    completed: bool = False
    priority: float = 1
    notes: str = ""

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Task":
        return cls(
            id=data["id"],
            text=data["text"],
            type=data["type"],
            completed=data.get("completed", False),
            priority=data.get("priority", 1),
            notes=data.get("notes", ""),
        )


@dataclass
class UserProfile:
    """Represents a Habitica user profile."""
    name: str
    level: int
    hp: float
    max_hp: float
    exp: float
    exp_to_next: float
    gp: float
    mp: float
    max_mp: float
    class_name: str

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "UserProfile":
        stats = data.get("stats", {})
        profile = data.get("profile", {})
        return cls(
            name=profile.get("name", "Unknown"),
            level=stats.get("lvl", 1),
            hp=stats.get("hp", 50),
            max_hp=50,
            exp=stats.get("exp", 0),
            exp_to_next=stats.get("toNextLevel", 0),
            gp=stats.get("gp", 0),
            mp=stats.get("mp", 0),
            max_mp=stats.get("maxMP", 0),
            class_name=stats.get("class", "warrior"),
        )


# ============================================================================
# API Functions
# ============================================================================

class HabiticaAPIError(Exception):
    """Base exception for Habitica API errors."""

    def __init__(self, message: str, status_code: int = 0):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)


def _request(method: str, endpoint: str, params: Optional[Dict] = None, json_data: Optional[Dict] = None) -> Dict[str, Any]:
    """Make an HTTP request to the Habitica API using urllib."""
    url = f"{API_BASE}{endpoint}"

    # Add query parameters if present
    if params:
        from urllib.parse import urlencode
        url = f"{url}?{urlencode(params)}"

    # Prepare request
    headers = {**HEADERS}  # Copy headers

    if json_data:
        body = json.dumps(json_data).encode('utf-8')
        headers["Content-Length"] = str(len(body))
    else:
        body = None

    req = urllib.request.Request(url, data=body, headers=headers, method=method)

    try:
        with urllib.request.urlopen(req) as response:
            response_body = response.read().decode('utf-8')
            if response_body:
                return json.loads(response_body)
            return {}
    except urllib.error.HTTPError as e:
        status_code = e.code
        try:
            error_body = e.read().decode('utf-8')
            error_data = json.loads(error_body) if error_body else {}
            error_msg = error_data.get('message', error_body or str(e))
        except:
            error_msg = str(e)

        if status_code == 401:
            raise HabiticaAPIError(
                "Authentication failed. Check HABITICA_USER_ID and HABITICA_API_TOKEN.",
                status_code=401
            )
        elif status_code == 404:
            raise HabiticaAPIError("Resource not found.", status_code=404)
        else:
            raise HabiticaAPIError(
                f"HTTP {status_code}: {error_msg}",
                status_code=status_code
            )
    except urllib.error.URLError as e:
        raise HabiticaAPIError(f"Network error: {e.reason}")
    except json.JSONDecodeError as e:
        raise HabiticaAPIError(f"Invalid JSON response: {e}")
    except Exception as e:
        raise HabiticaAPIError(f"Unexpected error: {e}")


def get_user() -> UserProfile:
    """Get the current user's profile information."""
    data = _request("GET", "/user")["data"]
    return UserProfile.from_dict(data)


def get_tasks(task_type: Optional[str] = None) -> List[Task]:
    """
    Get tasks from Habitica.

    Args:
        task_type: Optional filter by type ('habits', 'dailys', 'todos', 'rewards')

    Returns:
        List of Task objects
    """
    endpoint = "/tasks/user"
    params = {}
    if task_type:
        params["type"] = task_type

    response = _request("GET", endpoint, params=params)
    return [Task.from_dict(t) for t in response.get("data", [])]


def create_task(
    type_: str,
    text: str,
    notes: Optional[str] = None,
    priority: float = 1,
    difficulty: float = 1,
) -> Task:
    """
    Create a new task.

    Args:
        type_: Task type ('habit', 'daily', 'todo', 'reward')
        text: Task title/description
        notes: Optional notes
        priority: Priority (0.1=low, 1=medium, 1.5=high, 2=very high)
        difficulty: Difficulty (0.1=easy, 1=medium, 1.5=hard, 2=extreme)

    Returns:
        Created Task object
    """
    payload = {
        "type": type_,
        "text": text,
        "priority": priority,
        "difficulty": difficulty,
    }
    if notes:
        payload["notes"] = notes

    data = _request("POST", "/tasks/user", json_data=payload)["data"]
    return Task.from_dict(data)


def score_task(task_id: str, direction: str = "up") -> Dict[str, Any]:
    """
    Score a task (complete it or mark as done).

    Args:
        task_id: The task UUID
        direction: 'up' to complete, 'down' to undo (for habits)

    Returns:
        Dict with xp, gp, mp gains, level info, etc.
    """
    return _request("POST", f"/tasks/{task_id}/score/{direction}")["data"]


def update_task(
    task_id: str,
    text: Optional[str] = None,
    notes: Optional[str] = None,
    completed: Optional[bool] = None,
) -> Task:
    """
    Update an existing task.

    Args:
        task_id: The task UUID
        text: New text (optional)
        notes: New notes (optional)
        completed: New completion status (optional)

    Returns:
        Updated Task object
    """
    payload = {}
    if text is not None:
        payload["text"] = text
    if notes is not None:
        payload["notes"] = notes
    if completed is not None:
        payload["completed"] = completed

    data = _request("PUT", f"/tasks/{task_id}", json_data=payload)["data"]
    return Task.from_dict(data)


def delete_task(task_id: str) -> None:
    """
    Delete a task.

    Args:
        task_id: The task UUID
    """
    _request("DELETE", f"/tasks/{task_id}")


def find_task_by_title(title: str, task_type: Optional[str] = None) -> Optional[Task]:
    """
    Find a task by title (fuzzy matching).

    Args:
        title: Title to search for
        task_type: Optional type filter

    Returns:
        First matching Task or None
    """
    tasks = get_tasks(task_type)
    title_lower = title.lower()

    for task in tasks:
        if title_lower in task.text.lower():
            return task

    return None


# ============================================================================
# Checklist Functions
# ============================================================================

def get_task_checklist(task_id: str) -> List[Dict[str, Any]]:
    """
    Get checklist items for a task.

    Args:
        task_id: The task UUID

    Returns:
        List of checklist items
    """
    data = _request("GET", f"/tasks/{task_id}")["data"]
    return data.get("checklist", [])


def add_checklist_item(task_id: str, text: str) -> Dict[str, Any]:
    """
    Add a checklist item to a task.

    Args:
        task_id: The task UUID
        text: Checklist item text

    Returns:
        Created checklist item
    """
    return _request("POST", f"/tasks/{task_id}/checklist", json_data={"text": text})["data"]


def update_checklist_item(task_id: str, item_id: str, **kwargs) -> Dict[str, Any]:
    """
    Update a checklist item.

    Args:
        task_id: The task UUID
        item_id: The checklist item ID
        **kwargs: Fields to update (text, completed)

    Returns:
        Updated checklist item
    """
    return _request("PUT", f"/tasks/{task_id}/checklist/{item_id}", json_data=kwargs)["data"]


def delete_checklist_item(task_id: str, item_id: str) -> None:
    """
    Delete a checklist item.

    Args:
        task_id: The task UUID
        item_id: The checklist item ID
    """
    _request("DELETE", f"/tasks/{task_id}/checklist/{item_id}")


def score_checklist_item(task_id: str, item_id: str) -> Dict[str, Any]:
    """
    Score a checklist item (toggle completion).

    Args:
        task_id: The task UUID
        item_id: The checklist item ID

    Returns:
        Updated checklist item with new completion status
    """
    return _request("POST", f"/tasks/{task_id}/checklist/{item_id}/score")["data"]


# ============================================================================
# Tag Functions
# ============================================================================

def get_tags() -> List[Dict[str, Any]]:
    """
    Get all tags.

    Returns:
        List of tags
    """
    return _request("GET", "/tags")["data"]


def create_tag(name: str) -> Dict[str, Any]:
    """
    Create a new tag.

    Args:
        name: Tag name

    Returns:
        Created tag
    """
    return _request("POST", "/tags", json_data={"name": name})["data"]


# ============================================================================
# Inventory & Equipment Functions
# ============================================================================

def get_inventory() -> Dict[str, Any]:
    """
    Get user's inventory items.

    Returns:
        Dict with inventory data (gear, food, hatchingPotions, etc.)
    """
    return _request("GET", "/user")["data"]["items"]


def buy_reward(key: str) -> Dict[str, Any]:
    """
    Buy a custom reward task.

    Args:
        key: Reward task ID or key

    Returns:
        Updated user stats (gp, etc.)
    """
    return _request("POST", f"/user/buy/{key}")["data"]


def equip_item(type_: str, key: str) -> Dict[str, Any]:
    """
    Equip an item.

    Args:
        type_: Equipment type ('mount', 'pet', 'costume', 'equipped')
        key: Item key

    Returns:
        Updated gear data
    """
    return _request("POST", f"/user/equip/{type_}/{key}")["data"]


# ============================================================================
# Pet Functions
# ============================================================================

def get_pets() -> Dict[str, Any]:
    """
    Get all pets.

    Returns:
        Dict of pet data
    """
    return _request("GET", "/user")["data"]["items"]["pets"]


def feed_pet(pet: str, food: str) -> Dict[str, Any]:
    """
    Feed a pet.

    Args:
        pet: Pet key (e.g., "Wolf-Base")
        food: Food key (e.g., "Meat")

    Returns:
        Feeding result with any growth progress
    """
    return _request("POST", f"/user/feed/{pet}/{food}")["data"]


def hatch_pet(egg: str, potion: str) -> Dict[str, Any]:
    """
    Hatch a pet from an egg and potion.

    Args:
        egg: Egg key (e.g., "Wolf")
        potion: Hatching potion key (e.g., "Base")

    Returns:
        Hatching result
    """
    return _request("POST", f"/user/hatch/{egg}/{potion}")["data"]


# ============================================================================
# Mount Functions
# ============================================================================

def get_mounts() -> Dict[str, Any]:
    """
    Get all mounts.

    Returns:
        Dict of mount data showing owned mounts
    """
    return _request("GET", "/user")["data"]["items"]["mounts"]


# ============================================================================
# Spell Functions
# ============================================================================

def cast_spell(spell_id: str, target_id: str = None) -> Dict[str, Any]:
    """
    Cast a spell (requires class with mana).

    Args:
        spell_id: Spell key (e.g., "fireball")
        target_id: Optional target user ID for some spells

    Returns:
        Spell casting result
    """
    endpoint = f"/user/class/cast/{spell_id}"
    if target_id:
        endpoint += f"?targetId={target_id}"
    return _request("POST", endpoint)["data"]


# ============================================================================
# Notification Functions
# ============================================================================

def get_notifications() -> List[Dict[str, Any]]:
    """
    Get user notifications.

    Returns:
        List of notification objects
    """
    return _request("GET", "/notifications")["data"]


def read_notification(notification_id: str) -> None:
    """
    Mark a notification as read.

    Args:
        notification_id: The notification ID
    """
    _request("POST", f"/notifications/{notification_id}/read")


# ============================================================================
# Shop Functions
# ============================================================================

def get_shop(shop_type: str = "market") -> Dict[str, Any]:
    """
    Get shop inventory.

    Args:
        shop_type: Shop type ('market', 'questShop', 'timeTravelersShop', 'seasonalShop')

    Returns:
        Shop inventory data
    """
    return _request("GET", f"/shops/{shop_type}")["data"]


def buy_item(item_key: str, quantity: int = 1) -> Dict[str, Any]:
    """
    Buy an item from a shop.

    Args:
        item_key: Item key to purchase
        quantity: Quantity to buy (default 1)

    Returns:
        Purchase result with updated gp
    """
    return _request("POST", f"/user/buy/{item_key}", json_data={"quantity": quantity})["data"]


# ============================================================================
# Stats Functions
# ============================================================================

def get_stats() -> Dict[str, Any]:
    """
    Get user statistics.

    Returns:
        Dict with stats (hp, mp, exp, gp, lvl, etc.)
    """
    return _request("GET", "/user")["data"]["stats"]


# ============================================================================
# Formatting Functions
# ============================================================================

def format_user_profile(profile: UserProfile) -> str:
    """Format user profile for display."""
    return f"""👤 User Profile
━━━━━━━━━━━━━━━━━━━━━━━━━━
Name: {profile.name}
Level: {profile.level} ({profile.class_name})
HP: {profile.hp:.1f} / {profile.max_hp}
EXP: {profile.exp:.0f} / {profile.exp_to_next}
GP: {profile.gp:.2f}
MP: {profile.mp:.1f} / {profile.max_mp}"""


def format_tasks(tasks: List[Task], task_type: Optional[str] = None) -> str:
    """Format tasks for display."""
    if not tasks:
        return f"No {task_type or ''} tasks found."

    type_names = {
        "habits": "Habits",
        "dailys": "Dailies",
        "todos": "To-Dos",
        "rewards": "Rewards"
    }

    title = f"📋 {type_names.get(task_type, 'All')} Tasks"
    lines = [title, "=" * 50]

    for task in tasks:
        # Status emoji
        if task.type == "habit":
            status = "✅"  # Habits have up/down, simplified
        elif task.type == "daily":
            status = "✅" if task.completed else "⬜"
        elif task.type == "todo":
            status = "✅" if task.completed else "⬜"
        elif task.type == "reward":
            status = f"💰 {task.priority}"
        else:
            status = ""

        # Priority emoji
        priority_emoji = {0.1: "🟢", 1: "🔵", 1.5: "🟡", 2: "🔴"}.get(task.priority, "")

        # Truncate long text
        text = task.text[:50] + "..." if len(task.text) > 50 else task.text

        lines.append(f"{status} {priority_emoji} {text}")

    return "\n".join(lines)


def format_score_result(result: Dict[str, Any]) -> str:
    """Format scoring result for display."""
    parts = ["🎊 Action successful!"]

    if result.get("exp"):
        parts.append(f"+{result['exp']} EXP")
    if result.get("gp"):
        parts.append(f"+{result['gp']:.2f} GP")
    if result.get("mp"):
        parts.append(f"+{result['mp']} MP")
    if result.get("lvl"):
        parts.append(f"🎉 Leveled up to {result['lvl']}!")

    return " | ".join(parts)


def format_checklist(checklist: List[Dict[str, Any]], task_text: str = "") -> str:
    """Format checklist items for display."""
    if not checklist:
        return f"No checklist items {'for ' + task_text if task_text else ''}."

    lines = [f"📝 Checklist{f' - {task_text}' if task_text else ''}", "=" * 50]
    for item in checklist:
        status = "✅" if item.get("completed") else "⬜"
        text = item.get("text", "")
        item_id = item.get("id", "")
        lines.append(f"{status} {text} (ID: {item_id})")

    return "\n".join(lines)


def format_tags(tags: List[Dict[str, Any]]) -> str:
    """Format tags for display."""
    if not tags:
        return "No tags found."

    lines = ["🏷️ Tags", "=" * 50]
    for tag in tags:
        name = tag.get("name", "Unnamed")
        tag_id = tag.get("id", "")
        lines.append(f"• {name} (ID: {tag_id})")

    return "\n".join(lines)


def format_inventory(inventory: Dict[str, Any]) -> str:
    """Format inventory for display."""
    lines = ["🎒 Inventory", "=" * 50]

    # Gear
    gear = inventory.get("gear", {}).get("equipped", {})
    if gear:
        lines.append("\n⚔️ Equipped Gear:")
        for slot, item in gear.items():
            if item:
                lines.append(f"  {slot}: {item}")

    # Pets count
    pets = inventory.get("pets", {})
    owned_pets = sum(1 for v in pets.values() if v > 0 or v is True)
    lines.append(f"\n🐾 Pets: {owned_pets} owned")

    # Mounts count
    mounts = inventory.get("mounts", {})
    owned_mounts = sum(1 for v in mounts.values() if v is True)
    lines.append(f"🎠 Mounts: {owned_mounts} owned")

    # Food
    food = inventory.get("food", {})
    if food:
        food_count = sum(1 for v in food.values() if v > 0)
        lines.append(f"🍖 Food items: {food_count}")

    # Eggs
    eggs = inventory.get("eggs", {})
    if eggs:
        egg_count = sum(1 for v in eggs.values() if v > 0)
        lines.append(f"🥚 Eggs: {egg_count}")

    # Hatching potions
    potions = inventory.get("hatchingPotions", {})
    if potions:
        potion_count = sum(1 for v in potions.values() if v > 0)
        lines.append(f"🧪 Hatching Potions: {potion_count}")

    return "\n".join(lines)


def format_pets(pets: Dict[str, Any]) -> str:
    """Format pets for display."""
    lines = ["🐾 Pets", "=" * 50]

    # Group by base animal
    base_pets = {}
    for key, value in pets.items():
        if isinstance(value, bool) and value:
            # Owned pet
            if "-" in key:
                parts = key.split("-")
                base = parts[0]
                if base not in base_pets:
                    base_pets[base] = []
                base_pets[base].append(key)
        elif isinstance(value, int) and value > 0:
            # Pet with growth progress
            lines.append(f"🐣 {key}: {value}/50 (raising)")

    owned_count = 0
    for base, variants in sorted(base_pets.items()):
        owned_count += len(variants)
        lines.append(f"🐕 {base}: {', '.join(variants)}")

    if owned_count == 0:
        lines.append("(No fully raised pets yet)")

    return "\n".join(lines)


def format_mounts(mounts: Dict[str, Any]) -> str:
    """Format mounts for display."""
    lines = ["🎠 Mounts", "=" * 50]

    owned = [key for key, value in mounts.items() if value is True]
    owned.sort()

    if owned:
        # Group by base
        base_mounts = {}
        for mount in owned:
            if "-" in mount:
                parts = mount.split("-")
                base = parts[0]
                if base not in base_mounts:
                    base_mounts[base] = []
                base_mounts[base].append(mount)
            else:
                if "Other" not in base_mounts:
                    base_mounts["Other"] = []
                base_mounts["Other"].append(mount)

        for base, variants in sorted(base_mounts.items()):
            lines.append(f"🐴 {base}: {', '.join(variants)}")
    else:
        lines.append("(No mounts yet)")

    return "\n".join(lines)


def format_notifications(notifications: List[Dict[str, Any]]) -> str:
    """Format notifications for display."""
    if not notifications:
        return "📬 No notifications."

    lines = [f"📬 Notifications ({len(notifications)})", "=" * 50]

    for notif in notifications[:20]:  # Limit to first 20
        notif_id = notif.get("id", "")
        notif_type = notif.get("type", "")
        data = notif.get("data", {})
        text = data.get("text", {})

        # Get message text
        if isinstance(text, dict):
            message = text.get("en", str(text))
        else:
            message = str(text)

        # Truncate long messages
        if len(message) > 60:
            message = message[:57] + "..."

        seen = "✓" if notif.get("seen") else "○"
        lines.append(f"{seen} [{notif_type}] {message}")
        lines.append(f"   ID: {notif_id}")

    if len(notifications) > 20:
        lines.append(f"\n... and {len(notifications) - 20} more")

    return "\n".join(lines)


def format_shop(shop: Dict[str, Any], shop_type: str = "market") -> str:
    """Format shop inventory for display."""
    lines = [f"🏪 {shop_type.capitalize()}", "=" * 50]

    # Shop items can be in different structures
    if "equipment" in shop:
        equipment = shop["equipment"]
        if equipment:
            lines.append("\n⚔️ Equipment:")
            for category, items in equipment.items():
                if isinstance(items, dict):
                    for key, item in items.items():
                        if isinstance(item, dict):
                            name = item.get("text", key)
                            price = item.get("value", 0)
                            lines.append(f"  {name}: {price} GP")
                elif isinstance(items, list):
                    for item in items:
                        name = item.get("text", item.get("key", ""))
                        price = item.get("value", 0)
                        lines.append(f"  {name}: {price} GP")

    if "items" in shop:
        items = shop["items"]
        if items:
            lines.append("\n📦 Items:")
            for category, item_dict in items.items():
                if isinstance(item_dict, dict):
                    for key, item in item_dict.items():
                        if isinstance(item, dict):
                            name = item.get("text", key)
                            price = item.get("value", 0)
                            lines.append(f"  {name}: {price} GP")

    # Quest shop special handling
    if "quests" in shop:
        quests = shop["quests"]
        if quests:
            lines.append("\n📜 Quests:")
            for key, quest in quests.items():
                if isinstance(quest, dict):
                    name = quest.get("text", key)
                    price = quest.get("value", 0)
                    lines.append(f"  {name}: {price} GP")

    return "\n".join(lines)


def format_stats(stats: Dict[str, Any]) -> str:
    """Format user stats for display."""
    lines = ["📊 Stats", "=" * 50]

    # Basic stats
    lines.append(f"Level: {stats.get('lvl', 1)}")
    lines.append(f"HP: {stats.get('hp', 50):.1f} / 50")
    lines.append(f"EXP: {stats.get('exp', 0):.0f} / {stats.get('toNextLevel', 0):.0f}")
    lines.append(f"GP: {stats.get('gp', 0):.2f}")
    lines.append(f"MP: {stats.get('mp', 0):.1f} / {stats.get('maxMP', 0):.0f}")

    # Class
    class_name = stats.get("class", "warrior")
    lines.append(f"Class: {class_name}")

    # Strengths
    lines.append(f"\nSTR: {stats.get('str', 0):.1f}")
    lines.append(f"INT: {stats.get('int', 0):.1f}")
    lines.append(f"CON: {stats.get('con', 0):.1f}")
    lines.append(f"PER: {stats.get('per', 0):.1f}")

    return "\n".join(lines)