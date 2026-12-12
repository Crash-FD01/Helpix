<!-- SPDX-FileCopyrightText: 2026 Crash
     SPDX-License-Identifier: GPL-3.0-or-later -->
# Helpix — guida completa

Tutte le funzioni nel dettaglio, l'installazione in ogni caso, i limiti noti e la struttura del codice. Per iniziare basta il [README](../README.md).

## Come funziona

**Motore "Il mio account" (predefinito, gratuito con l'account free)**
- All'avvio scegli il servizio e accedi nella sua pagina ufficiale, dentro Helpix. L'accesso resta salvato.
- **Screenshot** → selezioni un'area (trascini, poi sposti o ridimensioni) o, su X11, fai clic su una
  finestra. Su Wayland si usa la selezione dell'area del desktop (Spectacle su KDE, la cattura di sistema su
  GNOME) e Helpix resta al suo posto, così le altre finestre non vengono riordinate.
  L'immagine compare **direttamente nella casella della chat**, come se avessi premuto Ctrl+V (anche se la
  finestra non ha ancora il focus: Helpix non passa dagli appunti).
  Dal menu: finestra tramite dialogo di sistema (il modo per scegliere una finestra su Wayland),
  schermo intero, area dopo 3 secondi (per catturare menu aperti), allega da file.
- **Comandi**: quando copi un comando dalla chat compare la barra *Hai copiato un comando* con gli
  avvisi di sicurezza e il pulsante *Esegui*. A comando finito l'output viene incollato nella chat:
  tu premi Invio.
- **Diagnosi rapida**: raccoglie sistema, disco, memoria, rete, servizi in errore ed errori del log.
  Te li mostra (modificabili) prima di incollarli nella chat.

Helpix agisce solo quando premi un pulsante. Di norma non legge le risposte e non invia messaggi al posto tuo:
incolla e tu premi Invio. **Due eccezioni, sempre avviate da te**: quando premi «Chiedi il riepilogo» (o Esporta
con il task ancora solo nella chat) Helpix invia quel messaggio e legge dalla risposta solo il blocco del riepilogo
`HELPIX-TASK`; quando scrivi nella **finestra rapida** Helpix invia la domanda e ne mostra la risposta.
È un'automazione sul tuo account: i termini d'uso di alcuni servizi vietano l'estrazione automatica delle
risposte, quindi valuta tu se usarla (in alternativa copia il riepilogo con il pulsante Copia).



**Estensione del browser (sperimentale, messa da parte per ora: non è proposta nell'app)**
Google non permette di accedere dai browser integrati nelle app (è una sua misura di sicurezza, che Helpix
rispetta). Per questo Helpix funziona anche **dentro il browser che usi già** (Chrome, Chromium, Edge, Brave,
Vivaldi, Opera, Firefox), dove l'accesso con Google funziona, tramite la sua estensione:
- sotto ogni blocco di codice della chat compare **Esegui con Helpix**: Helpix controlla il comando, lo esegue
  (sudo tramite polkit) e **incolla l'output nella casella della chat**; tu premi Invio. I comandi rischiosi
  mostrano l'avviso direttamente nella pagina e partono solo con *Esegui comunque*;
- a lato della chat ci sono **Screenshot** (selezioni un'area, l'immagine finisce nella casella) e **Diagnosi**
  (la controlli in Helpix, poi viene incollata nella chat);
- anche lo Screenshot e la Diagnosi premuti nella finestra di Helpix vengono incollati nella chat del browser;
- **passare il task**: Helpix apre una chat nuova nel browser e ci incolla testo e screenshot; sul riepilogo
  `HELPIX-TASK` scritto dall'IA compare *Invia il riepilogo a Helpix*;
- se Helpix è chiuso, il primo clic lo avvia; se lo chiudi e riapri, il browser si ricollega da solo.

Si collega da *Impostazioni › Collega il browser…* (o `helpix --connect-browser`): Helpix registra il
collegamento per i browser trovati e mostra la cartella dell'estensione da installare.

L'estensione **non legge le conversazioni e non invia messaggi**: guarda solo i blocchi di codice per metterci
accanto il pulsante e manda a Helpix un blocco soltanto quando premi il pulsante (i clic simulati dalla pagina
vengono ignorati). Il collegamento passa per un socket locale accessibile solo al tuo utente.

Il modo più semplice resta però la finestra di Helpix: ChatGPT, Claude, Copilot e DeepSeek si usano dentro Helpix
accedendo con email. **Account creato con Google?** Su ChatGPT aggiungi una password una volta («Continua con
email», la tua Gmail, «Password dimenticata?») e poi accedi con email e password: è lo stesso account, con le tue
chat. Su Claude basta «Continua con email»: arriva un codice. Se clicchi «Accedi con Google» Helpix mostra
queste istruzioni e ti riporta all'accesso con email. Gemini (solo account Google) si apre nel browser.

**Agenti nel terminale: Claude Code, Codex, Gemini CLI**
Dal menu dell'assistente (*Agenti nel terminale*) Helpix apre l'agente scelto in un terminale vero, dentro la
sua finestra. L'agente si collega con il tuo account nel browser di sistema (quindi anche con Google), legge
i file, esegue i comandi chiedendoti conferma e lavora nella cartella di Helpix, dove trova le istruzioni
(`CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, con i dati del PC e le regole di sicurezza).
- **Screenshot** e **Diagnosi** vengono salvati nella cartella dell'agente e il percorso viene scritto nella
  sua riga di comando: aggiungi la domanda e premi Invio.
- **Riepilogo**: Helpix chiede all'agente di scriverlo nel file `HELPIX-SUMMARY.md` e lo legge da solo; da lì
  il task può passare a una chat web o a un altro agente.
- **Passare il task a un agente**: in *Continua il task con un'altra IA* scegli Claude Code, Codex o Gemini CLI;
  il task va in `HELPIX-TASK.md` (con gli screenshot) e l'agente parte leggendolo.
- Se l'agente non è installato, Helpix mostra il comando ufficiale e lo esegue nel terminale con *Installa*
  (per il tuo utente). Se manca ciò che serve all'installazione (Node.js/npm per Gemini CLI, curl), prima lo
  installa con il gestore pacchetti: la password di amministratore te la chiede il sistema nel terminale.
- Requisiti: Claude Code richiede un abbonamento Claude Pro o Max; Codex l'accesso con ChatGPT (Plus o
  superiore) o una chiave API; Gemini CLI un account Google e Node.js per l'installazione.
- Nel terminale Ctrl+C e Ctrl+V vanno all'agente; per copiare e incollare testo usa Ctrl+Maiusc+C e
  Ctrl+Maiusc+V.

**Continuare un task con un'altra IA** (es. da Claude a ChatGPT)
Helpix registra ogni task: screenshot inviati, comandi eseguiti con il loro output, diagnosi. Ogni IA ha la
sua pagina che resta aperta: passare a un'altra IA è immediato e la chat precedente non si perde. Se c'è un
task in corso altrove compare la barra *Hai un task in corso su ChatGPT*: fai l'accesso con calma, poi
*Porta il task qui* apre *Continua il task con un'altra IA*:
1. *Chiedi il riepilogo a Claude* (sempre disponibile: il riepilogo è il modo per portare con sé la
   conversazione): Helpix incolla la richiesta, la invia e, appena l'IA ha finito di scrivere, legge il
   riepilogo e lo inserisce nel pacchetto. Se non lo trova, lo copi tu con il pulsante Copia del blocco.
   Il riepilogo usa un formato neutro (Obiettivo, Contesto, Cosa è stato fatto, Stato attuale, Prossimi passi),
   valido sia per un guasto da risolvere sia per un lavoro qualsiasi.
2. Controlli l'obiettivo, scegli cosa portare (comandi e risultati, ultimi screenshot) e
   vedi l'anteprima modificabile.
3. *Apri ChatGPT e incolla*: Helpix apre sempre una chat nuova (mai in coda a una conversazione già aperta)
   e incolla testo e screenshot appena la casella è pronta, anche se prima devi fare l'accesso. Tu premi Invio.

I task restano salvati (*Task salvati…*) e si riprendono con qualsiasi IA; *Esporta il task su file…*
crea un file `.helpix` (task + screenshot) da archiviare o passare a un collega, che lo apre con
*Importa un task da file…*.

**Motore API (avanzato, a pagamento a consumo)**
Per tecnici e uso con i clienti: Helpix parla direttamente con l'IA (Claude, OpenAI, Gemini, DeepSeek,
Ollama in locale), esegue i comandi proposti con un clic e rimanda l'output da solo. Si cambia IA a metà
task mantenendo il contesto; le sessioni sono salvate in locale.

**Finestra rapida** (Ctrl+Alt+H, anche con Helpix in secondo piano o chiuso): un riquadro in basso a destra per
chiedere al volo. La stessa scorciatoia la mostra e la nasconde (ce n'è sempre una sola). **Ogni apertura è un
task nuovo**: la finestra è pulita e il primo messaggio apre una chat nuova nell'assistente attivo (web, agente
nel terminale, che riparte, o API); i messaggi successivi restano nello stesso task finché non la chiudi (×, Esc o
la scorciatoia) o premi +. La risposta compare nella finestra rapida mentre arriva, in una piccola area che scorre,
anche con Helpix nascosto nell'area di notifica; la finestra principale resta dov'è (pulsante ↗ per aprirla).
Se Helpix è chiuso, la scorciatoia lo avvia in background: compare solo la finestra rapida. Se la risposta non
arriva entro un paio di minuti la finestra si sblocca da sola e rimanda a Helpix. Per le segnalazioni, cosa è
successo (senza il testo dei messaggi) è in `~/.local/share/helpix/logs/finestra-rapida.log`
(Windows: `%LOCALAPPDATA%\Helpix\logs\finestra-rapida.log`). Se una risposta non si riesce a leggere, nella stessa
cartella c'è anche `pagina-chat.txt`: la struttura della pagina della chat, con l'inizio dei testi, utile per
capire com'è fatto il sito.
È ancorata all'angolo in basso a destra: con il lucchetto in alto si sblocca, la trascini dove vuoi e,
richiudendo il lucchetto, resta ancorata lì (anche alle aperture successive).
Da qui si scelgono anche **modello ed effort**: per gli agenti nel terminale (Claude Code li cambia subito con
`/model` e `/effort`; Codex e Gemini CLI dalla conversazione successiva) e per il motore API (effort inviato
come `output_config.effort` ad Anthropic e `reasoning_effort` a OpenAI e Gemini). Nelle chat web modello ed
effort si scelgono nel selettore della pagina del servizio. Le stesse scelte sono nel pulsante del modello
nella barra di Helpix.
Per mostrarla Helpix legge l'ultima risposta dalla pagina della chat (o dal terminale dell'agente): come per
il riepilogo, è un'automazione sul tuo account che i termini d'uso di alcuni servizi non prevedono.
Al primo avvio Helpix chiede se attivare Ctrl+Alt+H da qualsiasi programma; su Wayland la scorciatoia globale
la concede il desktop (KDE Plasma 6, GNOME 48+, portal GlobalShortcuts su D-Bus, senza dipendenze in più) con
una sua finestra di conferma.

Nei desktop senza quel portal Helpix scrive la scorciatoia nelle impostazioni del desktop, la stessa che si
crea a mano. Lo fa subito quando la attivi, oppure da Impostazioni › Finestra rapida › Scorciatoia globale… ›
*Imposta la scorciatoia nel desktop*:
- GNOME fino alla 47, Budgie, Pantheon e Zorin: impostazioni di GNOME;
- Cinnamon (Linux Mint) e MATE: le loro impostazioni;
- Xfce: `xfconf`;
- COSMIC (Pop!_OS): il suo file delle scorciatoie;
- KDE: un lanciatore «Helpix — richiesta rapida» con Ctrl+Alt+H e la pagina delle scorciatoie per
  confermarlo;
- Hyprland, Sway, niri e LXQt: Helpix mostra la riga da aggiungere alla configurazione, con il pulsante
  *Copia la riga*.

Il comando è `helpix --quick`. Con la finestra rapida in primo piano, Ctrl+Alt+H la nasconde.
Su KDE Plasma recente (6.7.4 e successivi) le scorciatoie del portal vanno riconfermate a ogni avvio: Helpix lo
fa da solo, senza dialoghi. Per capire cosa risponde il desktop: `helpix --test-shortcut` (con Helpix chiuso)
mostra lo stato e se la pressione dei tasti arriva.

**Area di notifica**: Helpix mette la sua icona nell'area di notifica. Chiudendo la finestra (×) resta attivo
lì, con la scorciatoia della finestra rapida sempre disponibile: clic sull'icona per riaprirlo, clic centrale
per la finestra rapida, menu con *Apri*, *Finestra rapida*, *Blocca ora* ed *Esci da Helpix*. Impostazioni ›
«Chiudendo, resta nell'area di notifica» per tornare alla chiusura normale; «Riduci nell'area di notifica» per
nasconderlo subito. Su Wayland
la finestra rapida usa XWayland, l'unico modo per comparire esattamente in basso a destra.
Lanciare `helpix` quando è già aperto porta in primo piano la finestra esistente.

**Modalità tecnico** (icona terminale nella barra): mostra terminale integrato e albero delle cartelle.

**Aspetto**: interfaccia in stile Apple con barra integrata, tema chiaro e scuro. Il pulsante sole/luna
(o Ctrl+Maiusc+L) cambia tema al volo; dal menu Impostazioni › Aspetto si sceglie Automatico, Chiaro o
Scuro (Automatico segue il tema del sistema). La pagina della chat adotta il tema all'avvio di Helpix.
Con la barra integrata la finestra ha gli angoli arrotondati (Impostazioni › «Angoli arrotondati» per
disattivarli; da massimizzata gli angoli tornano dritti). La stessa barra c'è anche nelle altre finestre di Helpix
(pannello Vault, impostazioni, conferme e avvisi); il selettore dei file resta quello del sistema.
Se la barra integrata dà problemi con il tuo desktop: Impostazioni › «Usa la barra del titolo del sistema» (vale
per tutte le finestre).
Stringendo la finestra la barra in alto si adatta: prima nasconde lo stato dell'assistente, poi accorcia i nomi
del modello e del progetto (interi nel suggerimento), poi lascia solo le icone di Screenshot e Diagnosi.

**Schermata iniziale**: all'avvio si sceglie l'assistente, la lingua e il tema. Con l'interruttore «Usa sempre questa
scelta…» la scelta diventa predefinita e la schermata non compare più. Si riapre quando vuoi da Impostazioni ›
*Schermata iniziale…*, e con la spunta *Mostra la schermata iniziale all'avvio* torna a comparire.

**Assistente predefinito**: dal menu dell'assistente (*Imposta Claude come predefinito*) o, nel motore API,
dal pulsante del modello (*Imposta claude-opus-5-5 come predefinito*): all'avvio Helpix si apre così. La ★
indica il predefinito. Nel motore web il modello (es. GPT-5 o Sonnet) si sceglie nel selettore della pagina
del servizio, che lo ricorda con il tuo account.

**Loghi dei servizi**: sono le icone pubblicate dai siti stessi (apple-touch-icon / favicon), scaricate al primo
avvio e conservate in cache; finché non sono disponibili si vede l'iniziale.

**Lingua**: italiano e inglese. Si sceglie nella finestra di avvio o in Impostazioni › Lingua (Helpix si
riavvia per applicarla); in automatico segue la lingua del sistema. In inglese sono tradotti anche il
prompt di sistema dato all'IA e i testi della diagnosi rapida.
Per aggiungere una lingua: `helpix/i18n.py` contiene il catalogo (testo italiano → traduzione).

**Sicurezza facoltativa** (Impostazioni › Sicurezza…, tutto disattivato finché non lo scegli):
- *Blocco con la password del sistema o l'impronta*: all'avvio e dopo un periodo in cui non lo usi (5, 15,
  30 minuti, un'ora o mai) Helpix si blocca; si sblocca con il dialogo di sistema (polkit), con la password
  del tuo utente o con l'impronta se è configurata. Anche la finestra rapida resta bloccata. La prima volta
  Helpix installa una piccola regola polkit (`/usr/share/polkit-1/actions/io.github.crash_fd01.helpix.unlock.policy`)
  chiedendo la password di amministratore. Pulsante con il lucchetto nella barra per bloccarlo subito.
- *Export cifrato*: ogni `.helpix` esportato viene cifrato con AES-256-GCM e una password scelta al momento
  (chiave derivata con scrypt). I file cifrati ricevuti si importano sempre, chiedendo la password.
- Limiti: gli accessi ai servizi web restano nel profilo del browser integrato nella tua cartella utente; il
  blocco impedisce di usarli da Helpix, ma per proteggerli a PC spento serve la cifratura del disco (LUKS).

**Giro guidato e suggerimenti**: al primo avvio Helpix fa fare un giro della finestra a nuvolette.
- Si oscura tutto tranne il pulsante di cui si parla, e una nuvoletta spiega con tono amichevole cosa fa.
- Si naviga con Avanti/Indietro, le frecce, Invio; Esc chiude.
- Agli avvii successivi compare un solo «Lo sapevi?», che non blocca la finestra: si può chiedere un altro
  consiglio o rifare il giro completo.
- Ogni nuvoletta ha la spunta **Mostra i suggerimenti all'avvio**; la stessa voce c'è in Impostazioni, insieme
  a *Guida rapida (giro guidato)* per rifarlo quando vuoi.
- Al primo avvio la domanda sulla scorciatoia Ctrl+Alt+H arriva dopo il giro.

**Filtro privacy** (pulsante a forma di scudo nella barra in alto, spento di default): quando è attivo Helpix
oscura i dati sensibili in **tutto il testo che arriva a un'IA passando da Helpix**.
- Cosa oscura:
  - segreti:
    - password in file di configurazione, JSON, YAML, XML e stringhe di connessione (`DB_PASSWORD=…`,
      `dbPassword`, `Pwd=…`, `<password>…</password>`);
    - credenziali nei comandi (`curl -u`, `mysql -p…`, `sshpass -p`, `--password`, `nmcli … password`,
      `smbclient -U utente%pass`, `docker login -p`, `ldapsearch -w`, `htpasswd -b`, `xfreerdp /p:`,
      `echo … | sudo -S`, `chpasswd`);
    - chiavi WireGuard, Azure AccountKey e kubeconfig;
    - token e chiavi API: OpenAI, Anthropic, GitHub, GitLab, AWS, Google, Stripe, Slack, Telegram,
      Hugging Face, npm, SendGrid, JWT, `Authorization: Bearer`;
    - cookie e firme negli URL (`?sig=`, `?access_token=`);
    - chiavi private (anche PGP, OpenVPN e chiavi tagliate a metà nell'output) e hash delle password
      (`/etc/shadow`, bcrypt);
  - persone: email, telefoni (internazionali o dopo «tel», «cell»…), codice fiscale, IBAN e carte (con le
    cifre di controllo, per non scambiarli per altri numeri), il tuo nome utente (anche nei log di sudo e
    sshd, in `id` e `/etc/passwd`) e le cartelle home di altri utenti;
  - rete: IP pubblici (v4 e v6), indirizzi MAC (anche nel formato Cisco), nomi delle reti Wi-Fi;
  - PC: il nome del PC, Machine ID, Boot ID e numeri di serie;
  - Active Directory: nomi di persone e oggetti (`CN=…`), domini (`DC=…`) e domini interni (`*.local`,
    `*.lan`, `*.internal`, `*.corp`…).
- Dove agisce:
  - output dei comandi;
  - diagnosi rapida (anche quello che aggiungi nell'anteprima);
  - task passato a un'altra IA (anche l'anteprima e il pulsante *Copia*);
  - export su file (gli screenshot restano come sono);
  - finestra rapida;
  - motore API: tutto quello che invii e il messaggio di sistema, che contiene utente, nome del PC e
    cartella;
  - istruzioni per gli agenti;
  - **quello che incolli tu**: Ctrl+V, Maiusc+Ins e *Incolla* nella chat integrata, nella casella del motore
    API e nel terminale degli agenti. Gli appunti di sistema restano com'erano.
- Restano visibili, perché servono per capire il problema:
  - gli IP privati (192.168.x.x, 10.x…) e i DNS pubblici noti (8.8.8.8, 1.1.1.1…);
  - i domini pubblici;
  - le versioni dei pacchetti;
  - i contenitori standard di Active Directory (`CN=Users`…).
- Le regole sono provate su un corpus di casi reali (`tests/privacy_corpus.py`) e su /etc, /var/log e
  /usr/share/doc per evitare falsi positivi. Su 12 KB di output il filtro impiega circa 10 ms.
- Lo stesso dato ha sempre lo stesso segnaposto (`[IP-1]`, `[EMAIL-2]`), così l'IA capisce che due righe
  parlano della stessa cosa. Ogni volta che oscura qualcosa, un avviso dice quanti dati sono stati coperti.
- Non può oscurare gli screenshot, quello che scrivi a mano lettera per lettera, i comandi che un agente
  esegue da sé nel suo terminale e le chat aperte nel browser esterno.

**Sicurezza dei comandi**: `sudo` passa da polkit (la password la chiede il sistema); i comandi rischiosi
(rm -r, mkfs, dd, rimozione pacchetti, curl | sh…) richiedono conferma; le chiavi API stanno nel
portachiavi di sistema.

**Progetti e vault (beta)** — spenti di default: *Impostazioni › Funzioni sperimentali › Progetti e vault (beta)*.
Un progetto è un lavoro che continua in più sessioni, anche con IA diverse. Helpix tiene un file breve con lo stato
attuale (`PROJECT.md`) e lo dà all'IA all'inizio di ogni chat nuova: si riparte senza rispiegare e il contesto resta
piccolo (circa 1000 token) invece di una cronologia che cresce. Specifica completa: [`PROGETTI.md`](PROGETTI.md).
- **Selettore *Progetto*** nella barra: scegli un progetto o *Nuovo progetto…*, che chiede che tipo di progetto è
  (Generico, Applicazione, Studio / tutor, Ricetta, Problema del PC, Scrittura: ogni tipo ha le sue sezioni e dice
  all'IA come aiutarti). Puoi incollare un riepilogo fatto da un'altra IA; *Copia la richiesta per un'altra IA* te lo
  fa preparare nel formato giusto. Aprendolo, Helpix avvia un
  task nuovo con il contesto: lo incolla nella chat web (tu premi Invio), lo mette nel messaggio di sistema del motore
  API o nelle istruzioni degli agenti nel terminale. Quando apri Helpix si parte sempre **senza progetto**: lo apri tu
  dal selettore quando serve.
- **Salva progetto**: Helpix chiede all'IA solo le modifiche a `PROJECT.md` e una nota della sessione (blocco
  `HELPIX-PROJECT`), le applica e ti mostra l'anteprima modificabile; si salva solo quando premi *Salva*. In
  alternativa *Automatico con annullamento* (Impostazioni dei progetti). *Compatta il progetto* lo riscrive più corto
  quando supera il limite. Le versioni precedenti restano (le ultime 20) e si ripristinano dal pannello Vault.
- **Salvare scrivendolo nella chat**: nella chat principale (web o API, non negli agenti nel terminale) puoi scrivere
  per esempio «ok abbiamo finito, salva quello che abbiamo fatto nel progetto test». Il messaggio non va all'IA:
  Helpix riconosce il progetto (maiuscole, accenti e parole in più non contano), lo apre nella stessa chat se non è
  quello aperto e fa come *Salva progetto*, anteprima compresa. «Salva nel progetto» senza nome usa quello aperto.
  Se il nome non corrisponde a nessun progetto, Helpix chiede se crearlo (*Crea e salva la conversazione*), se
  mandare il messaggio all'IA così com'è o se annullare.
- **Creare un progetto scrivendolo nella chat**: «crea progetto tommaso e salvalo» o «nuovo progetto Casa». Helpix
  non crea niente da solo: apre una finestra con il nome (correggibile) e i pulsanti *Crea e salva la conversazione*,
  *Crea*, *Invia all'IA* (per le richieste che erano per l'IA, come «crea un progetto Django con login») e *Annulla*.
  Se un progetto con quel nome esiste già, propone di usare quello.
- Le due funzioni si spengono da *Impostazioni dei progetti*. Helpix guarda solo il messaggio che invii, e solo se è
  corto e contiene sia «salva/aggiorna/crea/nuovo» sia «progetto».
- **Note**: le note vecchie non vanno all'IA. Se gliene serve una scrive `HELPIX-NOTA: titolo`: copia la riga e
  compare la barra *L'IA chiede la nota… — Incolla nella chat*. Gli agenti la leggono da soli con
  `helpix vault cat "titolo"` e `helpix vault search "parole"` (Helpix aperto).
- **Solo per me**: la sezione di `PROJECT.md` che non viene mai inviata a nessuna IA.
- **Bozza della sessione** ogni 10 minuti (comandi, output, diagnosi: niente IA, niente token) e **promemoria**
  «Salvare nel progetto?» quando cambi progetto, apri un task nuovo, passi a un'altra IA o esci.
- **Pannello Vault** (*Progetto › Apri il vault…*): a sinistra progetti e note con la ricerca e il lucchetto; al
  centro la nota (*Leggi/Modifica*, link `[[ ]]`, decisioni «in vigore», «Solo per me» evidenziata) o il **Grafo**,
  l'albero del progetto (obiettivo, rami, punti ✓ fatti e gialli aperti; i rami si aprono e si chiudono, i fatti si
  raccolgono con «Solo aperti»; un clic su un punto apre la sua scheda con *Segna come fatto* e *Riprendi con l'IA
  da qui*), *Riprendi con…*,
  *Incolla nella chat* e il peso in token; a destra cosa va all'IA nella prossima chat, «Citata da» e le note recenti
  (*nel contesto* / *archivio*). Le versioni precedenti si ripristinano dall'albero. Con il pulsante «⋯» o il tasto
  destro nell'albero rinomini il progetto ed elimini note, file o l'intero progetto (anche da *Progetto › Elimina il
  progetto…*): finisce nel **Cestino** in fondo all'albero, da cui si ripristina o si elimina definitivamente.
- **Guida a nuvolette**: parte da sola la prima volta che attivi la funzione e la prima volta che apri il vault; si
  rifà da *Progetto › Guida ai progetti* e dal pulsante *Guida* del pannello.
- **Il vault** è una cartella di file Markdown (`~/.local/share/helpix/vault`, `%LOCALAPPDATA%\Helpix\vault`),
  leggibile anche con un editor o con Obsidian. **Cifratura facoltativa** (*Impostazioni dei progetti › Cifra il
  vault…*): password, 8 codici usa e getta per reimpostarla se la dimentichi, file di recupero facoltativo, sblocco
  facoltativo con il portachiavi (dopo la conferma di polkit o Windows Hello). Il vault cifrato si blocca insieme a
  Helpix (blocco di Impostazioni › Sicurezza, anche per inattività), con *Progetto › Blocca il vault* o chiudendo
  Helpix. *Esporta in chiaro* ne fa una copia leggibile; *Esporta il progetto…* (menu Progetto o clic destro sul
  progetto nel pannello) mette un solo progetto in un file `.zip`, cifrato con una password sua o in chiaro, da
  passare a un collega; *Importa un progetto…* (menu Progetto, o clic destro nel vuoto dell'elenco del pannello) e *Importa…*
  riportano nel vault i progetti di un file `.zip` esportato, di un'esportazione o di un altro vault (anche cifrato)
  senza sovrascrivere niente; `helpix/vault_crypto.py` lo decifra anche senza Helpix.
  Persi password, codici e file, i dati non si recuperano.

**Segnala un problema** (ingranaggio delle impostazioni): Helpix prepara una segnalazione con
versione, sistema, impostazioni, ultime righe dei registri e lo stato del vault **senza contenuti** (mai note,
PROJECT.md, chiavi o percorsi del vault); la diagnosi del PC si aggiunge solo se la spunti. Tutto passa dal filtro
privacy e compare in anteprima, modificabile: parte esattamente quello che vedi, verso un archivio privato letto
solo da chi sviluppa Helpix (servizio in `tools/segnalazioni`). Se l'invio non è attivo o non riesce, *Salva come
file…* la salva sul Desktop da mandare a mano.

## Installazione

### Dal repository (consigliato)

```bash
curl -fsSL https://crash-fd01.github.io/Helpix/setup.sh | sudo sh
```

Aggiunge il repository firmato di Helpix e lo installa. Da lì gli aggiornamenti arrivano insieme a quelli del
sistema: `sudo apt upgrade`, `sudo dnf upgrade`, `sudo zypper update`, o il centro aggiornamenti del desktop.
In più, all'avvio Helpix controlla se c'è una versione nuova e propone *Aggiorna ora*: aggiorna solo Helpix con il
gestore pacchetti (la password la chiede il sistema) e poi si riavvia. Vedi [Aggiornamenti](#aggiornamenti).
- Funziona su Debian 12+, Ubuntu 22.04+, Mint 21+, Pop!_OS, Zorin, Fedora, RHEL/Alma/Rocky 9+, openSUSE
  Tumbleweed e Leap 15.6, Silverblue/Kinoite (con `rpm-ostree`). Serve glibc ≥ 2.34 su x86_64, ≥ 2.39 su ARM64.
- Lo script si può leggere prima: [`site/setup.sh`](../site/setup.sh). Chi preferisce i comandi a mano li trova
  sulla [pagina di installazione](https://crash-fd01.github.io/Helpix/), insieme all'impronta della chiave.
- Il pacchetto ha dentro il suo Python e Qt (`/opt/helpix`, circa 800 MB installato), quindi non dipende dalle
  versioni della distribuzione; le librerie di sistema che servono le installa apt/dnf/zypper.
- Per toglierlo: `curl -fsSL https://crash-fd01.github.io/Helpix/setup.sh | sudo sh -s -- --remove`
  (le impostazioni restano nella tua cartella utente).
- I pacchetti sono anche nelle [release](https://github.com/Crash-FD01/Helpix/releases), con `SHA256SUMS` firmato.

Se prima lo avevi installato con `install.sh`, toglilo con `./uninstall.sh` (senza `--purge` impostazioni e
accessi restano e il pacchetto li ritrova).

### Windows

Scarica `Helpix-<versione>-Setup.exe` dall'[ultima release](https://github.com/Crash-FD01/Helpix/releases/latest) e
aprilo. Si installa per il tuo utente, senza permessi di amministratore (nella prima schermata puoi scegliere di
installarlo per tutti gli utenti), con la voce nel menu Start e la disinstallazione da *Impostazioni › App*.
- Serve Windows 10 versione 1809 o più recente, oppure Windows 11, a 64 bit (x64).
- **SmartScreen:** il programma non è ancora firmato digitalmente, quindi al primo avvio Windows mostra «Windows ha
  protetto il PC». Premi *Ulteriori informazioni › Esegui comunque*. Puoi controllare il file con `SHA256SUMS`
  (firmato) della release.
- **Aggiornamenti:** all'avvio Helpix controlla se c'è una versione nuova e, con *Aggiorna ora*, scarica l'installer,
  ne controlla l'impronta e lo avvia: Helpix si chiude, si aggiorna e si riapre, con impostazioni e accessi. Vedi
  [Aggiornamenti](#aggiornamenti).

Cosa cambia rispetto a Linux:
- I comandi girano in **PowerShell 7, incluso nel programma** (cartella `pwsh`, licenza MIT): Helpix non usa
  `powershell.exe` di Windows, che alcuni antivirus bloccano quando lo avvia un altro programma, e la versione è
  sempre la stessa su ogni PC. È anche il primo nel PATH dei programmi che Helpix avvia: gli script d'installazione
  degli agenti e gli agenti stessi (Codex, Claude Code) trovano lui. Non invia dati d'uso a Microsoft. Quando
  servono i permessi di
  amministratore l'IA scrive `sudo` davanti e Windows chiede conferma con il Controllo account utente; gli avvisi
  coprono anche i comandi rischiosi di Windows (`Remove-Item -Recurse`, `diskpart`, `reg delete`, `bcdedit`,
  disattivazione di antivirus o firewall…).
- La scorciatoia Ctrl+Alt+H funziona da qualsiasi programma senza impostare nulla.
- Il blocco facoltativo usa Windows Hello (PIN, impronta o volto).
- Gli agenti nel terminale usano ConPTY; Helpix li installa con i comandi ufficiali per Windows (Node.js, per Gemini
  CLI, con winget).
- Impostazioni in `%APPDATA%\Helpix`, dati e accessi in `%LOCALAPPDATA%\Helpix`.
- Codex: se lo script ufficiale si ferma con «punto di montaggio non attendibile» (Windows 11 blocca le giunzioni
  create dall'utente, RedirectionGuard), Helpix installa lo stesso pacchetto ufficiale della release GitHub di Codex
  in `%LOCALAPPDATA%\Helpix\agents\codex`, senza giunzioni, e lo aggiunge al PATH dell'utente.
- Se l'installazione di un agente non riesce, l'errore resta nel terminale e il registro completo è in
  `%LOCALAPPDATA%\Helpix\logs\install-<agente>.log` (utile da allegare a una segnalazione).

### Aggiornamenti

All'avvio (e una volta al giorno, se Helpix resta aperto) Helpix chiede a GitHub qual è l'ultima versione:
l'indirizzo pubblico delle release, senza inviare nulla di tuo. Se ce n'è una nuova compare un avviso con il link
alle novità e tre scelte: *Aggiorna ora*, *Salta questa versione*, *Più tardi*.

| Installato con | *Aggiorna ora* |
|---|---|
| Windows (installer) | scarica il nuovo installer, ne controlla l'impronta con `SHA256SUMS` della release, lo avvia: Helpix si chiude e si riapre aggiornato |
| Pacchetto .deb (apt) | `apt-get install --only-upgrade helpix`, aggiornando solo il repository di Helpix |
| Pacchetto .rpm (dnf, zypper) | `dnf upgrade --refresh helpix` / `zypper update helpix` |
| Silverblue, Kinoite… | mostra il comando: `sudo rpm-ostree upgrade`, poi riavvio del PC |
| Sorgenti (`install.sh`) | mostra il comando: `git pull && ./install.sh` |

Per controllare subito: *Impostazioni › Controlla gli aggiornamenti*. Per spegnere il controllo automatico:
*Impostazioni › Avvisami delle nuove versioni*.

### Dai sorgenti (Arch, sistemi più vecchi, sviluppo)

```bash
git clone https://github.com/Crash-FD01/Helpix.git helpix && cd helpix
./install.sh        # installa per l'utente corrente e le dipendenze di sistema che mancano
helpix              # oppure dal menu delle applicazioni
helpix --setup      # riapre la schermata iniziale (anche da Impostazioni › Schermata iniziale…)
./uninstall.sh      # rimuove (con --purge anche dati, login web e impostazioni)
```

Per aggiornare: `git pull && ./install.sh`.

**Dipendenze risolte da sole.** `install.sh` installa con il gestore pacchetti della distribuzione (dnf, apt,
pacman, zypper) tutto quello che manca. Mostra prima l'elenco; la password di amministratore la chiede sudo.
- **Python**, se è assente o troppo vecchio: per esempio `python3.11` su RHEL 8 e openSUSE Leap, `python3-venv`
  su Debian/Ubuntu.
- **Librerie di sistema che servono a Qt**: Helpix controlla con `ldd` i moduli di Qt che usa e installa solo
  quello che manca davvero (di solito `libxcb-cursor`, necessaria alla finestra rapida).
- **Strumenti per gli screenshot**: `xprop`/`xwininfo` su X11, PyGObject su Wayland.
- **Area di notifica su GNOME** (Fedora, Debian, Arch, openSUSE): l'estensione AppIndicator, installata e attivata
  per il tuo utente. Si vede dal prossimo accesso.

Altre cose da sapere:
- `./install.sh --no-deps` non tocca il sistema e si limita a dire cosa manca.
- Il controllo si ripete quando vuoi da *Impostazioni › Dipendenze di sistema…*, che installa con la finestra
  della password del sistema. Da terminale: `python -m helpix.sysdeps check` o `install`.
- Sui sistemi immutabili (Silverblue, Kinoite, Bazzite) Helpix non installa pacchetti: mostra il comando
  `rpm-ostree install …` da eseguire.

L'estensione del browser è messa da parte: `install.sh` non registra più il collegamento nativo. Per provarla
comunque: `helpix --connect-browser`, poi carica `helpix/data/extension/chromium` come estensione non pacchettizzata
(`helpix --disconnect-browser` rimuove il collegamento).

Requisiti:
- Linux x86_64 o aarch64 con glibc ≥ 2.28 e Python ≥ 3.9 (non Alpine/musl, non NixOS con pip).
- `install.sh` sceglie Qt da solo. Con glibc ≥ 2.34 (≥ 2.39 su ARM): Qt 6.12 se Python è 3.12 o più recente
  (Fedora, Ubuntu 24.04+, Debian 13, Arch, Tumbleweed), Qt 6.11 con Python 3.10/3.11 (Ubuntu 22.04, Mint 21,
  Debian 12): la 6.12.0 con quelle versioni di Python fa chiudere il programma dopo poco. Con glibc più vecchia
  usa Qt 6.8/6.9 (RHEL 8, Debian 11, Ubuntu 20.04, Leap 15, Raspberry Pi OS 12). Helpix è provato con tutte.
  I pacchetti dei repository non dipendono da questo: hanno dentro Python 3.13 e Qt 6.12.
- Dipendenze Python: PySide6, requests, keyring, cryptography, jeepney. L'installazione scarica Qt e il suo
  browser integrato (circa 300 MB).
- Distribuzioni e desktop provati, con quello che funziona in ciascuno: [`audit-roadmap.md`](audit-roadmap.md) §2.

Sviluppo: `pip install -e .` poi `python -m helpix`. Test: `tests/run_all.sh` (ogni suite in un processo
separato; i test dei desktop usano gli schemi veri di GNOME, Cinnamon, MATE e xfconfd in una sessione D-Bus
privata). Test end-to-end dell'estensione in Chromium vero (con pagine di chat finte):
`xvfb-run -a python tests/e2e/run_e2e.py`. Come contribuire e come si pubblica una versione:
[CONTRIBUTING.md](../CONTRIBUTING.md).

Estensione: i sorgenti sono in `extension/src`; `python tools/build_extension.py` crea
`helpix/data/extension/{chromium,firefox}` e i pacchetti per gli store in `dist/`. Il campo `key` del manifest
Chromium fissa l'ID `kcnapjkchmgjacppmmajcddjoemeahdj`; la chiave privata corrispondente (`.pem`) non va mai
messa nel repository.

## Struttura

| File | Ruolo |
|---|---|
| `helpix/ui/web_panel.py` | Motore web: profilo persistente, popup di accesso, incolla nel campo attivo, rilevamento comandi copiati |
| `helpix/ui/region_selector.py`, `ui/shot_controller.py` | Selezione area/finestra su schermo congelato, regia dello screenshot |
| `helpix/ui/command_bar.py` | Barra "Hai copiato un comando" ed esito da incollare |
| `helpix/task.py`, `ui/handoff_dialog.py`, `ui/transfer_bar.py` | Registro del task, riepilogo, pacchetto per la nuova IA, file .helpix |
| `helpix/site_icons.py` | Icone ufficiali dei servizi (download, cache, piastrelle) |
| `helpix/ui/external_page.py` | Servizio aperto nel browser di sistema: stato del collegamento, istruzioni, lista da incollare |
| `extension/src/` | Estensione del browser: pulsanti nella chat (`content.js`), collegamento nativo (`background.js`) |
| `helpix/bridge_host.py`, `bridge.py` | Host di native messaging avviato dal browser e server locale nell'app |
| `helpix/native_install.py`, `ui/browser_dialog.py` | Registrazione dell'host nei browser e finestra «Collega il browser» |
| `helpix/security.py`, `ui/security_dialog.py`, `data/polkit/` | Blocco con polkit, export cifrato (AES-256-GCM + scrypt) |
| `helpix/ui/quick_window.py`, `instance.py`, `global_shortcut.py`, `shortcut_setup.py` | Finestra rapida, istanza unica, scorciatoia globale (portal su D-Bus o impostata nel desktop) |
| `helpix/agents.py`, `pty_process.py`, `ui/agent_panel.py`, `ui/terminal_view.py` | Agenti nel terminale: pseudo-terminale, xterm.js (`data/xterm`, licenza MIT), istruzioni e riepilogo su file |
| `helpix/diagnostics.py` | Diagnosi rapida in sola lettura |
| `helpix/ui/tour.py` | Giro guidato e consiglio del giorno a nuvolette |
| `helpix/privacy.py` | Filtro privacy: oscura segreti, token, email, IP pubblici, utente e nome del PC |
| `helpix/sysdeps.py` | Dipendenze di sistema: ldd sui moduli di Qt, pacchetti per dnf/apt/pacman/zypper |
| `helpix/providers.py`, `session.py` | Motore API: connettori e sessioni in formato neutro |
| `helpix/executor.py` | Esecuzione comandi, cartella corrente, polkit, analisi dei rischi |
| `helpix/screenshot.py`, `portal_screenshot.py` | Cattura su X11/Wayland |
| `helpix/ui/start_dialog.py`, `ui/main_window.py` | Finestra di avvio e finestra principale |
| `helpix/theme.py`, `icons.py`, `ui/controls.py`, `ui/frameless.py`, `ui/dialog_frame.py` | Tema chiaro/scuro, icone, componenti, barra integrata (anche nelle finestre di dialogo) |
| `helpix/data/fonts/` | Inter e JetBrains Mono (SIL Open Font License, testo della licenza incluso) |
| `helpix/data/icons/` | Icona dell'app in 8 dimensioni (16–512 px) |
| `helpix/i18n.py` | Lingue: catalogo italiano → inglese e funzione `tr()` |
| `helpix/vault.py`, `vault_crypto.py`, `project.py`, `passwords.py` | Progetti e vault (beta): archivio in chiaro o cifrato, slot delle chiavi, aggiornamenti `HELPIX-PROJECT`, codici di recupero (`data/parole-it.txt`) |
| `helpix/ui/project_mixin.py`, `ui/vault_panel.py`, `ui/vault_dialogs.py` | Selettore e salvataggio dei progetti, pannello Vault, cifratura, sblocco e recupero |

## Limiti noti

- Su Wayland Helpix non può vedere le finestre degli altri programmi: per una finestra si usa il
  dialogo di sistema. Su GNOME il portal può chiedere il permesso per lo screenshot.
- Su Wayland con più monitor il selettore compare sullo schermo dove si trova il puntatore.
- Con un servizio aperto nel tuo browser senza l'estensione Helpix non può incollare da solo: copia, e tu premi Ctrl+V.
- L'estensione è provata in Chromium vero su pagine di chat finte che imitano gli editor dei siti; i siti reali
  cambiano spesso la loro pagina: se l'incolla non riesce compare l'avviso con il pulsante *Copia*.
- Firefox: senza firma di Mozilla l'estensione si carica solo in modo temporaneo.
- I comandi della barra *Esegui* girano senza terminale vero: programmi interattivi (nano, top, ssh…) vanno
  usati dagli agenti nel terminale.
- Distribuzioni immutabili (Silverblue, Kinoite, SteamOS): la regola polkit per il blocco non si può installare
  in /usr, quindi il blocco non si attiva (l'export cifrato funziona). Se la regola sparisce dopo
  un aggiornamento, Helpix si apre senza blocco invece di chiuderti fuori.
- Windows: l'installer non è ancora firmato (avviso di SmartScreen al primo avvio). La versione per macOS è nel piano
  in [`audit-roadmap.md`](audit-roadmap.md).
- Windows: il dialogo di Windows Hello aperto da un programma desktop a volte compare dietro le altre finestre;
  Helpix prova a portarlo davanti, altrimenti lo trovi nella barra delle applicazioni.
- Windows: un comando eseguito come amministratore non si può fermare da Helpix (è un processo elevato): se serve,
  chiudilo da Gestione attività.
- GNOME su Fedora e Debian non ha l'area di notifica: `install.sh` (e Impostazioni › Dipendenze di sistema)
  installa e attiva l'estensione AppIndicator (`gnome-shell-extension-appindicator`). Se è già installata ma
  spenta, la attiva soltanto; al primo avvio Helpix lo propone una volta. GNOME carica le estensioni nuove
  all'accesso, quindi l'icona compare dopo essere usciti e rientrati. Su Ubuntu e Zorin c'è già.
- Gemini CLI richiede Node.js 20 o superiore: su distro con un Node.js più vecchio Helpix lo installa ma avvisa.

## Roadmap

- [x] v0.8 — Estensione per Chrome, Chromium, Edge, Brave, Vivaldi, Opera e Firefox
- [ ] Pubblicazione dell'estensione su Chrome Web Store e addons.mozilla.org
- [x] v0.9 — Agenti nel terminale: Claude Code, Codex, Gemini CLI con contesto, screenshot e riepilogo su file
- [x] v0.15 — Pacchetti .deb e .rpm con repository firmati: aggiornamenti con apt, dnf e zypper
- [ ] Root con whitelist di azioni tramite polkit
- [x] v0.11 — Blocco con password di sistema/impronta ed export cifrato (facoltativi)
- [ ] Configurazione cifrata ed esportazione via QR
- [x] v0.11.5 — Revisione completa: socket privati senza /tmp, terminale con `setsid --ctty`, installazione robusta su più distribuzioni
- [x] v0.12 — Filtro privacy con pulsante; dipendenze di sistema installate da sole (install.sh e Impostazioni)
- [x] v0.13 — Giro guidato a nuvolette e consiglio del giorno (disattivabili)
- [x] v0.14.0 — Prima versione pubblica: licenza GPL-3.0-or-later (conforme REUSE), revisione finale
- [x] v0.13.4 — Compatibilità con i desktop più usati (Cinnamon, MATE, Xfce, COSMIC, Hyprland/Sway…) e Qt 6.8/6.9 per le distribuzioni con glibc meno recente
- [x] v0.18 — Finestra rapida: un task nuovo a ogni apertura, risposte anche con Helpix nascosto o chiuso
- [x] v0.19 — Progetti e vault (beta, spenti di default): progetti che continuano tra sessioni e IA, vault Markdown con cifratura facoltativa ([`PROGETTI.md`](PROGETTI.md))
- [x] v0.17 — Controllo degli aggiornamenti all'avvio con *Aggiorna ora*, su Windows e Linux
- [x] v0.16 — Versione per Windows: PowerShell con Controllo account utente, scorciatoia globale, agenti con ConPTY,
  Windows Hello, diagnosi, installer e avviso delle nuove versioni
- [ ] Firma digitale dell'installer di Windows
- [ ] Versione per macOS (piano in [`audit-roadmap.md`](audit-roadmap.md))

## Licenza

Copyright © 2026 Crash.

Helpix è software libero: puoi ridistribuirlo e/o modificarlo secondo i termini della **GNU General Public
License, versione 3 o (a tua scelta) successiva** (`GPL-3.0-or-later`, testo completo nel file `LICENSE`).
È distribuito nella speranza che sia utile, ma **senza alcuna garanzia**, neppure implicita di
commerciabilità o di idoneità a uno scopo particolare.

- **Licenze per file:** il progetto segue lo standard [REUSE](https://reuse.software). Ogni file dichiara autore
  e licenza (intestazioni SPDX nel codice, `REUSE.toml` per immagini e dati); `reuse lint` lo verifica.
- **Componenti di terzi:** xterm.js (MIT), font Inter e JetBrains Mono (SIL Open Font License 1.1); Qt e
  PySide6 (LGPL-3.0) e le librerie Python, installati a parte da pip. Elenco e dettagli in
  [`THIRD-PARTY-NOTICES.md`](../THIRD-PARTY-NOTICES.md), testi delle licenze in `LICENSES/`.
- **Marchi:** ChatGPT, Claude, Gemini, Copilot, DeepSeek, Codex e Claude Code sono marchi dei rispettivi
  proprietari. Helpix non è affiliato a OpenAI, Anthropic, Google, Microsoft o DeepSeek, né approvato da loro.
- I metadati per i software center (`packaging/*.metainfo.xml`) sono CC0-1.0.
