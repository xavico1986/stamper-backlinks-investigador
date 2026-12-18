import gzip,json,tempfile,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as temp:
 p=Path(temp);cfg={'release':'cc-main-2026-sep-oct-nov','propios':['uno.com.mx','dos.com.mx'],'grupos_competidores':{'Grupo A':['a.com.mx','a2.com.mx'],'Grupo B':['b.com.mx']},'excluir_candidatos':['red.com.mx'],'incluir_rank':True}
 (p/'config.json').write_text(json.dumps(cfg))
 domains=['uno.com.mx','dos.com.mx','a.com.mx','a2.com.mx','b.com.mx','directorio.com.mx','revista.com.mx','red.com.mx','otro.com.mx']
 rev=lambda d:'.'.join(reversed(d.split('.')))
 edges=[(5,2),(5,3),(5,4),(6,0),(6,2),(7,2),(8,0),(5,2)]
 for file,content in {'vertices':''.join(f'{i}\t{rev(d)}\t1\n' for i,d in enumerate(domains)),'edges':''.join(f'{s}\t{d}\n' for s,d in edges),'ranks':''.join(f'{i+1}\t0.1\t{i+1}\t0.01\t{rev(d)}\t1\n' for i,d in enumerate(domains))}.items():
  with gzip.open(p/(file+'.txt.gz'),'wt') as f:f.write(content)
 subprocess.run([sys.executable,str(ROOT/'investigar.py'),'--fixture',str(p),'--config',str(p/'config.json'),'--out',str(p/'out')],check=True)
 data=json.loads((p/'out/informe.json').read_text());rows=data['candidatos'];assert len(rows)==2;assert rows[0]['dominio']=='directorio.com.mx';assert len(rows[0]['grupos_competidores'])==2;assert len(rows[0]['competidores_enlazados'])==3;assert rows[1]['propios_sin_enlace_en_muestra']==['dos.com.mx'];assert data['resumen']['oportunidades_verificadas']==0;assert rows[0]['pagerank_pos']==6;assert data['resumen']['modo']=='PRUEBA_SIMULADA'
 print('OK: grupos, exclusiones, duplicados, gap por sitio, ranking y marcado de prueba.')
