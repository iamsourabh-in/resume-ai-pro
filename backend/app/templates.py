from typing import List, Dict

# For initial scaffolding store templates in-memory. Later move to DB.
_TEMPLATES = [
    {
        "id": "classic-1",
        "name": "Classic Clean",
        "description": "Two-column clean resume",
        "html": "<html><body><h1>{{name}}</h1><div>{{content}}</div></body></html>",
        "css": "body { font-family: Arial, sans-serif; margin: 24px; } h1 { color: #222; }",
    }
]


def list_templates() -> List[Dict]:
    return [{"id": t["id"], "name": t["name"], "description": t["description"]} for t in _TEMPLATES]


def get_template(template_id: str) -> Dict:
    for t in _TEMPLATES:
        if t["id"] == template_id:
            return t
    raise KeyError("template not found")
