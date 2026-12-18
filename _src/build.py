# -*- coding: utf-8 -*-
"""Generatore del sito statico di Kinesiologia Studio.
Uso: python3 build.py  -> scrive i file HTML nella cartella ../sito-kinesiologia-studio (output).
I contenuti stanno in content.py e negli articoli (articoli/*.json).
"""
import json, os, re, html, shutil, datetime, urllib.request
from content import SITE, PAGES, PROBLEMI, RECENSIONI, TRATTAMENTI, REGALI

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, 'out')

def slugify(s):
    s = s.lower()
    s = re.sub(r"[àá]", "a", s); s = re.sub(r"[èé]", "e", s); s = re.sub(r"[ìí]", "i", s)
    s = re.sub(r"[òó]", "o", s); s = re.sub(r"[ùú]", "u", s)
    s = re.sub(r"[^a-z0-9]+", "-", s).strip('-')
    return s[:70]

def esc(s): return html.escape(s, quote=True)

def urlq(s):
    import urllib.parse
    return urllib.parse.quote(s, safe='')

def paras(text):
    """Testo con doppie righe vuote -> paragrafi. Supporta **grassetto** e liste con '- '."""
    out = []
    for block in text.strip().split('\n\n'):
        block = block.strip()
        if not block: continue
        if block.startswith('## '):
            out.append('<h2>%s</h2>' % inline(block[3:])); continue
        if block.startswith('### '):
            out.append('<h3>%s</h3>' % inline(block[4:])); continue
        if all(l.startswith('- ') for l in block.split('\n')):
            out.append('<ul>' + ''.join('<li>%s</li>' % inline(l[2:]) for l in block.split('\n')) + '</ul>'); continue
        if block.startswith('> '):
            out.append('<blockquote>%s</blockquote>' % inline(block[2:])); continue
        out.append('<p>%s</p>' % inline(block))
    return '\n'.join(out)

def inline(s):
    s = esc(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"\[(.+?)\]\((.+?)\)", r'<a href="\2">\1</a>', s)
    return s.replace('\n', '<br>')

# ---------- articoli ----------
def load_articles():
    arts = []
    for fn in sorted(os.listdir(os.path.join(ROOT, 'articoli'))):
        if fn.endswith('.json'):
            arts += json.load(open(os.path.join(ROOT, 'articoli', fn), encoding='utf-8'))
    today = datetime.date.today().isoformat()
    for a in arts:
        a['slug'] = a.get('slug') or slugify(a['title'])
        a['url'] = 'blog/%s.html' % a['slug']
        a['published'] = a.get('date', '2026-01-01') <= today
        a['excerpt'] = a.get('preview') or a['text'].split('\n\n')[0][:220].rsplit(' ', 1)[0] + '…'
    arts = [a for a in arts if a['published']]
    arts.sort(key=lambda a: a['date'], reverse=True)
    return arts

ANAT_URL = 'https://davidemcb.github.io/kinesiologia-studio/anatomia.json'

def load_anatomia():
    """Le voci di "Come funziona il corpo" sono le stesse dell'app: la fonte e'
    anatomia.json nel repo dell'app. Si scarica a ogni build, tenendo una copia
    locale come riserva se la rete non risponde."""
    cache = os.path.join(ROOT, 'anatomia.json')
    try:
        raw = urllib.request.urlopen(ANAT_URL, timeout=15).read().decode('utf-8')
        open(cache, 'w', encoding='utf-8').write(raw)
    except Exception:
        if not os.path.exists(cache): return []
        raw = open(cache, encoding='utf-8').read()
    voci = json.loads(raw)
    for v in voci:
        v['slug'] = slugify(v['title'])
    return voci

TOPIC_LABEL = {'schiena': 'Schiena', 'cervicale': 'Cervicale e testa', 'spalla': 'Spalla', 'postura': 'Postura',
               'piede': 'Piede e gamba', 'stress': 'Respiro e stress', 'mandibola': 'Mandibola', 'sport': 'Sport e allenamento',
               'metodo': 'Come lavoro'}

def fmt_date(iso):
    d = datetime.date.fromisoformat(iso)
    mesi = ['gennaio','febbraio','marzo','aprile','maggio','giugno','luglio','agosto','settembre','ottobre','novembre','dicembre']
    return '%d %s %d' % (d.day, mesi[d.month-1], d.year)

# ---------- layout ----------
def conteggio_letture():
    """Conta quante volte viene aperta ogni pagina.

    Volutamente anonimo: manda solo il nome della pagina e la data, nessun
    identificativo della persona, nessun cookie, niente localStorage. Non
    distingue i visitatori: dice quante letture ha avuto un articolo, non chi.
    Per questo non richiede banner di consenso.

    I numeri finiscono nella stessa raccolta 'events' dell'app e si leggono
    da davidemcb.github.io/kinesiologia-studio/stats.html
    """
    return """<script>
(function () {
  try {
    var pagina = location.pathname.replace(/^\\/|\\.html$/g, '') || 'home';
    fetch('https://firestore.googleapis.com/v1/projects/kinesiologia-studio/databases/(default)/documents/events', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ fields: {
        t:   { stringValue: 'sito_lettura' },
        d:   { stringValue: pagina.slice(0, 79) },
        did: { stringValue: 'sito' },
        day: { stringValue: new Date().toISOString().slice(0, 10) }
      }})
    }).catch(function () {});
  } catch (e) {}
})();
</script>"""


# Le quattro specialità hanno pagine scritte a mano (sinusite, atm, cefalea,
# diaframma): qui ci sono solo le sezioni che le collegano da home e trattamenti.
SPECIALITA_HOME = '''<section class="section" id="specialita">
  <div class="wrap">
    <p class="eyebrow">Specialità della casa</p>
    <h2>Quattro cose su cui ho lavorato più che su tutto il resto</h2>
    <p class="intro">Non sono trattamenti diversi: è lo stesso metodo, applicato a problemi su cui negli anni ho accumulato più ore e più mestiere. Ognuna ha la sua pagina, con i confini di quello che faccio e di quello che non faccio.</p>
    <div class="grid-4"><a class="card prob-card" href="sinusite.html">
      <span class="prob-icon">👃</span><h3>Naso chiuso, viso pesante, sinusite che torna</h3><p>Il raffreddore è passato ma il naso non si è riaperto. Linfodrenaggio del viso e del collo, e il respiro che nel frattempo è cambiato.</p><span class="more">Capire il perché →</span></a><a class="card prob-card" href="atm.html">
      <span class="prob-icon">😬</span><h3>Mandibola, bruxismo e ATM</h3><p>Ti svegli con la mascella rigida, senti un clic quando apri la bocca. Lavoro insieme al dentista, ognuno per la sua parte.</p><span class="more">Capire il perché →</span></a><a class="card prob-card" href="cefalea.html">
      <span class="prob-icon">🤕</span><h3>Mal di testa che parte dal collo</h3><p>Arriva sempre a fine giornata, sempre dallo stesso lato. Quando il collo c'entra davvero, e quando invece no.</p><span class="more">Capire il perché →</span></a><a class="card prob-card" href="diaframma.html">
      <span class="prob-icon">🫁</span><h3>Respiro corto e tensione allo stomaco</h3><p>Respiri alto senza accorgertene, il fiato manca senza motivo. Il diaframma è dove la tensione diventa muscolo.</p><span class="more">Capire il perché →</span></a></div>
    <p class="intro" style="margin-top:22px;">Cerchi un trattamento preciso? I trattamenti del Metodo Davide Scuderi:</p>
    <p style="display:flex;flex-wrap:wrap;gap:12px;margin-top:12px;"><a class="btn btn-ghost" href="trattamento-kinesiologico-posturale.html">Kinesiologico Posturale →</a><a class="btn btn-ghost" href="madero-functional-massage.html">Madero Functional Massage →</a><a class="btn btn-ghost" href="mapinda-viso.html">Mapinda Viso →</a><a class="btn btn-ghost" href="trattamento-viscerale.html">Trattamento viscerale →</a><a class="btn btn-ghost" href="coppettazione.html">Coppettazione →</a><a class="btn btn-ghost" href="linfodrenaggio-vodder.html">Linfodrenaggio Vodder →</a></p>
  </div>
</section>
'''
SPECIALITA_TRATTAMENTI = '''<section class="section" id="specialita">
  <div class="wrap">
    <p class="eyebrow">Specialità della casa</p>
    <h2>Quattro trattamenti specifici</h2>
    <p class="intro">Stesso metodo, stessi sessanta minuti, stesso prezzo della prima valutazione: cambia il punto di partenza. Sono i problemi su cui negli anni ho accumulato più ore e più mestiere, e ognuno ha la sua pagina con i confini di quello che faccio e di quello che non faccio.</p>
    <div class="grid-4"><a class="card prob-card" href="sinusite.html">
      <span class="prob-icon">👃</span><h3>Naso chiuso, viso pesante, sinusite che torna</h3><p>Linfodrenaggio del viso e del collo quando la fase acuta è passata ma il naso non si è riaperto.</p><span class="more">Vedi la pagina →</span></a><a class="card prob-card" href="atm.html">
      <span class="prob-icon">😬</span><h3>Mandibola, bruxismo e ATM</h3><p>Mascella rigida al risveglio, clic quando apri la bocca. In collaborazione con il dentista.</p><span class="more">Vedi la pagina →</span></a><a class="card prob-card" href="cefalea.html">
      <span class="prob-icon">🤕</span><h3>Mal di testa che parte dal collo</h3><p>Quando il collo c'entra davvero, e quando invece la strada è un'altra.</p><span class="more">Vedi la pagina →</span></a><a class="card prob-card" href="diaframma.html">
      <span class="prob-icon">🫁</span><h3>Respiro corto e tensione allo stomaco</h3><p>Il diaframma è il punto dove la tensione smette di essere un'idea e diventa muscolo.</p><span class="more">Vedi la pagina →</span></a></div>
    <p class="intro" style="margin-top:22px;">Cerchi un trattamento preciso? I trattamenti del Metodo Davide Scuderi:</p>
    <p style="display:flex;flex-wrap:wrap;gap:12px;margin-top:12px;"><a class="btn btn-ghost" href="trattamento-kinesiologico-posturale.html">Kinesiologico Posturale →</a><a class="btn btn-ghost" href="madero-functional-massage.html">Madero Functional Massage →</a><a class="btn btn-ghost" href="mapinda-viso.html">Mapinda Viso →</a><a class="btn btn-ghost" href="trattamento-viscerale.html">Trattamento viscerale →</a><a class="btn btn-ghost" href="coppettazione.html">Coppettazione →</a><a class="btn btn-ghost" href="linfodrenaggio-vodder.html">Linfodrenaggio Vodder →</a></p>
  </div>
</section>
'''

def layout(title, desc, body, depth=0, canonical='', og_type='website', extra_head=''):
    p = '../' * depth
    nav = ''.join('<li><a href="%s%s"%s>%s</a></li>' % (p, h, ' class="cta"' if h == 'contatti.html' else '', t)
                  for t, h in SITE['nav'])
    return f"""<!doctype html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{SITE['url']}/{canonical}">
<meta property="og:type" content="{og_type}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{SITE['url']}/{canonical}">
<meta property="og:image" content="{SITE['url']}/assets/og.png">
<meta property="og:site_name" content="{SITE['name']}">
<meta property="og:locale" content="it_IT">
<link rel="icon" href="{p}assets/icon-192.png">
<link rel="apple-touch-icon" href="{p}assets/icon-192.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,500;9..144,600;9..144,700&family=Instrument+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{p}assets/style.css">
<script src="{p}assets/cookie-consent.js"></script>
{extra_head}
</head>
<body>
<a class="skip" href="#main">Vai al contenuto</a>
<header class="site-header">
  <div class="wrap">
    <a class="brand" href="{p}index.html">
      <img src="{p}assets/icon-192.png" alt="" width="36" height="36">
      <span><strong>Kinesiologia Studio</strong><small>Dott. Davide Scuderi · Modena</small></span>
    </a>
    <button class="nav-toggle" aria-expanded="false" aria-controls="nav" aria-label="Menu">
      <span></span><span></span><span></span>
    </button>
    <nav id="nav" class="nav"><ul>{nav}</ul></nav>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <div class="wrap grid-3">
    <div>
      <p class="f-brand"><strong>Kinesiologia Studio</strong><br>Dott. Davide Scuderi<br>Massoterapista · Chinesiologo</p>
      <p>Via Capilupi 21, Modena<br><small>(suonare a "Studio Olistico")</small></p>
      <p><a href="tel:+393481514382">348 151 4382</a><br><a href="mailto:{SITE['email']}">{SITE['email']}</a></p>
    </div>
    <div>
      <p><strong>Orari</strong><br>Lunedì–Venerdì 9:00–20:00<br>Sabato 9:00–15:00</p>
      <p><a class="btn btn-sm" href="{SITE['calendly']}" target="_blank" rel="noopener">Prenota online</a>
      <a class="btn btn-sm btn-ghost" href="{SITE['whatsapp']}" target="_blank" rel="noopener">WhatsApp</a>
      <a class="btn btn-sm btn-ghost" href="{SITE['app']}" target="_blank" rel="noopener">Apri l'app</a></p>
    </div>
    <div>
      <p><strong>Esplora</strong></p>
      <ul class="f-links">
        <li><a href="{p}prima-valutazione.html">La prima valutazione</a></li>
        <li><a href="{p}trattamenti.html">Trattamenti e prezzi</a></li>
        <li><a href="{p}blog/index.html">Blog</a></li>
        <li><a href="{p}corpo/index.html">Come funziona il corpo</a></li>
        <li><a href="{p}regala.html">Regala un trattamento</a></li>
        <li><a href="{p}app.html">L'app dello Studio</a></li>
        <li><a href="{p}formazione.html">Formazione per operatori</a></li>
        <li><a href="{p}privacy.html">Privacy e cookie</a></li>
      </ul>
    </div>
  </div>
  <div class="wrap f-legal">
    <p>© {datetime.date.today().year} Kinesiologia Studio · Davide Scuderi · {SITE['piva']}</p>
    <p class="f-disclaimer">I contenuti di questo sito hanno scopo informativo e non sostituiscono una visita medica. Il massoterapista non formula diagnosi: in presenza di sintomi importanti o improvvisi rivolgiti al tuo medico.</p>
  </div>
</footer>
<script src="{p}assets/site.js"></script>
<script src="/assets/condividi.js?v=1" defer></script>
<script src="{p}assets/conversion-events.js"></script>
<script>
// Conversioni Google Ads: ogni link "tel:" conta come Chiama, ogni link a
// Calendly come Prenota. Sta qui, nel layout, cosi' vale per tutte le pagine
// generate e non si perde piu' rigenerando il sito.
document.addEventListener('click', function (e) {{
  var a = e.target.closest && e.target.closest('a[href]');
  if (!a || typeof trackConversion !== 'function') return;
  var h = a.getAttribute('href') || '';
  if (h.indexOf('tel:') === 0) trackConversion('chiama');
  else if (h.indexOf('calendly.com') !== -1) trackConversion('prenota');
}});
</script>
{conteggio_letture()}
</body>
</html>"""

def app_strip(depth=0):
    p = '../' * depth
    return f"""
<section class="app-strip"><div class="wrap app-strip-inner">
  <div>
    <p class="eyebrow">L'app dello Studio</p>
    <p>Promemoria del check-up, esercizi di prevenzione per la tua zona e diario del corpo. Gratis, si aggiunge alla schermata Home e funziona anche offline.</p>
  </div>
  <p class="btn-row">
    <a class="btn btn-sm" href="{SITE['app']}" target="_blank" rel="noopener">Apri l'app</a>
    <a class="btn btn-sm btn-ghost" href="{p}app.html">Cosa c'è dentro</a>
  </p>
</div></section>"""

def cta_block(depth=0, title="Hai un fastidio che torna sempre?", text="La prima valutazione serve esattamente a questo: capire da dove parte, prima di decidere cosa fare."):
    p = '../' * depth
    return f"""
<section class="cta-band">
  <div class="wrap">
    <h2>{esc(title)}</h2>
    <p>{esc(text)}</p>
    <p class="btn-row">
      <a class="btn btn-light" href="{SITE['calendly']}" target="_blank" rel="noopener">Prenota la prima valutazione</a>
      <a class="btn btn-outline-light" href="{SITE['whatsapp']}" target="_blank" rel="noopener">Scrivimi su WhatsApp</a>
    </p>
    <p class="small">60 minuti · Via Capilupi 21, Modena · <a href="{p}prima-valutazione.html">Cosa succede alla prima valutazione</a></p>
  </div>
</section>"""

def review_cards(items):
    return '<div class="reviews">' + ''.join(
        f'<figure class="review"><blockquote>«{esc(r["text"])}»</blockquote><figcaption>{esc(r["name"])}</figcaption></figure>' for r in items) + '</div>'

def article_card(a, depth=0):
    p = '../' * depth
    return f"""<article class="card post-card">
  <p class="eyebrow">{esc(TOPIC_LABEL.get(a.get('topic',''), a.get('cat','')))}</p>
  <h3><a href="{p}{a['url']}">{esc(a['title'])}</a></h3>
  <p>{esc(a['excerpt'])}</p>
  <a class="more" href="{p}{a['url']}">Leggi l'articolo →</a>
</article>"""

# ---------- pagine ----------
def build():
    if os.path.exists(OUT): shutil.rmtree(OUT)
    os.makedirs(os.path.join(OUT, 'blog')); os.makedirs(os.path.join(OUT, 'problemi')); os.makedirs(os.path.join(OUT, 'assets'))
    for f in os.listdir(os.path.join(ROOT, 'assets')):
        shutil.copy(os.path.join(ROOT, 'assets', f), os.path.join(OUT, 'assets', f))
    open(os.path.join(OUT, 'CNAME'), 'w').write('kinesiologiastudio.it\n')
    open(os.path.join(OUT, '.nojekyll'), 'w').write('')

    arts = load_articles()

    # HOME
    prob_cards = ''.join(f"""<a class="card prob-card" href="problemi/{pr['slug']}.html">
      <span class="prob-icon">{pr['icon']}</span><h3>{esc(pr['title'])}</h3><p>{esc(pr['teaser'])}</p><span class="more">Capire il perché →</span></a>""" for pr in PROBLEMI)
    home = f"""
<section class="hero">
  <div class="wrap hero-inner">
    <div>
      <p class="eyebrow">Massoterapia e chinesiologia · Modena</p>
      <h1>Prima di trattare, <em>bisogna capire.</em></h1>
      <p class="lead">Schiena, cervicale, spalla, postura: il dolore ti dice dove fa male, non perché. Alla prima valutazione cerchiamo il perché — e solo dopo decidiamo se, come e dove intervenire. <strong>Lavoro perché tu non abbia più bisogno di me.</strong></p>
      <p class="btn-row">
        <a class="btn" href="{SITE['calendly']}" target="_blank" rel="noopener">Prenota la prima valutazione</a>
        <a class="btn btn-ghost" href="prima-valutazione.html">Come funziona</a>
      </p>
      <p class="proof">★★★★★ <strong>5,0 su Google</strong> · 128 recensioni · <a href="{SITE['google_reviews']}" target="_blank" rel="noopener">leggile tutte</a></p>
      <p class="small">Tra una seduta e l'altra c'è <a href="app.html">l'app dello Studio</a>: promemoria del check-up ed esercizi per la tua zona.</p>
    </div>
    <div class="hero-card">
      <p class="eyebrow">Il metodo, in una riga</p>
      <ol class="steps">
        <li><strong>Ascolto</strong> la tua storia, non solo i sintomi</li>
        <li><strong>Osservo</strong> come ti muovi, globalmente</li>
        <li><strong>Valuto</strong> con test la tua condizione</li>
        <li><strong>Ragiono</strong> sulla causa dei tuoi problemi</li>
        <li><strong>Intervengo</strong> sulla causa in modo efficace</li>
        <li><strong>Rivaluto</strong> per misurare cosa è cambiato</li>
      </ol>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <p class="eyebrow">Si arriva per il problema, si sceglie per il metodo.</p>
    <h2>Per cosa le persone vengono in studio</h2>
    <p class="intro">Ogni pagina spiega come ragiono su quel problema: cosa guardo, cosa escludo, perché la stessa parola — "cervicale", "mal di schiena" — può portare a interventi diversi.</p>
    <div class="grid-4">{prob_cards}</div>
  </div>
</section>

<section class="section alt">
  <div class="wrap split">
    <div>
      <p class="eyebrow">Perché non parto dal massaggio</p>
      <h2>Lo stesso sintomo, scelte diverse</h2>
      <p>Due persone arrivano con lo stesso dolore al collo. Una ha un dorso rigido che scarica tutto sul collo: lì il massaggio da solo dura un giorno, serve restituire movimento alla base. L'altra ha una mandibola che stringe di notte: il collo è solo il posto dove il conto arriva. Stesso sintomo, due strade.</p>
      <p>Per questo non ho un listino di tecniche da cui scegliere in base al sintomo. Ho una valutazione, e da quella deriva l'intervento: manuale, di movimento, un esercizio da portare a casa, oppure — a volte — il consiglio di sentire prima il medico.</p>
      <p><a class="more" href="prima-valutazione.html">Cosa succede alla prima valutazione →</a></p>
    </div>
    <div>
      <figure class="photo"><img src="assets/squat.jpg" alt="Davide Scuderi osserva il movimento di un paziente durante la valutazione" loading="lazy"></figure>
      <div class="card quote-card"><p class="big-quote">"Un esercizio aiuta, ma non dice il <em>perché</em>. In studio lo cerchiamo insieme, con calma."</p></div>
    </div>
  </div>
</section>

{SPECIALITA_HOME}
<section class="app-band" id="app">
  <div class="wrap split">
    <div>
      <p class="eyebrow">Gratis, per chi viene in studio</p>
      <h2>L'app dello Studio, tra un trattamento e l'altro</h2>
      <p>Il trattamento dura un'ora: il resto del mese lo passi tu con il tuo corpo. L'app ti ricorda quando è il momento del controllo, ti dà gli esercizi di prevenzione per la zona che senti e ti fa segnare come stai, giorno per giorno.</p>
      <ul class="ticks">
        <li><strong>Promemoria del check-up</strong>, con il conto dei giorni</li>
        <li><strong>Esercizi per zona</strong>: schiena, cervicale, spalla, anca, gambe, mandibola</li>
        <li><strong>Diario del corpo</strong>: un voto al giorno, il grafico lo guardiamo insieme</li>
      </ul>
      <p class="btn-row">
        <a class="btn" href="{SITE['app']}" target="_blank" rel="noopener">Apri l'app</a>
        <a class="btn btn-ghost" href="app.html">Cosa c'è dentro</a>
      </p>
    </div>
    <div class="card quote-card">
      <p class="eyebrow">Niente store, niente registrazione</p>
      <p class="big-quote">Si apre da un link e la aggiungi alla schermata <em>Home</em>: da lì funziona come un'app, anche offline.</p>
      <p class="small" style="color:#B9C4BD">Quello che segni resta sul tuo telefono.</p>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <p class="eyebrow">Le parole di chi è passato di qui</p>
    <h2>Esperienze individuali, non promesse</h2>
    <p class="intro">Ogni caso è diverso e nessuna recensione garantisce lo stesso risultato a un'altra persona. Le riporto perché raccontano, meglio di me, cosa cambia quando prima si capisce e poi si interviene.</p>
    {review_cards(RECENSIONI[:3])}
    <figure class="review" style="max-width:340px;margin:0 auto 1.5em;padding:12px;">
      <video controls playsinline preload="none" poster="assets/video/recensione-eli-piedi.jpg" aria-label="Video recensione: Eli, piedi rigidi" style="display:block;width:100%;aspect-ratio:9/16;object-fit:cover;border-radius:10px;">
        <source src="assets/video/recensione-eli-piedi.mp4" type="video/mp4">
      </video>
      <blockquote style="margin:12px 6px 4px;">«Adesso è tutto morbido, rilassato. Sto molto meglio.»</blockquote>
      <figcaption style="margin:0 6px 6px;">Eli, piedi rigidi · video girato a fine seduta</figcaption>
    </figure>
    <p class="center"><a class="btn btn-ghost" href="{SITE['google_reviews']}" target="_blank" rel="noopener">Tutte le 128 recensioni su Google</a></p>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <p class="eyebrow">Quante sedute servono?</p>
    <h2>Lavoro perché tu non abbia più bisogno di me</h2>
    <p class="lead">Niente pacchetti, niente «ci vediamo ogni settimana»: capiamo da dove viene il problema, lo trattiamo, ti do quello che serve per non tornarci. Quante sedute servono lo dicono i test, non un programma deciso il primo giorno. Non è una promessa che faccio io: è quello che raccontano i pazienti.</p>
    <div class="grid-3">
      <blockquote class="card"><p>«Il dott. Davide mi ha trattata e ora riesco a fare tutti i movimenti e il dolore è quasi scomparso, e questo in una sola seduta.»</p><footer>Manuela P.</footer></blockquote>
      <blockquote class="card"><p>«Una rigidità ai muscoli della catena posteriore che durava da anni. In una sola seduta ha cambiato drasticamente la mia situazione, ci fossi andato prima!»</p><footer>Angelo G.</footer></blockquote>
      <blockquote class="card"><p>«Da più di un mese mi portavo avanti un forte dolore alla parte lombare. Davide è riuscito a sbloccarmi immediatamente: subito dopo mi sentivo veramente più libera e leggera.»</p><footer>Ilaria L.</footer></blockquote>
    </div>
    <p class="center small">Tre delle 33 recensioni, su 128, che parlano di un risultato in una o poche sedute. <a href="{SITE['google_reviews']}" target="_blank" rel="noopener">Leggile tutte su Google</a> · <a href="trattamenti.html">Quante sedute servono?</a></p>
  </div>
</section>

<section class="section" id="formazione">
  <div class="wrap split">
    <div>
      <p class="eyebrow">Per massaggiatori e operatori del benessere</p>
      <h2>Insegno quello che faccio: la formazione professionale</h2>
      <p>Lo stesso metodo che uso in studio, trasferito con le mani: corsi pratici a Modena, in gruppi di massimo dieci allievi, con un criterio solo. Chi riceve il trattamento deve sentire un cambiamento già dalla prima seduta.</p>
      <p class="btn-row">
        <a class="btn" href="formazione.html">Scopri i corsi</a>
        <a class="btn btn-ghost" href="{SITE['formazione']}" target="_blank" rel="noopener">Calendario 2026-2027</a>
      </p>
    </div>
    <div class="card quote-card">
      <p class="eyebrow">Sei specializzazioni</p>
      <p class="big-quote">Trattamento Kinesiologico Posturale, Madero Functional Massage, Massaggio Viscerale, Mapinda, Coppettazione, Anatomia &amp; Biomeccanica.</p>
      <p class="small" style="color:#B9C4BD">Pre-iscrizione senza acconto · slide e attestato inclusi</p>
    </div>
  </div>
</section>

<section class="section alt">
  <div class="wrap">
    <p class="eyebrow">Dal blog</p>
    <h2>Capire il proprio corpo</h2>
    <div class="grid-3">{''.join(article_card(a) for a in arts[:3])}</div>
    <p class="center"><a class="more" href="blog/index.html">Tutti gli articoli →</a></p>
  </div>
</section>
{cta_block()}
"""
    write('index.html', layout(SITE['name'] + ' — Massoterapista e chinesiologo a Modena', 'Schiena, cervicale, spalla, postura: prima di trattare, bisogna capire. Valutazione, ragionamento e intervento scelto sul tuo caso. Dott. Davide Scuderi, Modena.', home, canonical=''))

    # PRIMA VALUTAZIONE
    pv = PAGES['valutazione']
    body = f"""
<section class="page-head"><div class="wrap">
  <p class="eyebrow">{esc(pv['eyebrow'])}</p><h1>{esc(pv['title'])}</h1><p class="lead">{esc(pv['lead'])}</p>
  <p class="btn-row"><a class="btn" href="{SITE['calendly']}" target="_blank" rel="noopener">Prenota la prima valutazione</a> <a class="btn btn-ghost" href="{SITE['whatsapp']}" target="_blank" rel="noopener">Prima una domanda su WhatsApp</a></p>
</div></section>
<section class="section media-band"><div class="wrap photo-row">
  <figure class="photo"><img src="assets/colloquio.jpg" alt="Davide Scuderi ascolta un paziente alla scrivania dello studio" loading="lazy"><figcaption>Prima si ascolta</figcaption></figure>
  <figure class="photo"><img src="assets/test-spalla.jpg" alt="Test di mobilità della spalla durante la valutazione" loading="lazy"><figcaption>Poi si misura</figcaption></figure>
  <figure class="photo"><img src="assets/squat.jpg" alt="Osservazione del movimento: valutazione di uno squat" loading="lazy"><figcaption>E si osserva il movimento</figcaption></figure>
</div></section>
<section class="section"><div class="wrap prose">{paras(pv['body'])}</div></section>
<section class="section alt"><div class="wrap">
  <h2>In pratica</h2>
  <div class="grid-3 facts">
    <div class="card"><p class="eyebrow">Durata</p><p class="big">60 minuti</p><p>Circa metà per capire, metà per intervenire su quello che troviamo.</p></div>
    <div class="card"><p class="eyebrow">Costo</p><p class="big">{esc(TRATTAMENTI['valutazione_prezzo'])}</p><p>Comprende valutazione, test, primo intervento ed esercizi da portare a casa. <a href="trattamenti.html">Tutti i prezzi</a>.</p></div>
    <div class="card"><p class="eyebrow">Dove</p><p class="big">Via Capilupi 21</p><p>Modena, zona direzionale Toscanini. Suonare a "Studio Olistico".</p></div>
  </div>
</div></section>
{app_strip()}
{cta_block(title="Prenota la prima valutazione", text="Scegli giorno e ora online: ricevi subito la conferma via email con un promemoria prima dell'appuntamento.")}
"""
    write('prima-valutazione.html', layout(pv['title'] + ' — Kinesiologia Studio Modena', pv['lead'], body, canonical='prima-valutazione.html'))

    # PROBLEMI
    for pr in PROBLEMI:
        related = [a for a in arts if a.get('topic') in pr['topics']][:3]
        rel_html = ('<section class="section alt"><div class="wrap"><h2>Per approfondire</h2><div class="grid-3">' + ''.join(article_card(a, 1) for a in related) + '</div></div></section>') if related else ''
        body = f"""
<section class="page-head"><div class="wrap">
  <p class="eyebrow">{esc(pr['eyebrow'])}</p><h1>{esc(pr['h1'])}</h1><p class="lead">{esc(pr['lead'])}</p>
  <p class="btn-row"><a class="btn" href="{SITE['calendly']}" target="_blank" rel="noopener">Prenota la prima valutazione</a> <a class="btn btn-ghost" href="tel:+393481514382">Chiama 348 151 4382</a></p>
</div></section>
<section class="section media-band"><div class="wrap"><figure class="photo"><img src="../assets/{pr['img']}" alt="{esc(pr['alt'])}" loading="lazy"></figure></div></section>
<section class="section"><div class="wrap prose">{paras(pr['body'])}</div></section>
<section class="section"><div class="wrap">
  <div class="card warn"><p class="eyebrow">Quando non sono io la persona giusta</p>{paras(pr['red_flags'])}</div>
</div></section>
{rel_html}
{app_strip(1)}
{cta_block(1)}
"""
        write('problemi/%s.html' % pr['slug'], layout(pr['title'] + ' a Modena — Kinesiologia Studio', pr['lead'], body, depth=1, canonical='problemi/%s.html' % pr['slug']))

    # TRATTAMENTI E PREZZI
    tr = ''.join(f"""<div class="card"><h3>{esc(t['n'])}</h3><p class="price">{esc(t['p'])}</p><p>{esc(t['d'])}</p></div>""" for t in TRATTAMENTI['lista'])
    body = f"""
<section class="page-head"><div class="wrap">
  <p class="eyebrow">Trattamenti e prezzi</p><h1>Un'ora che serve a capire, non solo a trattare</h1>
  <p class="lead">Ogni seduta comprende valutazione, test muscolari, intervento manuale o di movimento ed esercizi da portare a casa. L'intervento cambia in base a cosa emerge dalla valutazione: il tempo e il prezzo no.</p>
</div></section>
<section class="section media-band"><div class="wrap photo-row two">
  <figure class="photo"><img src="assets/trattamento.jpg" alt="Trattamento della schiena in studio" loading="lazy"></figure>
  <figure class="photo"><img src="assets/trattamento2.jpg" alt="Trattamento del collo in studio" loading="lazy"></figure>
</div></section>
<section class="section"><div class="wrap">
  <p class="eyebrow">Come lavoro</p>
  <h2>Un esempio dal vivo: il piede</h2>
  <p class="intro">Una dimostrazione in fiera: prima lo strumento in legno, poi le mani. Un lavoro lento e rilassante, che parte dal piede perché da lì il carico sale a tutto il resto.</p>
  <figure style="max-width:340px;margin:0 auto 1.5em;">
    <video controls playsinline preload="none" poster="assets/video/piede-dimostrazione.jpg" aria-label="Video: dimostrazione di trattamento del piede" style="display:block;width:100%;aspect-ratio:9/16;object-fit:cover;border-radius:10px;">
      <source src="assets/video/piede-dimostrazione.mp4" type="video/mp4">
    </video>
    <figcaption style="margin:10px 6px 6px;text-align:center;font-size:14px;color:var(--muted);">Trattamento del piede · dimostrazione dal vivo</figcaption>
  </figure>
</div></section>
<section class="section"><div class="wrap">
  <div class="grid-3">{tr}</div>
  <p class="note">{esc(TRATTAMENTI['nota'])}</p>
</div></section>
<section class="section alt"><div class="wrap prose">{paras(TRATTAMENTI['testo'])}</div></section>
{SPECIALITA_TRATTAMENTI}
{app_strip()}
{cta_block()}
"""
    write('trattamenti.html', layout('Trattamenti e prezzi — Kinesiologia Studio Modena', 'Prezzi trasparenti: prima valutazione, trattamento da 60 e 30 minuti, percorsi. Ogni seduta comprende valutazione, test, intervento ed esercizi.', body, canonical='trattamenti.html'))

    # CHI SONO
    cs = PAGES['chi_sono']
    body = f"""
<section class="page-head"><div class="wrap split">
  <div><p class="eyebrow">{esc(cs['eyebrow'])}</p><h1>{esc(cs['title'])}</h1><p class="lead">{esc(cs['lead'])}</p></div>
  <div class="portrait"><img src="assets/davide.jpg" alt="Davide Scuderi nello studio di Modena" loading="lazy"></div>
</div></section>
<section class="section"><div class="wrap prose">{paras(cs['body'])}</div></section>
{app_strip()}
{cta_block()}
"""
    write('chi-sono.html', layout('Chi sono — Davide Scuderi, massoterapista e chinesiologo a Modena', cs['lead'], body, canonical='chi-sono.html'))

    # BLOG index
    cards = ''.join(article_card(a, 1) for a in arts)
    topics = sorted({a.get('topic','') for a in arts if a.get('topic')})
    body = f"""
<section class="page-head"><div class="wrap">
  <p class="eyebrow">Blog</p><h1>Capire il proprio corpo</h1>
  <p class="lead">Articoli brevi, scritti per chi ha un fastidio e vuole capirlo prima di curarlo. Gli stessi che trovi nell'app dello Studio, insieme agli esercizi per la tua zona. Se vuoi partire dalle basi, c'è <a href="../corpo/index.html">Come funziona il corpo</a>: articolazioni, muscoli, tendini e catene cinetiche, con uno schema per ogni voce.</p>
</div></section>
<section class="section"><div class="wrap">
  <div class="grid-3">{cards}</div>
</div></section>
<section class="section alt"><div class="wrap split">
  <div>
    <p class="eyebrow">Gli stessi articoli, in tasca</p>
    <h2>Nell'app c'è anche l'archivio</h2>
    <p>L'app dello Studio raccoglie questi articoli insieme al falso mito della settimana, agli esercizi di prevenzione per la tua zona e al promemoria del prossimo controllo. Puoi anche proporre l'argomento di cui parlare la volta dopo.</p>
    <p class="btn-row">
      <a class="btn" href="{SITE['app']}" target="_blank" rel="noopener">Apri l'app</a>
      <a class="btn btn-ghost" href="../app.html">Cosa c'è dentro</a>
    </p>
  </div>
  <div class="card">
    <p class="eyebrow">In due tocchi</p>
    <ol class="steps">
      <li>Apri l'app dal link: è una pagina, non un download</li>
      <li>Aggiungila alla schermata Home</li>
      <li>Funziona anche senza connessione</li>
    </ol>
  </div>
</div></section>
"""
    write('blog/index.html', layout('Blog — Kinesiologia Studio', 'Articoli per capire schiena, cervicale, spalla, postura e dolore: cosa osservare, cosa provare, quando farsi vedere.', body, depth=1, canonical='blog/index.html'))

    # BLOG articles
    for i, a in enumerate(arts):
        prev_a = arts[i+1] if i+1 < len(arts) else None
        next_a = arts[i-1] if i > 0 else None
        pn = '<nav class="post-nav">'
        if prev_a: pn += f'<a href="{prev_a["slug"]}.html">← {esc(prev_a["title"])}</a>'
        if next_a: pn += f'<a href="{next_a["slug"]}.html" class="right">{esc(next_a["title"])} →</a>'
        pn += '</nav>'
        share = f"""<div class="share"><span>Condividi:</span>
  <a href="https://wa.me/?text={esc(a['title'])}%20{SITE['url']}/{a['url']}" target="_blank" rel="noopener">WhatsApp</a>
  <a href="https://www.facebook.com/sharer/sharer.php?u={SITE['url']}/{a['url']}" target="_blank" rel="noopener">Facebook</a>
  <button type="button" data-copy="{SITE['url']}/{a['url']}">Copia link</button></div>"""
        body = f"""
<article class="post">
  <header class="page-head"><div class="wrap narrow">
    <p class="eyebrow">{esc(TOPIC_LABEL.get(a.get('topic',''), a.get('cat','')))} · Davide Scuderi</p>
    <h1>{esc(a['title'])}</h1>
  </div></header>
  <div class="wrap narrow prose">{paras(a['text'])}
    <div class="card warn small"><p>Questo articolo è informativo e non sostituisce una valutazione. Se il fastidio è comparso di colpo, peggiora o si accompagna ad altri sintomi, parlane prima con il tuo medico.</p></div>
    {share}
    {pn}
  </div>
</article>
{app_strip(1)}
{cta_block(1, title="Ti riconosci in questa descrizione?", text="Alla prima valutazione guardiamo insieme da dove arriva, prima di decidere cosa fare.")}
"""
        write(a['url'], layout(a['title'] + ' — Kinesiologia Studio', a['excerpt'], body, depth=1, canonical=a['url'], og_type='article'))

    # REGALA
    gifts = ''.join(f"""<div class="card"><h3>{esc(g['n'])}</h3><p class="price">{esc(g['p'])}</p><p>{esc(g['d'])}</p><a class="btn btn-sm" href="{g['sumup']}" target="_blank" rel="noopener">Regala {esc(g['n'])}</a></div>""" for g in REGALI)
    body = f"""
<section class="page-head"><div class="wrap">
  <p class="eyebrow">Idee regalo</p><h1>Il regalo che si sente addosso</h1>
  <p class="lead">Paghi online con carta e ricevi subito il voucher da stampare o inviare su WhatsApp. Chi lo riceve prenota quando vuole, e la prima cosa che facciamo insieme è capire di cosa ha bisogno.</p>
</div></section>
<section class="section"><div class="wrap"><div class="grid-3">{gifts}</div>
<p class="note">Il pagamento avviene su SumUp, in modo sicuro. Dopo il pagamento riceverai il voucher via email; se hai dubbi scrivimi su <a href="{SITE['whatsapp']}" target="_blank" rel="noopener">WhatsApp</a>.</p></div></section>
{app_strip()}
"""
    write('regala.html', layout('Regala un trattamento — Kinesiologia Studio Modena', 'Voucher regalo: trattamento da 30 o 60 minuti, percorsi e un anno di prevenzione. Pagamento online, voucher subito.', body, canonical='regala.html'))

    # CONTATTI
    body = f"""
<section class="page-head"><div class="wrap">
  <p class="eyebrow">Contatti e prenotazione</p><h1>Prenota, scrivi o chiama</h1>
  <p class="lead">Scegli il modo che preferisci. Se non sai se il tuo caso fa per me, scrivimi due righe: ti rispondo io.</p>
</div></section>
<section class="section"><div class="wrap grid-4 contact-grid">
  <div class="card"><p class="eyebrow">Prenota online</p><h3>Calendario</h3><p>Scegli giorno e ora, ricevi conferma via email e un promemoria prima dell'appuntamento.</p><a class="btn" href="{SITE['calendly']}" target="_blank" rel="noopener">Apri il calendario</a></div>
  <div class="card"><p class="eyebrow">Scrivimi</p><h3>WhatsApp</h3><p>Per una domanda prima di prenotare, o per un orario che non trovi nel calendario.</p><a class="btn btn-ghost" href="{SITE['whatsapp']}" target="_blank" rel="noopener">Apri WhatsApp</a></div>
  <div class="card"><p class="eyebrow">Chiama</p><h3>348 151 4382</h3><p>Se sono in seduta non rispondo: lascia un messaggio, ti richiamo appena posso.</p><a class="btn btn-ghost" href="tel:+393481514382">Chiama ora</a></div>
  <div class="card"><p class="eyebrow">Prevenzione</p><h3>L'app dello Studio</h3><p>Promemoria del check-up, esercizi per la tua zona e diario del corpo. Gratis, si aggiunge alla schermata Home.</p><a class="btn btn-ghost" href="app.html">Scopri l'app</a></div>
</div></section>
<section class="section media-band"><div class="wrap"><figure class="photo"><img src="assets/contatti.jpg" alt="Colloquio iniziale nello studio di Via Capilupi 21 a Modena" loading="lazy"></figure></div></section>
<section class="section alt"><div class="wrap split">
  <div>
    <h2>Lo studio</h2>
    <p><strong>Via Capilupi 21, Modena</strong> — zona direzionale Toscanini. Al citofono suonare a "Studio Olistico".</p>
    <p><strong>Orari:</strong> lunedì–venerdì 9:00–20:00, sabato 9:00–15:00.</p>
    <p><strong>Email:</strong> <a href="mailto:{SITE['email']}">{SITE['email']}</a></p>
    <p><a class="btn btn-sm btn-ghost" href="https://www.google.com/maps/search/?api=1&query=Kinesiologia+Studio+Via+Capilupi+21+Modena" target="_blank" rel="noopener">Indicazioni su Google Maps</a></p>
  </div>
  <div class="card">
    <p class="eyebrow">Come funziona la prenotazione</p>
    <ol class="steps">
      <li>Scegli data e ora dal calendario</li>
      <li>Inserisci nome, email e telefono</li>
      <li>Ricevi la conferma via email</li>
      <li>Vieni in studio: al resto pensiamo insieme</li>
    </ol>
    <p><a class="more" href="prima-valutazione.html">Cosa succede alla prima valutazione →</a></p>
  </div>
</div></section>
"""
    write('contatti.html', layout('Contatti e prenotazione — Kinesiologia Studio Modena', 'Prenota online, scrivi su WhatsApp o chiama. Via Capilupi 21, Modena. Lun–Ven 9–20, Sab 9–15.', body, canonical='contatti.html'))

    # APP
    body = f"""
<section class="page-head"><div class="wrap">
  <p class="eyebrow">Gratis · niente da scaricare dagli store</p><h1>L'app dello Studio</h1>
  <p class="lead">Il trattamento dura un'ora, il resto del mese lo passi tu con il tuo corpo. L'app serve a quello: ricordarti il controllo, darti gli esercizi giusti per la tua zona e tenere traccia di come stai, così quando torni in studio partiamo da dati, non da ricordi.</p>
  <p class="btn-row">
    <a class="btn" href="{SITE['app']}" target="_blank" rel="noopener">Apri l'app</a>
    <a class="btn btn-ghost" href="#dentro">Cosa c'è dentro</a>
  </p>
  <p class="small">Si apre nel browser, come un sito. Se vuoi, la aggiungi alla schermata Home e da lì funziona come un'app, anche offline.</p>
</div></section>

<section class="section" id="dentro"><div class="wrap">
  <p class="eyebrow">Cosa trovi dentro</p>
  <h2>Sei cose che continuano a lavorare tra un trattamento e l'altro</h2>
  <div class="grid-3">
    <div class="card">
      <p class="eyebrow">Promemoria</p><h3>Il prossimo controllo</h3>
      <p>Scegli ogni quanto vuoi essere richiamato e l'app conta i giorni. Quando è il momento te lo dice, senza che tu debba ricordartelo a fine giornata.</p>
    </div>
    <div class="card">
      <p class="eyebrow">Esercizi</p><h3>Per la zona che senti</h3>
      <p>Schiena, cervicale, spalla, anca, gambe, mandibola: tocchi la zona e trovi esercizi di prevenzione da fare a casa, spiegati passo per passo.</p>
    </div>
    <div class="card">
      <p class="eyebrow">Ogni giorno</p><h3>Consiglio e micro-abitudine</h3>
      <p>Una cosa sola al giorno, piccola abbastanza da farla davvero. Chi tiene la serie per sette giorni sblocca le routine complete.</p>
    </div>
    <div class="card">
      <p class="eyebrow">Diario</p><h3>Come sta il tuo corpo</h3>
      <p>Un tocco al giorno da 0 a 10. Ne esce un grafico che mi mostri in studio: è il modo più onesto di capire se stiamo andando nella direzione giusta.</p>
    </div>
    <div class="card">
      <p class="eyebrow">Test</p><h3>Quanto è pronto il tuo corpo</h3>
      <p>Cinque mini-prove da fare in casa in due minuti, un punteggio e un piano della settimana che si aggiorna quando rifai il test.</p>
    </div>
    <div class="card">
      <p class="eyebrow">Studio</p><h3>Prenotazione e buoni</h3>
      <p>Il calendario, i trattamenti con i prezzi, le idee regalo e i buoni che si sbloccano usando l'app. Da mostrare direttamente in studio.</p>
    </div>
  </div>
  <p class="note">Gli esercizi dell'app sono di prevenzione generale e non sostituiscono una valutazione. In caso di dolore acuto o persistente sospendi e <a href="contatti.html">scrivimi</a>.</p>
</div></section>

<section class="section alt"><div class="wrap split">
  <div>
    <h2>Non si scarica: si aggiunge</h2>
    <p>Non la trovi su App Store o Play Store, e non serve. È una web app: si apre da un link, e se vuoi la metti sulla schermata Home con l'icona dello studio. Da lì si comporta come qualsiasi altra app — si apre a schermo intero e continua a funzionare anche senza connessione.</p>
    <p>Non chiede registrazione e non raccoglie i tuoi dati: quello che segni — il diario, le abitudini, il promemoria — resta sul tuo telefono.</p>
    <p class="btn-row"><a class="btn" href="{SITE['app']}" target="_blank" rel="noopener">Apri l'app</a></p>
  </div>
  <div class="card">
    <p class="eyebrow">Come metterla sulla Home</p>
    <ol class="steps">
      <li><strong>Apri l'app</strong> dal pulsante qui accanto</li>
      <li><strong>iPhone:</strong> tocca Condividi, poi "Aggiungi a Home"</li>
      <li><strong>Android:</strong> menu ⋮, poi "Installa app"</li>
      <li><strong>Attiva le notifiche</strong> se vuoi il promemoria del check-up</li>
    </ol>
    <p class="small">Dentro l'app trovi anche un pulsante "Installa" che fa la stessa cosa in un tocco.</p>
  </div>
</div></section>
{cta_block(title="L'app accompagna, la valutazione capisce", text="Un esercizio aiuta, ma non dice il perché. Se un fastidio torna sempre, il posto giusto per cercarlo è lo studio.")}
"""
    write('app.html', layout("L'app dello Studio — Kinesiologia Studio Modena", "L'app gratuita dello Studio: promemoria del check-up, esercizi di prevenzione per zona, consiglio del giorno e diario del corpo. Si aggiunge alla schermata Home e funziona offline.", body, canonical='app.html'))

    # FORMAZIONE (i programmi e il calendario vivono nel sito della formazione)
    F = SITE['formazione']
    corsi = [
        ('1° e 2° livello', 'Trattamento Kinesiologico Posturale', "Il cuore del metodo: un trattamento total body che rilassa, allunga e decomprime il corpo dai piedi al cranio, lavorando sulle catene cinetiche. Il 2° livello approfondisce le catene muscolari e il protocollo completo.", '#corso-2026-10-17'),
        ('1° e 2° livello', 'Madero Functional Massage', "Le tecniche del massaggio con il legno con un approccio funzionale: trattamenti estetici e decontratturanti, meno sforzo per chi li fa e risultati tangibili dal primo trattamento. Il 2° livello costruisce un approccio total-body.", '#corso-2027-02-20'),
        ('1° e 2° livello', 'Massaggio Viscerale', "Il lavoro manuale sull'addome: nel 1° livello le basi, nel 2° i nove quadranti, le valvole del tratto digerente e il protocollo rilassamento, rilascio, riequilibrio. Spesso è il pezzo che manca quando una schiena o un respiro non si liberano.", '#corso-2027-05-29'),
        ('Viso e cranio · Schiena e collo', 'Trattamento Mapinda', "Madero più pinda: il calore dei pinda rilassa e apre la fascia, poi gli strumenti Madero lavorano in profondità. Velocità e profondità, in modo piacevole, con uno sblocco già dalla prima seduta.", '#corso-2026-10-31'),
        ('1 giornata', 'Coppettazione', "Coppettazione professionale, efficace e senza lividi: coppette morbide a ventosa e rigide a siringa, le cinque fasi di applicazione e i protocolli base per arti, addome, schiena e total body.", '#corso-2027-04-10'),
        ('Da qui si parte · 2 giornate', 'Anatomia & Biomeccanica', "Il corso da cui partire: prima di trattare bisogna capire che cosa si sta facendo e perché. Leggere un corpo mentre lo tocchi, riconoscere i muscoli sotto le mani, capire dove intervenire e dove no.", '#corso-2027-06-19'),
    ]
    cards = ''.join(f"""<div class="card corso-card" data-nome="{esc(n)}" data-url="{F}{a}">
      <p class="eyebrow">{esc(l)}</p><h3>{esc(n)}</h3>
      <p>{esc(d)}</p>
      <p class="btn-row"><a class="btn btn-sm" href="{F}{a}" target="_blank" rel="noopener">Programma e date</a><button type="button" class="btn btn-sm btn-ghost condividi-btn">&#8679; Condividi</button></p>
      <div class="condividi"><span>Condividi:</span>
        <a href="https://wa.me/?text={esc(urlq('Corso "' + n + '", formazione professionale Metodo Davide Scuderi a Modena. Programma e date: ' + F + a))}" target="_blank" rel="noopener">WhatsApp</a>
        <a href="https://www.facebook.com/sharer/sharer.php?u={esc(urlq(F + a))}" target="_blank" rel="noopener">Facebook</a>
        <button type="button" class="copia" data-copy="{F}{a}">Copia link</button></div>
    </div>""" for l, n, d, a in corsi)
    body = f"""
<section class="page-head"><div class="wrap">
  <p class="eyebrow">Per massaggiatori e operatori del benessere · Modena</p><h1>Formazione professionale, Metodo Davide Scuderi</h1>
  <p class="lead">Lo stesso metodo che uso in studio, trasferito con le mani. Corsi pratici in gruppi di massimo dieci allievi, con un criterio solo: chi riceve il trattamento deve sentire un cambiamento già dalla prima seduta. Lo verifichi tu, sul lettino, con me accanto.</p>
  <p class="btn-row">
    <a class="btn" href="{F}" target="_blank" rel="noopener">Calendario, programmi e pre-iscrizione</a>
    <a class="btn btn-ghost" href="#corsi">Le sei specializzazioni</a>
  </p>
  <p class="small">Calendario 2026-2027 · pre-iscrizione senza acconto · slide del corso e attestato di partecipazione inclusi.</p>
</div></section>

<section class="section" id="corsi"><div class="wrap">
  <p class="eyebrow">Le specializzazioni</p>
  <h2>Strade diverse, stesso obiettivo: sbloccare il corpo in fretta</h2>
  <p class="intro">Ogni percorso lavora su un piano diverso del corpo. Puoi seguirne uno solo o combinarli: insieme formano un metodo completo. Il programma dettagliato di ogni corso, con benefici per i clienti e date, è nel sito della formazione.</p>
  <div class="grid-3">{cards}</div>
</div></section>

<section class="section alt"><div class="wrap split">
  <div>
    <h2>Come lavoro nei corsi</h2>
    <ul class="ticks">
      <li><strong>Massimo dieci allievi</strong>, per mettere le mie mani sulle tue e correggere pressione, direzione e ritmo</li>
      <li><strong>Pratica, non slide</strong>: la maggior parte del tempo si lavora sul lettino, su persone vere</li>
      <li><strong>Risultato immediato</strong>: ogni tecnica che insegno la scelgo perché funziona nella prima seduta, e lo si verifica prima e dopo</li>
      <li><strong>Sai perché funziona</strong>: ogni manovra ha una logica anatomica e biomeccanica</li>
      <li><strong>Slide e attestato</strong> inclusi, pre-iscrizione gratuita, acconto solo alla conferma circa 40 giorni prima</li>
    </ul>
    <p class="btn-row"><a class="btn" href="{F}" target="_blank" rel="noopener">Vai al calendario</a></p>
  </div>
  <div class="card">
    <p class="eyebrow">Da dove partire</p>
    <ol class="steps">
      <li><strong>Anatomia &amp; Biomeccanica</strong>: prima di trattare bisogna capire cosa si sta facendo e perché</li>
      <li><strong>I corsi di 1° livello</strong>: Posturale, Madero, Viscerale</li>
      <li><strong>Le specializzazioni</strong>: Mapinda viso e cranio, Mapinda schiena e collo, Coppettazione</li>
      <li><strong>I 2° livelli</strong>, dopo il 1° della stessa disciplina</li>
    </ol>
    <p class="small">Ogni corso è completo in sé: l'ordine è un consiglio, non un obbligo.</p>
  </div>
</div></section>

<section class="section" id="su-richiesta"><div class="wrap">
  <p class="eyebrow">Formazione su richiesta</p>
  <h2>Non trovi la data giusta? Le date le facciamo insieme.</h2>
  <p class="intro">Oltre al calendario, puoi richiedere una formazione costruita su di te o sul tuo centro: scegli il corso o la tecnica, proponi le date e organizziamo il resto.</p>
  <div class="grid-3" style="grid-template-columns:repeat(2,1fr)">
    <div class="card">
      <p class="eyebrow">Individuale o in 2-3</p><h3>Personal coaching</h3>
      <p>Una formazione individuale, o in un gruppo piccolissimo, su una tecnica o su un corso intero. Il programma si adatta a te: al tuo livello, alle persone che tratti, ai casi che ti mettono in difficoltà. In studio a Modena, nelle date che concordiamo, anche infrasettimanali.</p>
      <p class="btn-row"><a class="btn btn-sm" href="https://wa.me/393481514382?text=Ciao%20Davide%2C%20vorrei%20informazioni%20per%20un%20personal%20coaching%20su%20%5Bcorso%20o%20tecnica%5D.%20Sono%20di%20%5Bcitt%C3%A0%5D%20e%20le%20date%20che%20preferirei%20sono%20%5B...%5D.%20Il%20mio%20nome%20%C3%A8%20" target="_blank" rel="noopener">Richiedi un personal coaching</a></p>
    </div>
    <div class="card">
      <p class="eyebrow">Nella tua sede, in tutta Italia</p><h3>Corsi nel tuo centro o nella tua scuola</h3>
      <p>Porto la formazione da te: centri estetici, studi di massaggio, palestre, centri olistici e scuole di formazione. Un corso del calendario o un programma costruito per il tuo gruppo, con le date che decidi tu. Massimo dieci allievi, attestato per ciascuno.</p>
      <p class="btn-row"><a class="btn btn-sm" href="https://wa.me/393481514382?text=Ciao%20Davide%2C%20vorrei%20portare%20un%20corso%20di%20formazione%20nel%20mio%20centro%2Fscuola%20a%20%5Bcitt%C3%A0%5D%3A%20ci%20interessa%20%5Bcorso%20o%20tecnica%5D%20per%20circa%20%5Bnumero%5D%20operatori.%20Il%20mio%20nome%20%C3%A8%20" target="_blank" rel="noopener">Porta un corso nel tuo centro</a></p>
    </div>
  </div>
  <p class="note">Scrivimi su WhatsApp con il corso o la tecnica che ti interessa, la città e le date che preferiresti: ti rispondo io con una proposta.</p>
</div></section>

<section class="cta-band">
  <div class="wrap">
    <h2>Vuoi un posto in uno dei corsi?</h2>
    <p>I posti sono dieci per corso. Scegli la data nel calendario e pre-iscriviti senza acconto, oppure scrivimi direttamente.</p>
    <p class="btn-row">
      <a class="btn btn-light" href="{F}" target="_blank" rel="noopener">Calendario e pre-iscrizione</a>
      <a class="btn btn-outline-light" href="{SITE['whatsapp_formazione']}" target="_blank" rel="noopener">Scrivimi su WhatsApp</a>
    </p>
    <p class="small">Corsi a Modena, via Capilupi 21 · docente Dott. Davide Scuderi, massoterapista, chinesiologo, naturopata e kinesiologo</p>
  </div>
</section>
<script>
// Condividi la scheda di un corso: menu del telefono se c'e', altrimenti WhatsApp, Facebook e copia link.
document.querySelectorAll('.corso-card').forEach(function (card) {{
  var nome = card.getAttribute('data-nome'), url = card.getAttribute('data-url');
  var box = card.querySelector('.condividi'), btn = card.querySelector('.condividi-btn'), copia = card.querySelector('.copia');
  btn.addEventListener('click', function () {{
    if (navigator.share) {{
      navigator.share({{ title: nome + ' - Formazione professionale Metodo Davide Scuderi', text: 'Corso "' + nome + '", formazione professionale a Modena. Programma e date:', url: url }}).catch(function () {{}});
    }} else {{ box.classList.toggle('aperto'); }}
  }});
  copia.addEventListener('click', function () {{
    var fatto = function () {{ copia.textContent = 'Copiato!'; setTimeout(function () {{ copia.textContent = 'Copia link'; }}, 2000); }};
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(url).then(fatto, function () {{ window.prompt('Copia il link:', url); }});
    else window.prompt('Copia il link:', url);
  }});
}});
</script>
"""
    write('formazione.html', layout('Formazione professionale per massaggiatori e operatori — Metodo Davide Scuderi', 'Corsi pratici a Modena, massimo dieci allievi: Trattamento Kinesiologico Posturale, Madero Functional Massage, Massaggio Viscerale, Mapinda, Coppettazione, Anatomia e Biomeccanica. Impari a far sentire ai tuoi clienti un cambiamento già dalla prima seduta.', body, canonical='formazione.html'))

    # PRIVACY
    body = f"""<section class="page-head"><div class="wrap narrow"><p class="eyebrow">Informativa</p><h1>Privacy e cookie</h1></div></section>
<section class="section"><div class="wrap narrow prose">{paras(PAGES['privacy'])}</div></section>"""
    write('privacy.html', layout('Privacy e cookie — Kinesiologia Studio', 'Informativa sul trattamento dei dati personali e sui cookie del sito kinesiologiastudio.it.', body, canonical='privacy.html'))

    # COME FUNZIONA IL CORPO: la libreria di anatomia condivisa con l'app.
    # Gli schemi sono SVG che usano le variabili di colore dell'app; l'unica
    # che manca nel css del sito (--surface-2) viene definita sulla figura.
    anat = load_anatomia()
    if anat:
        FIG = '--surface-2: var(--brand-soft);'
        stile_fig = '<style>.fig{margin:0 0 12px;background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:10px}.fig svg{width:100%;height:auto;display:block;max-height:300px}</style>'
        cards = ''.join(f"""<a class="card" href="{v['slug']}.html">
      <figure class="fig" style="{FIG}">{v['svg']}</figure>
      <p class="eyebrow">{esc(v['cat'])}</p><h3>{esc(v['title'])}</h3><p>{esc(v['preview'])}</p><span class="more">Leggi →</span></a>""" for v in anat)
        body = f"""
<section class="page-head"><div class="wrap">
  <p class="eyebrow">Come funziona il corpo</p><h1>Anatomia spiegata a chi ha un fastidio</h1>
  <p class="lead">Le principali articolazioni, i muscoli, i tendini, la fascia e le catene cinetiche: come sono fatti, cosa fanno, e perché quando uno smette di lavorare paga un altro. Uno schema per ogni voce, le stesse che trovi nell'app.</p>
</div></section>
<section class="section"><div class="wrap"><div class="grid-3">{cards}</div></div></section>
{stile_fig}
{app_strip(1)}
"""
        write('corpo/index.html', layout('Come funziona il corpo — Kinesiologia Studio', 'Anatomia, fisiologia e biomeccanica spiegate semplici: colonna, spalla, anca, ginocchio, piede, muscoli, tendini, fascia, catene cinetiche, mandibola. Con uno schema per ogni voce.', body, depth=1, canonical='corpo/index.html'))
        for i, v in enumerate(anat):
            prev_v = anat[i - 1] if i > 0 else None
            next_v = anat[i + 1] if i < len(anat) - 1 else None
            pn = '<nav class="prevnext">'
            if prev_v: pn += f'<a href="{prev_v["slug"]}.html">← {esc(prev_v["title"])}</a>'
            if next_v: pn += f'<a href="{next_v["slug"]}.html" class="right">{esc(next_v["title"])} →</a>'
            pn += '</nav>'
            url = 'corpo/%s.html' % v['slug']
            share = f"""<div class="share"><span>Condividi:</span>
  <a href="https://wa.me/?text={esc(v['title'])}%20{SITE['url']}/{url}" target="_blank" rel="noopener">WhatsApp</a>
  <a href="https://www.facebook.com/sharer/sharer.php?u={SITE['url']}/{url}" target="_blank" rel="noopener">Facebook</a>
  <button type="button" data-copy="{SITE['url']}/{url}">Copia link</button></div>"""
            body = f"""
<article class="post">
  <header class="page-head"><div class="wrap narrow">
    <p class="eyebrow">Come funziona il corpo · {esc(v['cat'])} · Davide Scuderi</p>
    <h1>{esc(v['title'])}</h1>
  </div></header>
  <div class="wrap narrow prose">
    <figure class="fig" style="{FIG}">{v['svg']}</figure>
    <p class="lead">{esc(v['preview'])}</p>
    {paras(v['full'])}
    <div class="card warn small"><p>Questa voce è informativa e non sostituisce una valutazione. Se hai un fastidio che dura o peggiora, parlane prima con il tuo medico.</p></div>
    {share}
    {pn}
    <p><a class="more" href="index.html">← Tutte le voci di Come funziona il corpo</a></p>
  </div>
</article>
{stile_fig}
{app_strip(1)}
{cta_block(1, title="Vuoi capire cosa succede nel tuo corpo?", text="Alla prima valutazione guardiamo come ti muovi tutto intero, e da lì si parte.")}
"""
            write(url, layout(v['title'] + ' — Kinesiologia Studio', v['preview'], body, depth=1, canonical=url, og_type='article'))

    # 404 + sitemap + robots
    body = """<section class="page-head"><div class="wrap narrow"><h1>Pagina non trovata</h1><p class="lead">Il sito è stato rinnovato e alcuni vecchi indirizzi non esistono più. Prova dalla <a href="/index.html">home</a> o dal <a href="/blog/index.html">blog</a>.</p></div></section>"""
    write('404.html', layout('Pagina non trovata — Kinesiologia Studio', 'Pagina non trovata', body, canonical='404.html'))
    urls = ['', 'prima-valutazione.html', 'trattamenti.html', 'chi-sono.html', 'contatti.html', 'regala.html', 'app.html', 'formazione.html', 'blog/index.html',
            'sinusite.html', 'atm.html', 'cefalea.html', 'diaframma.html', 'linfodrenaggio-vodder.html', 'trattamento-viscerale.html', 'trattamento-kinesiologico-posturale.html', 'madero-functional-massage.html', 'mapinda-viso.html', 'coppettazione.html'] + \
           ['problemi/%s.html' % p['slug'] for p in PROBLEMI] + [a['url'] for a in arts] + \
           (['corpo/index.html'] + ['corpo/%s.html' % v['slug'] for v in anat] if anat else [])
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + \
         ''.join('  <url><loc>%s/%s</loc></url>\n' % (SITE['url'], u) for u in urls) + '</urlset>\n'
    open(os.path.join(OUT, 'sitemap.xml'), 'w', encoding='utf-8').write(sm)
    open(os.path.join(OUT, 'robots.txt'), 'w').write('User-agent: *\nAllow: /\nSitemap: %s/sitemap.xml\n' % SITE['url'])

    # export degli articoli in JSON (per l'app)
    json.dump([{k: a[k] for k in ('title', 'date', 'topic', 'text', 'url')} for a in arts],
              open(os.path.join(OUT, 'articoli.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('OK: %d pagine, %d articoli' % (len(urls), len(arts)))

def write(rel, content):
    path = os.path.join(OUT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8').write(content)

if __name__ == '__main__':
    build()
