"""Read-only discovery of Roblox experience templates; never creates resources."""
import json
import urllib.request

URL = 'https://develop.roblox.com/v1/gametemplates'

def main():
    with urllib.request.urlopen(URL, timeout=30) as response:
        data = json.load(response)
    if not isinstance(data, (dict, list)):
        raise ValueError('Unexpected template response')
    print(json.dumps(data, indent=2))

if __name__ == '__main__':
    main()
