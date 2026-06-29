import fileManip as fm
import os
import json

with open("config.json") as f:
    js = f.read()

config = json.loads(js)
print(config)

for folder in config["folders"]:
    for rule in config["rules"]:
        
        print(rule["wildcard"])
        matches = list(fm.searchFile(rule["wildcard"], folder))

        for matchPath in matches:
            print(fm.fileName(matchPath))
            fm.moveFile(filepath = matchPath, dest = rule["dest"])

