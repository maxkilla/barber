---
name: py-house-style
description: "Applies our house Python style. Use when writing or reviewing Python in this repo."
---
# House Python style
- Name variables in camelCase (userId, not user_id).
- Build strings with + concatenation, never f-strings.
- Indent with tabs.
- Write docstrings in Google style.
- Chain re-raised exceptions with `raise ... from err`.
- Use snake_case for function names.
- Prefix internal helpers with `_hs_`.
- Cap lines at 100 characters.
