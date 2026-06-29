import os
import shutil
import fnmatch
# import watchdog


def validatePath(path: str) -> str:
    path = ''.join('/' if c == '\\' else c for c in path)
    return path

def verifyExists(path: str) -> bool:
    return os.path.exists(path)

def isFolder(path: str) -> bool:
    return path[-1] in ['/', '\\']

def fileName(path: str) -> str:
    if isFolder(path): return ""
    path = validatePath(path)
    lastSl = path.rfind("/")
    if lastSl == -1: return ""
    return path[lastSl+1:]

def copyFile(filepath : str, dest : str) -> str:
    newFile = shutil.copy2(filepath, dest)
    print("Copied file to: " + newFile)
    return newFile

def deleteFile(filepath : str) -> bool:
    if os.path.exists(filepath):
        os.remove(filepath)
        return True
    else:
        print("File " + filepath + " doesn't exist")
        return False
    
def moveFile(filepath : str, dest : str) -> bool:
    if not os.path.exists(dest):
        os.makedirs(dest, exist_ok = True)
    if os.path.exists(dest + fileName(filepath)):
        return ""
    newPath = shutil.move(filepath, dest)
    return newPath

def deleteFolder(path: str, recursively = False) -> bool:
    if not os.path.exists(path):
        print("Folder doesn't exist")
        return False
    elif recursively:
        shutil.rmtree(path)
    else: 
        os.remove(path)
    return True



def searchFile(filename: str, dir: str= "C:/" ):
    try:
        with os.scandir(dir) as entries:
            for entry in entries:
                if entry.is_file() and fnmatch.fnmatch(entry.name,filename):
                    yield entry.path
                elif entry.is_dir(follow_symlinks=False):
                    # if fnmatch.fnmatch(entry.name,filename): yield entry.path
                    yield from searchFile(filename, entry.path)
                    
    except PermissionError:
        pass  

def searchFolder(filename: str, dir: str= "C:/" ):
    try:
        with os.scandir(dir) as entries:
            for entry in entries:
                if entry.is_dir(follow_symlinks=False):
                    if fnmatch.fnmatch(entry.name,filename): yield entry.path
                    yield from searchFile(filename, entry.path)
                    
    except PermissionError:
        pass  
