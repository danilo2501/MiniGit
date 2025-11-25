#!/usr/bin/env python3
import os, sys, json, shutil, datetime

REPO='.minigit'
COMMITS='commits'
OBJECTS='objects'
STAGE_FILE='stage.json'

def repo_path(*p): return os.path.join(REPO,*p)

def init_repo():
    if os.path.exists(REPO):
        print('Repositorio ya inicializado')
        return
    os.makedirs(repo_path(COMMITS))
    os.makedirs(repo_path(OBJECTS))
    with open(repo_path(STAGE_FILE),'w') as f: json.dump([],f)
    print('MiniGit inicializado')

def load_stage():
    with open(repo_path(STAGE_FILE)) as f: return json.load(f)

def save_stage(s):
    with open(repo_path(STAGE_FILE),'w') as f: json.dump(s,f,indent=2)

def add(file):
    if not os.path.exists(file):
        print('Archivo no existe')
        return
    stage=load_stage()
    if file not in stage:
        stage.append(file)
        save_stage(stage)
    print(f'Agregado {file}')

def commit(msg):
    stage=load_stage()
    if not stage:
        print('Nada para commitear')
        return
    cid=datetime.datetime.now().strftime('%Y%m%d%H%M%S')
    commit_data={'id':cid,'msg':msg,'files':[]}
    for f in stage:
        vfile=f"{os.path.basename(f)}_{cid}"
        shutil.copyfile(f, repo_path(OBJECTS, vfile))
        commit_data['files'].append({'name':f,'object':vfile})
    with open(repo_path(COMMITS, cid+'.json'),'w') as f: json.dump(commit_data,f,indent=2)
    save_stage([])
    print('Commit',cid)

def restore(cid):
    cfile=repo_path(COMMITS,cid+'.json')
    if not os.path.exists(cfile):
        print('Commit no existe')
        return
    with open(cfile) as f: data=json.load(f)
    for entry in data['files']:
        shutil.copyfile(repo_path(OBJECTS, entry['object']), entry['name'])
    print('Restaurado',cid)

def main():
    if len(sys.argv)<2:
        print('Uso: minigit <init|add|commit|restore>')
        return
    cmd=sys.argv[1]
    if cmd=='init': init_repo()
    elif cmd=='add':
        if len(sys.argv)<3: print('Specify file'); return
        add(sys.argv[2])
    elif cmd=='commit':
        if len(sys.argv)<3: print('Specify msg'); return
        commit(sys.argv[2])
    elif cmd=='restore':
        if len(sys.argv)<3: print('Specify id'); return
        restore(sys.argv[2])
    else: print('Comando no válido')

if __name__=='__main__': main()
