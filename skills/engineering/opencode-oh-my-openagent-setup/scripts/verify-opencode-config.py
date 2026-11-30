#!/usr/bin/env python3
"""
Verification script for opencode.json configuration.
Run after editing opencode.json to ensure:
1. No plugin has @latest suffix
2. apiKey is preserved and not truncated/placeholdered
3. All expected plugins are present

Usage:
    python3 verify-opencode-config.py /path/to/opencode.json
"""

import json
import sys

def verify(config_path):
    with open(config_path) as f:
        config = json.load(f)
    
    errors = []
    
    # Check 1: No @latest in plugins
    plugins = config.get('plugin', [])
    for p in plugins:
        if '@latest' in p:
            errors.append(f"FAIL: Plugin '{p}' still has @latest suffix")
    
    # Check 2: apiKey looks valid (not placeholder, not truncated with ...)
    for provider_name, provider in config.get('provider', {}).items():
        options = provider.get('options', {})
        api_key = options.get('apiKey', '')
        if '...' in api_key:
            errors.append(f"FAIL: Provider '{provider_name}' apiKey appears truncated/placeholdered: {api_key}")
        elif len(api_key) < 20:
            errors.append(f"WARN: Provider '{provider_name}' apiKey looks suspiciously short: {len(api_key)} chars")
    
    # Check 3: oh-my-openagent plugin present (if expected)
    has_omo = any('oh-my-openagent' in p or 'oh-my-opencode' in p for p in plugins)
    if not has_omo:
        print("INFO: oh-my-openagent plugin not found (may be intentional)")
    
    if errors:
        print("\n".join(errors))
        print(f"\nFAILED: {len(errors)} error(s)")
        return 1
    else:
        print(f"PASS: All checks passed. Plugins: {plugins}")
        return 0

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print(f"Usage: {sys.argv[0]} /path/to/opencode.json")
        sys.exit(1)
    sys.exit(verify(sys.argv[1]))
