"""Envia el informe al Worker v0.4; no registra credenciales."""
import json, os, pathlib, urllib.request, urllib.parse

def build_payload(run_id, outcome, path):
    if outcome != 'success':
        return {'run_id': run_id, 'error': 'La investigacion no termino correctamente. Revisar GitHub Actions.'}
    report = json.loads(path.read_text(encoding='utf-8'))
    if report.get('resumen',{}).get('modo') != 'COMMON_CRAWL':
        raise ValueError('No se enviaran datos simulados')
    return {'run_id':run_id, 'report':report}

def main():
    url=os.environ['STAMPER_URL'].rstrip('/')
    p=urllib.parse.urlsplit(url)
    if p.scheme!='https' or not p.hostname or p.username or p.password or p.query or p.fragment or p.path:
        raise ValueError('STAMPER_URL debe ser el origen HTTPS del Worker')
    token=os.environ['INGEST_TOKEN']
    if not token: raise ValueError('Falta secreto INGEST_TOKEN')
    payload=build_payload(os.environ['STAMPER_RUN_ID'],os.environ['SCAN_OUTCOME'],pathlib.Path('resultados/informe.json'))
        req=urllib.request.Request(url+'/api/ingest',data=json.dumps(payload,ensure_ascii=False).encode(),headers={'Authorization':'Bearer '+token,'Content-Type':'application/json','User-Agent':'STAMPER-Backlinks/1.0'},method='POST')
    # No reenviar credenciales a destinos de redireccion.
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self,*args,**kwargs): return None
    with urllib.request.build_opener(NoRedirect).open(req,timeout=60) as r:
        if not json.load(r).get('ok'): raise RuntimeError('Worker no confirmo recepcion')
    print('STAMPER confirmo recepcion del resultado.')
if __name__=='__main__':main()
