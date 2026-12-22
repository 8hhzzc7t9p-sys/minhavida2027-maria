# Gera public/suelen/ a partir do app principal: só Saúde (sem cigarro), Bíblia, Metas e Finanças.
# Dados ficam só no aparelho dela (chave própria no navegador), sem sincronizar com o app da Maria.
import os,re,json
ROOT=os.path.join(os.path.dirname(__file__),'..','public')
h=open(os.path.join(ROOT,'index.html'),encoding='utf-8').read()
def rep(a,b,n=1):
    global h
    c=h.count(a); assert c==n,(c,a[:90]); h=h.replace(a,b)
NOME="Suelen"
rep('const LS="vida2027-v1";','const LS="theris-suelen-v1";')
rep('function syStart(){if(!syAvail())return;','function syStart(){return;')
rep('const VIEWS=[["inicio","Início"],["estudos","Estudos"],["oab","Treino OAB"],["saude","Saúde"],','const VIEWS=[["inicio","Início"],["saude","Saúde"],')
rep('const cfg=()=>({name:"Maria",water:4,quit:"2026-12-07",','const cfg=()=>({name:"'+NOME+'",water:2.5,quit:"",')
rep('(c.name||"Maria")','(c.name||"'+NOME+'")')
rep('const n=cfg().name||"Maria";','const n=cfg().name||"'+NOME+'";')
rep('<div class="av" id="avL">M</div><div><b id="meN">Maria</b><span>OAB 48 · PGE-RJ</span></div>','<div class="av" id="avL">S</div><div><b id="meN">'+NOME+'</b><span>THERIS 2027</span></div>')
rep('<h1 id="hHi">Olá, Maria</h1>','<h1 id="hHi">Olá, '+NOME+'</h1>')
rep('<p id="hSub">Estudo, saúde, fé e dinheiro no mesmo lugar.</p>','<p id="hSub">Saúde, fé, metas e dinheiro no mesmo lugar.</p>')
rep('''      <div><b class="dot" id="hSmoke">0</b><span>dias sem fumar</span></div>
      <div><b class="dot" id="hOab">0</b><span id="hOabL">dias até a OAB 48</span></div>
      <div><b class="dot" id="hMin">0</b><span>minutos de estudo hoje</span></div>
      <div><b class="dot" id="hQ">0</b><span>questões hoje</span></div>''','''      <div><b class="dot" id="hSmoke">0</b><span>treinos nesta semana</span></div>
      <div><b class="dot" id="hOab">0</b><span>litros de água hoje</span></div>
      <div><b class="dot" id="hMin">0</b><span>dias com Bíblia na semana</span></div>
      <div><b class="dot" id="hQ">0</b><span>passos das metas feitos</span></div>''')
i=h.index('  $("#hSmoke").textContent=Math.max(0,diffD(c.quit');j=h.index('  $("#iVer").textContent=c.ver;')
h=h[:i]+'''  {const mon=monday(t);let tr=0,bb=0;for(let k=0;k<7;k++){const d=addD(mon,k),o=day(d);tr+=(o.tr||[]).length;const b=o.bib||{};if(b.pv||b.ot||b.nt)bb++}
   $("#hSmoke").textContent=tr;$("#hOab").textContent=((day(t).water||0)/1000).toLocaleString("pt-BR",{maximumFractionDigits:1});$("#hMin").textContent=bb;
   $("#hQ").textContent=goals().reduce((s,g)=>s+(g.steps||[]).filter(x=>x.ok).length,0)}
'''+h[j:]
rep('''  weekBars("#iWeek",monday(t),t);
  const wk=weekStats(monday(t));$("#iWeekT").textContent=`${hm(wk.sec)} nesta semana · ${wk.q} questões`;''','')
rep('items=[["Pomodoro de estudo",studySec(t)>0],["Questões do dia",qDay(t).n>0],["Treino"','items=[["Treino"')
rep('<div class="card"><div class="hd"><h3>Estudo da semana</h3><a class="btn sm" href="#estudos">Pomodoro</a></div><div class="bars" id="iWeek"></div><p class="mute sm" id="iWeekT"></p></div>','')
rep('O plano da Bíblia toda começa em 1º de janeiro. Até lá: Jeremias e Mateus.','O plano da Bíblia toda começa em 1º de janeiro. Até lá: Salmos e João.')
rep('O plano anual começa em 1º de janeiro de 2027. Até lá, siga em Jeremias e Mateus.','O plano anual começa em 1º de janeiro de 2027. Até lá, leia Salmos e João.')
rep('const CUR=[["Jeremias","JER",52],["Mateus","MAT",28]];','const CUR=[["Salmos","PSA",150],["João","JHN",21]];')
h=re.sub(r'const FRASES=\[.*?\];','const FRASES='+json.dumps(["Um dia de cada vez também é um jeito de chegar.","Constância vence intensidade.","Você não precisa de vontade, precisa de começar.","Quem planta todo dia colhe sem susto.","O cansaço passa. O que você construiu fica.","Hoje conta. Mesmo se for pouco.","Disciplina é cuidar de quem você vai ser.","Devagar ainda é para a frente.","Você já venceu coisas mais difíceis que esta.","Descansar também faz parte do caminho.","Cuide do seu corpo: é o único lugar onde você mora.","Pequenos passos, todos os dias, mudam um ano inteiro.","Beba água, mexa o corpo, fale com Deus.","Seu ritmo é o certo para você.","Guardar um pouco hoje é liberdade amanhã.","O que você repete, você vira.","Gratidão primeiro, o resto vem depois.","Não compare o seu começo com o meio de ninguém.","Treino feito é promessa cumprida com você mesma.","Deus está no controle, e você está no caminho."],ensure_ascii=False)+';',h,count=1,flags=re.S)
rep('let trSel="CrossFit";','let trSel="Musculação";')
# metas
rep('<p>Carreira jurídica, provas, dinheiro e fé, com passos marcáveis.</p>','<p>Saúde, fé, dinheiro e sonhos, com passos marcáveis.</p>')
rep('<p class="sm mute">Datas da OAB conforme o calendário divulgado para o Exame 48 (a 2ª fase é data provável). PGE-RJ: comissão do novo concurso formada em 17/11/2026, ainda sem edital nem data de prova.</p>','')
rep('ev=[["2026-12-07","Parei de fumar"],["2027-01-01","Começa o plano da Bíblia toda"],["2027-01-10","OAB 48 · 1ª fase"],["2027-02-28","OAB 48 · 2ª fase (data provável)"],["","PGE-RJ · edital ainda não publicado"],["2027-12-31","Fim do ano: conferir as metas"]]',
    'ev=[["2027-01-01","Começa o plano da Bíblia toda"],["2027-03-31","Fim do 1º trimestre: revisar as metas"],["2027-06-30","Metade do ano: medidas e reserva"],["2027-12-31","Fim do ano: conferir as metas"]]')
i=h.index('const SUG=[');j=h.index('];',i)+2
h=h[:i]+'const SUG='+json.dumps([
 {"title":"Treinar 3 vezes por semana","area":"Saúde","due":"2027-12-31","steps":["Escolher os dias fixos de treino","Registrar cada treino no app","Completar o primeiro mês sem falhar"]},
 {"title":"Beber água todo dia","area":"Saúde","due":"2027-12-31","steps":["Definir a meta de litros em Ajustes","Bater a meta 7 dias seguidos","Bater a meta 30 dias seguidos"]},
 {"title":"Acompanhar medidas e peso","area":"Saúde","due":"2027-12-31","steps":["Tirar as medidas da primeira semana","Medir de novo a cada mês","Comparar em junho e em dezembro"]},
 {"title":"Ler a Bíblia toda em 2027","area":"Fé","due":"2027-12-31","steps":["Seguir o plano diário","Escrever no diário o que entendi","Terminar o Antigo e o Novo Testamento"]},
 {"title":"Guardar dinheiro todo mês","area":"Finanças","due":"2027-12-31","steps":["Definir a meta de reserva em Finanças","Guardar no dia em que o dinheiro entra","Revisar os gastos no fim de cada mês"]},
 {"title":"Um jejum por mês","area":"Fé","due":"2027-12-31","steps":["Escolher o dia do mês","Definir o propósito de cada jejum","Anotar o que Deus falou"]}],ensure_ascii=False)+';'+h[j:]
rep('placeholder="Quem eu quero ser no fim de 2027? Onde quero estar na carreira, na saúde, com Deus e com o dinheiro?"','placeholder="Quem eu quero ser no fim de 2027? Onde quero estar na saúde, com Deus, com o dinheiro e nos meus sonhos?"')
# rotina genérica
rep('const RWD=["dom","cf","hk","cf","hk","cf","hk"];','const RWD=["sd","sv","sv","sv","sv","sv","sb"];')
rep('const RDEF={','const RDEF={sv:[],sb:[],sd:[],')
rep('+`<div></div><button class="rtadd" id="rtAddL">+ Incluir na rotina deste dia</button>`','+(it.length?"":`<div></div><p class="sm mute" style="margin:4px 0">Sua rotina ainda está vazia. Inclua o que você faz neste dia, como treino, trabalho, devocional ou estudo, e escolha se repete toda semana ou todos os dias.</p>`)+`<div></div><button class="rtadd" id="rtAddL">+ Incluir na rotina deste dia</button>`')
# caminhos a partir de /suelen/
rep('fetch("biblia/"+(i+1)+".json")','fetch("/biblia/"+(i+1)+".json")')
rep('navigator.serviceWorker.register("sw.js")','navigator.serviceWorker.register("/sw.js")')
rep('<link rel="apple-touch-icon" href="icon-180.png?v=2">','<link rel="apple-touch-icon" href="/icon-180.png?v=2">')
rep('<link rel="icon" type="image/png" href="icon-192.png?v=2">','<link rel="icon" type="image/png" href="/icon-192.png?v=2">')
assert 'src="icon' not in h and "url(icon" not in h
# esconder o que não é dela
rep('</body>','''<style id="suelen">
.card.smoke,#syBox,#v-estudos,#v-oab{display:none!important}
#v-saude>.g2{grid-template-columns:minmax(0,1fr)}
.row:has(>label>[data-cfg=quit]),.row:has(>label>[data-cfg=pomo]),.card:has(#subjT){display:none!important}
</style>
</body>''')
assert '"estudos"' not in h.split('const VIEWS=')[1][:120]
os.makedirs(os.path.join(ROOT,'suelen'),exist_ok=True)
open(os.path.join(ROOT,'suelen','index.html'),'w',encoding='utf-8').write(h)
man=json.load(open(os.path.join(ROOT,'manifest.webmanifest')))
man.update({"name":"THERIS","short_name":"THERIS","start_url":"/suelen/","scope":"/suelen/","id":"/suelen/"})
for ic in man.get("icons",[]):
    if not ic["src"].startswith("/"):ic["src"]="/"+ic["src"]
json.dump(man,open(os.path.join(ROOT,'suelen','manifest.webmanifest'),'w'),ensure_ascii=False,indent=1)
print('ok')
