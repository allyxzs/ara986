"""Página-objeto: mesa de gabinete — madeira, gráficos impressos
inclinados, carimbo circular de evidência simulada, xícara e caneta."""

PAGINA_HTML = """<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ARA 986 — Políticas Públicas em Dados</title>
<style>
*{box-sizing:border-box}body{margin:0;font-family:Georgia,serif;background:#4a3520;color:#3a2f22}
header{padding:22px 28px 4px;color:#f3ead8}h1{margin:0;font-size:30px}.sub{color:#d8c9a8;margin:4px 0}
.aviso{display:inline-block;background:#fff3cd;color:#3a2f22;border:1px dashed #a67c00;padding:5px 10px;border-radius:4px;font-size:13px}
.mesa{position:relative;margin:16px 28px;padding:26px;background:repeating-linear-gradient(93deg,#6b4a2f 0 90px,#5f4028 90px 94px);border:4px solid #3a2a18;border-radius:12px;min-height:430px}
.papel{background:#fdfaf2;padding:20px 22px;box-shadow:3px 5px 10px #0007;max-width:640px;transform:rotate(-1deg)}
.papel h2{margin-top:0}.papel2{position:absolute;right:36px;top:120px;width:300px;transform:rotate(2.4deg)}
.carimbo{position:absolute;right:70px;top:34px;width:150px;height:150px;border:4px double #b3392e;border-radius:50%;color:#b3392e;display:flex;align-items:center;justify-content:center;text-align:center;font-weight:bold;transform:rotate(-14deg);opacity:.85;padding:14px}
.xicara{position:absolute;right:330px;bottom:34px;width:74px;height:74px;border-radius:50%;background:#fdfaf2;border:3px solid #cbbfa0}
.xicara::after{content:"";position:absolute;inset:12px;border-radius:50%;background:#4a2c14}
.caneta{position:absolute;left:56px;bottom:26px;width:190px;height:10px;background:#31597f;border-radius:5px;transform:rotate(-24deg)}
select,button{font-family:inherit;padding:8px 10px;border-radius:6px}
button{background:#2e7d4f;color:#fff;border:0;cursor:pointer}
.barra{height:16px;background:#e8ddc4;position:relative;margin:10px 0}
.ic{position:absolute;top:3px;height:10px;background:#a67c00}
.zero{position:absolute;left:50%;top:0;width:2px;height:16px;background:#3a2f22}
.ponto{position:absolute;top:1px;width:14px;height:14px;border-radius:50%;background:#3a2f22}
table{width:100%;border-collapse:collapse;font-size:14px}
th,td{padding:6px 8px;border-bottom:1px solid #e0d3b4;text-align:left}
@media(max-width:860px){.papel2{position:static;margin-top:18px}.xicara{display:none}}
</style></head><body>
<header><h1>🗂️ ARA 986 — Políticas Públicas em Dados</h1>
<p class="sub">Mesa de gabinete: gráficos impressos, antes/depois, grupo de controle de brinquedo e incerteza à mostra.</p>
<span class="aviso">SIMULAÇÃO ROTULADA — indicadores fictícios, não avalia política real.</span></header>
<section class="mesa" aria-label="Mesa de gabinete com papéis">
<div class="carimbo">EVIDÊNCIA<br>SIMULADA<br>ARA 986</div>
<article class="papel"><h2 id="politica">carregando…</h2>
<label>Indicador fictício:
<select id="seletor"></select></label>
<p id="detalhe"></p>
<div class="barra"><div class="zero"></div><div class="ic" id="ic"></div><div class="ponto" id="ponto"></div></div>
<p id="veredito"></p>
<button id="recarregar">Recarregar demo</button></article>
<article class="papel papel2"><h2>Resumo do dossiê</h2><div id="resumo">carregando…</div></article>
<div class="xicara"></div><div class="caneta"></div>
</section>
<script>
let estado=null;
function mostrar(){
  const ind=estado.indicadores[+document.getElementById('seletor').value];
  document.getElementById('detalhe').textContent=
    'Tratamento fictício: '+ind.tratamento.antes+' → '+ind.tratamento.depois+' '+ind.unidade+
    ' · Controle de brinquedo: '+ind.controle.antes+' → '+ind.controle.depois+' '+ind.unidade+
    ' · Efeito DiD: '+(ind.efeito_did>=0?'+':'')+ind.efeito_did+' (IC95 '+ind.ic95[0]+' a '+ind.ic95[1]+')';
  const lo=ind.ic95[0],hi=ind.ic95[1],max=Math.max(Math.abs(lo),Math.abs(hi),0.001);
  const pos=v=>50+v/max*46;
  const ic=document.getElementById('ic');
  ic.style.left=pos(lo)+'%';ic.style.width=(pos(hi)-pos(lo))+'%';
  document.getElementById('ponto').style.left='calc('+pos(ind.efeito_did)+'% - 7px)';
  document.getElementById('veredito').textContent='Veredito do modelo: '+ind.veredito+'.';
}
async function carregar(){
  estado=await (await fetch('/api/demo')).json();
  document.getElementById('politica').textContent=estado.politica;
  document.getElementById('seletor').innerHTML=estado.indicadores.map((i,n)=>'<option value="'+n+'">'+i.nome+'</option>').join('');
  const r=estado.resumo;
  document.getElementById('resumo').innerHTML=
    '<table><tr><th>favoráveis</th><td>'+r.favoraveis+'</td></tr>'+
    '<tr><th>inconclusivos</th><td>'+r.inconclusivos+'</td></tr>'+
    '<tr><th>desfavoráveis</th><td>'+r.desfavoraveis+'</td></tr>'+
    '<tr><th>custo fictício</th><td>R$ '+estado.custo_total+'</td></tr>'+
    '<tr><th>por beneficiado</th><td>R$ '+estado.custo_por_beneficiado+'</td></tr></table>'+
    '<p><small>Carimbo de evidência simulada: número bonito sem incerteza não entra no dossiê.</small></p>';
  mostrar();
}
document.getElementById('seletor').addEventListener('change',mostrar);
document.getElementById('recarregar').addEventListener('click',carregar);
carregar();
</script></body></html>
"""
