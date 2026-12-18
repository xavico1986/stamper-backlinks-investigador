#!/usr/bin/env python3
"""Motor independiente de backlinks. Sin API ni registro. Requiere Python, C++, gzip y curl."""
import argparse, csv, gzip, json, re, subprocess as sp, tempfile, sys
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlsplit
ROOT=Path(__file__).resolve().parent

def domain(s):
    s=s.strip().lower(); s=urlsplit(s if '://' in s else 'https://'+s).hostname or ''
    if s.startswith('www.'): s=s[4:]
    s=s.rstrip('.').encode('idna').decode()
    if not re.fullmatch(r'[a-z0-9-]+(?:\.[a-z0-9-]+)+',s): raise ValueError('Dominio inválido: '+s)
    return s

def reverse(s):return '.'.join(reversed(s.split('.')))

def tsv(path):
    with path.open(encoding='utf8') as f:
        for l in f:
            if l.strip(): yield l.rstrip('\n').split('\t')

def write_lines(path,values):path.write_text(''.join(str(v)+'\n' for v in sorted(values)),encoding='utf8')

def run_scan(mode,filt,src,out,binary):
    print('Procesando:',mode,flush=True)
    # Descarga por flujo: no se almacena el archivo de aristas ni su contenido descomprimido.
    with out.open('wb') as dest:
        fetch=None; source=None; dec=None; scanner=None
        try:
            if str(src).startswith('https://'):
                fetch=sp.Popen(['curl','--fail','--silent','--show-error','--connect-timeout','30',str(src)],stdout=sp.PIPE)
                source=fetch.stdout
            else: source=open(src,'rb')
            dec=sp.Popen(['gzip','-dc'],stdin=source,stdout=sp.PIPE);source.close()
            scanner=sp.Popen([str(binary),mode,str(filt)],stdin=dec.stdout,stdout=dest);dec.stdout.close()
            codes=[scanner.wait(),dec.wait()]
            if fetch:codes.append(fetch.wait())
            if any(codes):raise RuntimeError(f'Flujo incompleto ({mode}): {codes}; no se publicarán resultados parciales')
        finally:
            for p in (scanner,dec,fetch):
                if p and p.poll() is None:p.terminate();p.wait()
            if source and not source.closed:source.close()

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--config',type=Path,default=ROOT/'config.json');ap.add_argument('--out',type=Path,default=ROOT/'resultados');ap.add_argument('--fixture',type=Path,help='Carpeta con vertices.txt.gz, edges.txt.gz y opcional ranks.txt.gz');a=ap.parse_args()
    cfg=json.loads(a.config.read_text());release=cfg['release'];
    if not re.fullmatch(r'cc-main-\d{4}-[a-z]{3}-[a-z]{3}-[a-z]{3}',release):raise ValueError('Release inválido')
    own={domain(x) for x in cfg['propios']}; groups={g:{domain(x) for x in ds} for g,ds in cfg['grupos_competidores'].items()};competitors=set().union(*groups.values()); excluded={domain(x) for x in cfg.get('excluir_candidatos',[])}|own|competitors
    if own&competitors:raise ValueError('Un dominio está configurado como propio y competidor')
    if not own or not competitors:raise ValueError('Se requiere al menos un dominio propio y un competidor')
    seen=set()
    for g,ds in groups.items():
        if seen&ds:raise ValueError('Dominio repetido en grupos competidores')
        seen|=ds
    wanted=own|competitors; revs={reverse(x) for x in wanted}; base=f'https://data.commoncrawl.org/projects/hyperlinkgraph/{release}/domain/{release}-domain-'
    def source(name):return a.fixture/f'{name}.txt.gz' if a.fixture else base+name+'.txt.gz'
    a.out.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        t=Path(tmp);binary=t/'scan';sp.run(['g++','-std=c++17','-O3',str(ROOT/'scan.cpp'),'-o',str(binary)],check=True)
        write_lines(t/'wanted',revs);run_scan('targets',t/'wanted',source('vertices'),t/'targets',binary)
        byid={int(r[0]):reverse(r[1]) for r in tsv(t/'targets')}; missing=sorted(wanted-set(byid.values()))
        if not (competitors&set(byid.values())):raise RuntimeError('Ningún competidor encontrado en la edición')
        write_lines(t/'target_ids',byid);run_scan('edges',t/'target_ids',source('edges'),t/'edges',binary)
        links=defaultdict(set)
        for r in tsv(t/'edges'):links[int(r[0])].add(byid[int(r[1])])
        if links:
            write_lines(t/'source_ids',links);run_scan('names',t/'source_ids',source('vertices'),t/'names',binary)
            names={int(r[0]):reverse(r[1]) for r in tsv(t/'names')}
            if set(links)-set(names):raise RuntimeError('IDs de origen sin resolver; datos inconsistentes')
        else:names={}
        rows=[]
        for k,ds in links.items():
            d=names[k]; own_hit=sorted(own&ds); comp=sorted(competitors&ds); hits=sorted(g for g,x in groups.items() if ds&x)
            rows.append({'dominio':d,'grupos_competidores':hits,'competidores_enlazados':comp,'propios_enlazados':own_hit,'propios_sin_enlace_en_muestra':sorted((own&set(byid.values()))-ds),'propios_sin_datos':sorted(own&set(missing)),'excluido':d in excluded,'estado':'PENDIENTE_VERIFICACION','fuente':release,'tipo':'conexion_dominio_no_verificada','pagerank_pos':None,'harmonic_pos':None})
        rank={}
        if cfg.get('incluir_rank') and rows:
            write_lines(t/'rank_filter',{reverse(r['dominio']) for r in rows});run_scan('ranks',t/'rank_filter',source('ranks'),t/'ranks',binary)
            for r in tsv(t/'ranks'):
                try:rank[reverse(r[4])]=(int(r[2]),int(r[0]))
                except (ValueError,IndexError):raise RuntimeError('Formato de rankings no reconocido')
            if not rank:raise RuntimeError('No se pudo relacionar ningún ranking con los candidatos')
        for r in rows:r['pagerank_pos'],r['harmonic_pos']=rank.get(r['dominio'],(None,None))
        rows.sort(key=lambda r:(-len(r['grupos_competidores']),r['pagerank_pos'] if r['pagerank_pos'] is not None else 10**12,-len(r['competidores_enlazados']),r['dominio']))
        candidates=[r for r in rows if not r['excluido'] and r['competidores_enlazados'] and r['propios_sin_enlace_en_muestra']]
        limit=int(cfg.get('limite_candidatos',500));summary={'modo':'PRUEBA_SIMULADA' if a.fixture else 'COMMON_CRAWL','release':release,'dominios_buscados':sorted(wanted),'no_encontrados':missing,'origenes':len(rows),'referencias_por_objetivo':{d:(None if d in missing else sum(d in ds for ds in links.values())) for d in sorted(wanted)},'candidatos_totales':len(candidates),'candidatos_exportados':len(candidates[:limit]),'oportunidades_verificadas':0,'advertencia':'La ausencia de enlace en la muestra no demuestra que no exista. El grafo incluye enlaces técnicos y no identifica URL ni rel.'}
        data={'resumen':summary,'candidatos':candidates[:limit]}
        fields=['dominio','grupos_competidores','competidores_enlazados','propios_enlazados','propios_sin_enlace_en_muestra','propios_sin_datos','excluido','estado','fuente','tipo','pagerank_pos','harmonic_pos']
        for name,records in [('candidatos',candidates[:limit]),('todos_los_origenes',rows)]:
            with (a.out/f'{name}.csv').open('w',newline='',encoding='utf-8-sig') as f:
                w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows({k:'; '.join(v) if isinstance(v,list) else v for k,v in r.items()} for r in records)
        (a.out/'informe.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
        print(json.dumps(summary,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
