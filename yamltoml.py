#!/usr/bin/env python3
"""yamltoml - Convert between JSON, basic YAML, and basic TOML."""
import json, argparse, sys, re

def parse_yaml_simple(text):
    """Parse simple YAML (flat/nested dicts, no anchors/aliases)."""
    result = {}
    stack = [(result, -1)]
    for line in text.split('\n'):
        stripped = line.strip()
        if not stripped or stripped.startswith('#'): continue
        indent = len(line) - len(line.lstrip())
        m = re.match(r'(\w[\w.-]*):\s*(.*)', stripped)
        if m:
            key, val = m.group(1), m.group(2).strip()
            while stack and stack[-1][1] >= indent:
                stack.pop()
            parent = stack[-1][0]
            if val:
                if val.lower() == 'true': val = True
                elif val.lower() == 'false': val = False
                elif val.startswith('"') and val.endswith('"'): val = val[1:-1]
                elif val.startswith("'") and val.endswith("'"): val = val[1:-1]
                else:
                    try: val = int(val)
                    except:
                        try: val = float(val)
                        except: pass
                parent[key] = val
            else:
                parent[key] = {}
                stack.append((parent[key], indent))
    return result

def to_yaml(data, indent=0):
    lines = []
    prefix = '  ' * indent
    if isinstance(data, dict):
        for k, v in data.items():
            if isinstance(v, (dict,)):
                lines.append(f"{prefix}{k}:")
                lines.append(to_yaml(v, indent + 1))
            elif isinstance(v, list):
                lines.append(f"{prefix}{k}:")
                for item in v:
                    lines.append(f"{prefix}  - {item}")
            else:
                val = json.dumps(v) if isinstance(v, str) and (':' in v or '#' in v) else v
                lines.append(f"{prefix}{k}: {val}")
    return '\n'.join(lines)

def to_toml(data, section=''):
    lines = []
    for k, v in data.items():
        if isinstance(v, dict):
            sec = f"{section}.{k}" if section else k
            lines.append(f"\n[{sec}]")
            lines.append(to_toml(v, sec))
        elif isinstance(v, str):
            lines.append(f'{k} = "{v}"')
        elif isinstance(v, bool):
            lines.append(f'{k} = {str(v).lower()}')
        elif isinstance(v, (int, float)):
            lines.append(f'{k} = {v}')
        elif isinstance(v, list):
            lines.append(f'{k} = {json.dumps(v)}')
    return '\n'.join(lines)

def main():
    p = argparse.ArgumentParser(description='Convert between JSON/YAML/TOML')
    p.add_argument('file', nargs='?', help='Input file')
    p.add_argument('-f', '--from-format', choices=['json','yaml','toml','auto'], default='auto')
    p.add_argument('-t', '--to-format', choices=['json','yaml','toml'], required=True)
    p.add_argument('-o', '--output')
    args = p.parse_args()

    text = open(args.file).read() if args.file else sys.stdin.read()

    # Detect format
    fmt = args.from_format
    if fmt == 'auto':
        if text.strip().startswith('{') or text.strip().startswith('['): fmt = 'json'
        elif '=' in text.split('\n')[0] and '[' in text: fmt = 'toml'
        else: fmt = 'yaml'

    # Parse
    if fmt == 'json': data = json.loads(text)
    elif fmt == 'yaml': data = parse_yaml_simple(text)
    else: print("TOML parsing not fully supported; use JSON or YAML input"); sys.exit(1)

    # Output
    if args.to_format == 'json': output = json.dumps(data, indent=2)
    elif args.to_format == 'yaml': output = to_yaml(data)
    elif args.to_format == 'toml': output = to_toml(data)

    if args.output:
        with open(args.output, 'w') as f: f.write(output)
    else:
        print(output)

if __name__ == '__main__':
    main()
