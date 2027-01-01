import copy


def merge_claude_settings(current, fragment):
    merged = copy.deepcopy(current)
    for key, value in fragment.items():
        existing = merged.get(key)
        if isinstance(value, dict) and isinstance(existing, dict):
            merged[key] = merge_claude_settings(existing, value)
        elif isinstance(value, list) and isinstance(existing, list):
            merged[key] = existing + [item for item in value if item not in existing]
        else:
            merged[key] = copy.deepcopy(value)
    return merged


class FilterModule:
    def filters(self):
        return {"merge_claude_settings": merge_claude_settings}
