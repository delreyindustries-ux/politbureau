"""Pagines legals en frances, angles i italia (fase 3, 26/12/2026).

Traduccio fidel de la versio castellana de pages.LEGAL: el mateix contingut, sense
afegir ni treure obligacions. L'unica cosa nova es la primera linia, que diu que
es una traduccio i que, si no coincideix, val la castellana ({es_url}).
Les revisa el titular abans de publicar-les.
"""

LEGAL_X = {
    "aviso-legal": {
        "fr": ("Mentions légales", """
<p class="muted">Traduction fournie à titre informatif. En cas de divergence, la
<a href="{es_url}">version espagnole</a> fait foi.</p>

<h2>Éditeur</h2>
<p>Ce site web appartient à <b>{owner}</b>. Contact : <b>{email}</b>.</p>
<p>Conformément à l'article 10 de la loi espagnole 34/2002 sur les services de la
société de l'information et le commerce électronique, ces informations sont
indiquées car le site perçoit des revenus publicitaires.</p>

<h2>Ce qu'est ce site</h2>
<p>Nous publions deux choses clairement séparées et jamais mélangées :</p>
<ul>
<li><b>Résultats électoraux réels</b> : le dépouillement officiel publié par le
ministère de l'Intérieur espagnol. Ce sont des données vérifiées.</li>
<li><b>Estimation du vote</b> : un modèle propre qui part de ces résultats et leur
applique le déplacement de voix qu'indiquent les sondages publiés.
<b>Ce n'est ni un sondage ni une prédiction</b>, et il n'existe pas de sondages
municipaux.</li>
</ul>
<p>La méthodologie est publiée intégralement et chacun peut vérifier le calcul.</p>

<h2>Origine des données et conditions de réutilisation</h2>
<p>Les résultats électoraux proviennent du portail Infoelectoral du ministère de
l'Intérieur espagnol. Ses conditions générales de réutilisation autorisent
expressément l'usage commercial, avec l'obligation de citer la source et de ne pas
dénaturer l'information. Les deux sont respectées : la source est citée sur chaque
page et les données sont publiées sans modification.</p>
<p>La cartographie provient de l'Institut géographique national espagnol (IGN),
sous licence CC BY 4.0.</p>
<p>Les données des sondages sont recueillies dans les articles de Wikipédia,
disponibles sous licence CC BY-SA 4.0. Les données des sondages sont des faits et
leurs fiches techniques sont citées une à une.</p>

<h2>Responsabilité</h2>
<p>L'estimation du vote est un modèle statistique et peut se tromper. Elle ne doit
servir de base à aucune décision qui dépende de la connaissance d'un résultat
électoral futur. L'éditeur ne répond pas des décisions que des tiers prendraient à
partir de celle-ci.</p>
"""),
        "en": ("Legal notice", """
<p class="muted">This translation is provided for information only. In case of any
discrepancy, the <a href="{es_url}">Spanish version</a> prevails.</p>

<h2>Owner</h2>
<p>This website is owned by <b>{owner}</b>. Contact: <b>{email}</b>.</p>
<p>In accordance with article 10 of Spanish Law 34/2002 on information society
services and electronic commerce, these details are given because the site earns
income from advertising.</p>

<h2>What this site is</h2>
<p>We publish two things, clearly separated and never mixed:</p>
<ul>
<li><b>Actual election results</b>: the official count published by Spain's
Ministry of the Interior. This is verified data.</li>
<li><b>Vote estimate</b>: our own model, which starts from those results and applies
the swing shown by published polls.
<b>It is neither a poll nor a prediction</b>, and there are no municipal polls.</li>
</ul>
<p>The methodology is published in full and anyone can check the calculation.</p>

<h2>Data sources and reuse conditions</h2>
<p>Election results come from the Infoelectoral portal of Spain's Ministry of the
Interior. Its general reuse conditions expressly allow commercial use, provided the
source is cited and the information is not distorted. Both conditions are met: the
source is cited on every page and the data are published unaltered.</p>
<p>The maps come from Spain's National Geographic Institute (IGN), under a CC BY 4.0
licence.</p>
<p>Poll data are collected from Wikipedia articles, available under a CC BY-SA 4.0
licence. Poll figures are facts, and each poll's technical details are cited
individually.</p>

<h2>Liability</h2>
<p>The vote estimate is a statistical model and can be wrong. It must not be used as
the basis for any decision that depends on knowing a future election result. The
owner is not liable for decisions that third parties make on the basis of it.</p>
"""),
        "it": ("Note legali", """
<p class="muted">Traduzione fornita a titolo informativo. In caso di discordanza,
fa fede la <a href="{es_url}">versione spagnola</a>.</p>

<h2>Titolare</h2>
<p>Questo sito web è di proprietà di <b>{owner}</b>. Contatto: <b>{email}</b>.</p>
<p>Ai sensi dell'articolo 10 della legge spagnola 34/2002 sui servizi della società
dell'informazione e sul commercio elettronico, questi dati sono indicati perché il
sito ottiene ricavi dalla pubblicità.</p>

<h2>Che cos'è questo sito</h2>
<p>Pubblichiamo due cose chiaramente separate e mai mescolate:</p>
<ul>
<li><b>Risultati elettorali reali</b>: lo scrutinio ufficiale pubblicato dal
Ministero dell'Interno spagnolo. Sono dati verificati.</li>
<li><b>Stima di voto</b>: un modello proprio che parte da quei risultati e vi applica
lo spostamento di voti indicato dai sondaggi pubblicati.
<b>Non è un sondaggio né una previsione</b>, e non esistono sondaggi comunali.</li>
</ul>
<p>La metodologia è pubblicata per intero e chiunque può verificarne il calcolo.</p>

<h2>Origine dei dati e condizioni di riutilizzo</h2>
<p>I risultati elettorali provengono dal portale Infoelectoral del Ministero
dell'Interno spagnolo. Le sue condizioni generali di riutilizzo consentono
espressamente l'uso commerciale, con l'obbligo di citare la fonte e di non snaturare
l'informazione. Entrambe sono rispettate: la fonte è citata in ogni pagina e i dati
sono pubblicati senza alterazioni.</p>
<p>La cartografia proviene dall'Istituto geografico nazionale spagnolo (IGN), con
licenza CC BY 4.0.</p>
<p>I dati dei sondaggi sono raccolti dalle voci di Wikipedia, disponibili con licenza
CC BY-SA 4.0. I dati dei sondaggi sono fatti e le loro schede tecniche sono citate
una per una.</p>

<h2>Responsabilità</h2>
<p>La stima di voto è un modello statistico e può sbagliare. Non deve essere usata
come base per alcuna decisione che dipenda dal conoscere un risultato elettorale
futuro. Il titolare non risponde delle decisioni che terzi prendano sulla base di
essa.</p>
"""),
    },
    "privacidad": {
        "fr": ("Politique de confidentialité", """
<p class="muted">Traduction fournie à titre informatif. En cas de divergence, la
<a href="{es_url}">version espagnole</a> fait foi.</p>

<h2>Quelles données nous traitons</h2>
<p>Ce site <b>n'a ni inscription d'utilisateurs, ni formulaires, et ne collecte pas
lui-même de données personnelles</b>. Il n'existe aucune base de données de
visiteurs.</p>

<h2>Publicité de tiers</h2>
<p>Le site est financé par la publicité de Google AdSense. Si vous acceptez les
cookies, Google peut utiliser des cookies et des identifiants pour afficher des
annonces et mesurer leurs performances, et peut traiter des données comme votre
adresse IP, votre navigateur et les pages visitées. Google agit en tant que
responsable de traitement indépendant.</p>
<p>Vous pouvez consulter la façon dont Google traite ces données sur
<a href="https://policies.google.com/technologies/partner-sites" rel="nofollow noopener"
target="_blank">policies.google.com/technologies/partner-sites</a> et régler vos
préférences sur <a href="https://adssettings.google.com" rel="nofollow noopener"
target="_blank">adssettings.google.com</a>.</p>

<h2>Plan de la ville</h2>
<p>Sur la fiche de chaque commune, le bouton « Afficher le plan de la ville » charge
les rues d'<a href="https://openfreemap.org" rel="nofollow noopener" target="_blank">OpenFreeMap</a>
(données d'OpenStreetMap) et la bibliothèque MapLibre depuis
<a href="https://unpkg.com" rel="nofollow noopener" target="_blank">unpkg.com</a>.
<b>Seulement si vous cliquez dessus</b>, votre navigateur se connecte à ces deux
serveurs, qui reçoivent votre adresse IP comme n'importe quel serveur web. Aucun
cookie n'est utilisé. Si vous ne cliquez pas, la carte des bureaux de vote est
dessinée sans aucune connexion externe.</p>

<h2>Si vous refusez</h2>
<p>Si vous refusez les cookies, <b>aucun script de Google n'est chargé</b> et le site
fonctionne normalement. Votre choix est enregistré dans le stockage local de votre
navigateur, qui n'est envoyé à aucun serveur et que vous pouvez effacer quand vous
le souhaitez.</p>

<h2>Vos droits</h2>
<p>Vous pouvez exercer vos droits d'accès, de rectification, d'effacement,
d'opposition, de limitation et de portabilité en écrivant à <b>{email}</b>. Vous
pouvez aussi introduire une réclamation auprès de l'Agence espagnole de protection
des données (<a href="https://www.aepd.es" rel="nofollow noopener"
target="_blank">aepd.es</a>).</p>
"""),
        "en": ("Privacy policy", """
<p class="muted">This translation is provided for information only. In case of any
discrepancy, the <a href="{es_url}">Spanish version</a> prevails.</p>

<h2>What data we process</h2>
<p>This site <b>has no user registration and no forms, and does not collect personal
data itself</b>. There is no database of visitors.</p>

<h2>Third-party advertising</h2>
<p>The site is funded by Google AdSense advertising. If you accept cookies, Google
may use cookies and identifiers to show ads and measure their performance, and may
process data such as your IP address, your browser and the pages you visit. Google
acts as an independent controller for that processing.</p>
<p>You can read how Google processes that data at
<a href="https://policies.google.com/technologies/partner-sites" rel="nofollow noopener"
target="_blank">policies.google.com/technologies/partner-sites</a> and set your
preferences at <a href="https://adssettings.google.com" rel="nofollow noopener"
target="_blank">adssettings.google.com</a>.</p>

<h2>City map</h2>
<p>On each municipality's page, the "Show the city map" button loads streets from
<a href="https://openfreemap.org" rel="nofollow noopener" target="_blank">OpenFreeMap</a>
(OpenStreetMap data) and the MapLibre library from
<a href="https://unpkg.com" rel="nofollow noopener" target="_blank">unpkg.com</a>.
<b>Only if you click it</b> does your browser connect to those two servers, which
receive your IP address like any web server. No cookies are used. If you do not
click it, the map of polling districts is drawn without any external connection.</p>

<h2>If you decline</h2>
<p>If you decline cookies, <b>no Google script is loaded</b> and the site works
normally. Your choice is stored in your browser's local storage, which is not sent
to any server and which you can delete whenever you like.</p>

<h2>Your rights</h2>
<p>You can exercise your rights of access, rectification, erasure, objection,
restriction and portability by writing to <b>{email}</b>. You can also lodge a
complaint with the Spanish Data Protection Agency (<a href="https://www.aepd.es"
rel="nofollow noopener" target="_blank">aepd.es</a>).</p>
"""),
        "it": ("Informativa sulla privacy", """
<p class="muted">Traduzione fornita a titolo informativo. In caso di discordanza,
fa fede la <a href="{es_url}">versione spagnola</a>.</p>

<h2>Quali dati trattiamo</h2>
<p>Questo sito <b>non ha registrazione degli utenti né moduli, e non raccoglie da sé
dati personali</b>. Non esiste alcuna banca dati dei visitatori.</p>

<h2>Pubblicità di terzi</h2>
<p>Il sito si finanzia con la pubblicità di Google AdSense. Se accetti i cookie,
Google può usare cookie e identificatori per mostrare annunci e misurarne il
rendimento, e può trattare dati come il tuo indirizzo IP, il browser e le pagine
visitate. Google agisce come titolare autonomo di questo trattamento.</p>
<p>Puoi consultare come Google tratta questi dati su
<a href="https://policies.google.com/technologies/partner-sites" rel="nofollow noopener"
target="_blank">policies.google.com/technologies/partner-sites</a> e impostare le tue
preferenze su <a href="https://adssettings.google.com" rel="nofollow noopener"
target="_blank">adssettings.google.com</a>.</p>

<h2>Mappa della città</h2>
<p>Nella scheda di ogni comune, il pulsante «Mostra la mappa della città» carica le
strade di <a href="https://openfreemap.org" rel="nofollow noopener" target="_blank">OpenFreeMap</a>
(dati di OpenStreetMap) e la libreria MapLibre da
<a href="https://unpkg.com" rel="nofollow noopener" target="_blank">unpkg.com</a>.
<b>Solo se lo premi</b>, il tuo browser si collega a questi due server, che ricevono
il tuo indirizzo IP come qualsiasi server web. Non si usano cookie. Se non lo premi,
la mappa delle sezioni viene disegnata senza alcuna connessione esterna.</p>

<h2>Se rifiuti</h2>
<p>Se rifiuti i cookie, <b>non viene caricato alcuno script di Google</b> e il sito
funziona normalmente. La tua scelta viene salvata nella memoria locale del browser,
che non viene inviata ad alcun server e che puoi cancellare quando vuoi.</p>

<h2>I tuoi diritti</h2>
<p>Puoi esercitare i diritti di accesso, rettifica, cancellazione, opposizione,
limitazione e portabilità scrivendo a <b>{email}</b>. Puoi anche presentare reclamo
all'Agenzia spagnola per la protezione dei dati (<a href="https://www.aepd.es"
rel="nofollow noopener" target="_blank">aepd.es</a>).</p>
"""),
    },
    "cookies": {
        "fr": ("Politique de cookies", """
<p class="muted">Traduction fournie à titre informatif. En cas de divergence, la
<a href="{es_url}">version espagnole</a> fait foi.</p>

<h2>Les cookies que nous utilisons</h2>
<p>Aucun n'est nécessaire au fonctionnement du site. Tout le contenu s'affiche sans
rien accepter.</p>
<table class="results"><thead><tr><th>Type</th><th>Qui</th><th>Pour quoi</th></tr></thead>
<tbody>
<tr><td>Publicité</td><td>Google AdSense</td>
    <td>Afficher des annonces et mesurer leurs performances. Dans l'Union européenne,
        l'Espace économique européen, au Royaume-Uni et en Suisse, Google vous demande
        d'abord votre accord avec son propre message de consentement (une plateforme
        certifiée par le cadre TCF d'IAB Europe) et n'utilise des cookies que pour les
        finalités que vous acceptez. Pour afficher ce message, votre navigateur
        télécharge le code de Google, qui reçoit votre adresse IP.</td></tr>
<tr><td>Consentement</td><td>Google</td>
    <td>Enregistrer le choix que vous faites dans le message, pour ne pas vous le
        redemander à chaque page.</td></tr>
</tbody></table>

<h2>Comment changer votre choix</h2>
<p><button type="button" onclick="pbPrivacyChoices()" class="btn">Choisir à nouveau</button></p>
<p>Le lien « Gérer les cookies » figure aussi en bas de chaque page, et vous pouvez
effacer les cookies du site depuis les réglages de votre navigateur.</p>
"""),
        "en": ("Cookie policy", """
<p class="muted">This translation is provided for information only. In case of any
discrepancy, the <a href="{es_url}">Spanish version</a> prevails.</p>

<h2>Cookies we use</h2>
<p>None is needed for the site to work. All the content can be seen without
accepting anything.</p>
<table class="results"><thead><tr><th>Type</th><th>Who</th><th>What for</th></tr></thead>
<tbody>
<tr><td>Advertising</td><td>Google AdSense</td>
    <td>Showing ads and measuring their performance. In the European Union, the
        European Economic Area, the United Kingdom and Switzerland, Google first asks
        for your permission with its own consent message (a platform certified under
        IAB Europe's TCF) and only uses cookies for the purposes you accept. To show
        you that message, your browser downloads Google's code, which receives your IP
        address.</td></tr>
<tr><td>Consent</td><td>Google</td>
    <td>Remembering the choice you make in the message, so you are not asked again on
        every page.</td></tr>
</tbody></table>

<h2>How to change your choice</h2>
<p><button type="button" onclick="pbPrivacyChoices()" class="btn">Choose again</button></p>
<p>There is also a "Cookie settings" link at the bottom of every page, and you can
delete the site's cookies from your browser settings.</p>
"""),
        "it": ("Informativa sui cookie", """
<p class="muted">Traduzione fornita a titolo informativo. In caso di discordanza,
fa fede la <a href="{es_url}">versione spagnola</a>.</p>

<h2>I cookie che usiamo</h2>
<p>Nessuno è necessario per il funzionamento del sito. Tutti i contenuti si vedono
senza accettare nulla.</p>
<table class="results"><thead><tr><th>Tipo</th><th>Chi</th><th>A cosa serve</th></tr></thead>
<tbody>
<tr><td>Pubblicità</td><td>Google AdSense</td>
    <td>Mostrare annunci e misurarne il rendimento. Nell'Unione europea, nello Spazio
        economico europeo, nel Regno Unito e in Svizzera, Google ti chiede prima il
        permesso con il suo messaggio di consenso (una piattaforma certificata dal
        quadro TCF di IAB Europe) e usa i cookie solo per le finalità che accetti. Per
        mostrarti quel messaggio, il browser scarica il codice di Google, che riceve il
        tuo indirizzo IP.</td></tr>
<tr><td>Consenso</td><td>Google</td>
    <td>Ricordare la scelta che fai nel messaggio, per non chiedertela di nuovo a ogni
        pagina.</td></tr>
</tbody></table>

<h2>Come cambiare la tua scelta</h2>
<p><button type="button" onclick="pbPrivacyChoices()" class="btn">Scegli di nuovo</button></p>
<p>In fondo a ogni pagina c'è anche il link «Gestisci i cookie», e puoi cancellare i
cookie del sito dalle impostazioni del browser.</p>
"""),
    },
}
