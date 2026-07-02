import fileManip as fm
import json



def cleanFolder(config):
    if not config["running"]: return
    folder = config["folders"]
    for rule in config["rules"]:
        if rule["wildcard"] == "" or rule["wildcard"] == " ": continue
        matches = list(fm.searchFile(filename = rule["wildcard"], dir = folder, files = True, folders = False, rec = False))
        for matchPath in matches:
            try:
                print(f"moving {matchPath}")
                fm.moveFile(filepath = matchPath, dest = rule["dest"])
            except:
                pass


if __name__ == "__main__":
    configs = []
    while True:
        with open("config.json") as f:
            configs = json.loads(f.read())
        for cn in configs:
            cleanFolder(cn)
        