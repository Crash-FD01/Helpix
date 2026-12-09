<!-- SPDX-FileCopyrightText: 2026 Crash
     SPDX-License-Identifier: GPL-3.0-or-later -->
# Progetti e vault (beta) — specifica

Stato: **beta**, spenta di default (*Impostazioni › Funzioni sperimentali › Progetti e vault*).
Questa pagina descrive come funziona e perché è fatta così; per l'uso c'è la [guida](GUIDA.md).

## L'idea

Un **progetto è un task che continua**: lo stesso lavoro portato avanti in più sessioni, anche con IA diverse.
Invece di rimandare ogni volta tutta la conversazione, Helpix tiene un file breve con lo stato attuale
(`PROJECT.md`) e lo incolla all'inizio di ogni chat nuova. Il passato resta in note separate, che l'IA chiede solo
quando servono.

Obiettivi, in quest'ordine:
1. **Continuità**: si riparte dopo giorni, o con un'altra IA, senza rispiegare.
2. **Contesto piccolo e fisso** (~1000 token) invece di una cronologia che cresce: meno token con API e agenti,
   meno limiti d'uso con gli account web, risposte migliori.
3. **Semplicità**: per l'utente ci sono un selettore e un pulsante *Salva progetto*. Il resto lo gestisce Helpix.

Regole che non cambiano: Helpix agisce solo quando l'utente preme un pulsante; ogni aggiornamento del progetto
fatto dall'IA si vede in anteprima prima di essere salvato (salvo l'opzione *Automatico con annullamento*).

## Il vault su disco

Una cartella di file Markdown, leggibile anche senza Helpix (e compatibile con Obsidian, link `[[ ]]` compresi).
Posizione predefinita: `~/.local/share/helpix/vault` su Linux, `%LOCALAPPDATA%\Helpix\vault` su Windows
(non in Documenti: su molti PC è dentro OneDrive, che crea conflitti e file «solo online»). Si può scegliere
un'altra cartella; se è dentro OneDrive Helpix avvisa.

Il vault vuole una cartella tutta sua: scegliendone una che ha già altri file, Helpix propone la sottocartella
«Vault Helpix». In ogni caso del vault fanno parte solo `progetti/` e `.cestino/` (più intestazione, `.backup/` e
`dati/`): qualunque altro file nella cartella non viene elencato, cifrato, esportato né cancellato. Se nella
cartella c'è già una `dati/` con file non cifrati la cifratura si ferma con un messaggio; una `dati/` con soli file
cifrati rimasta da prima (cifratura interrotta) non si cancella, va in `.backup/`.

```
vault/
├── helpix-vault.json          intestazione: formato, versione, cifratura (slot delle chiavi)
├── .backup/                   copie dell'intestazione prima di ogni modifica (vault cifrato)
└── progetti/<nome>/
    ├── PROJECT.md             stato attuale: sempre incollato all'inizio di una chat nuova
    ├── INDEX.md               una riga per nota: data, titolo, sintesi
    ├── note/AAAA-MM-GG-titolo.md   una nota per ogni salvataggio
    ├── file/                  dettagli: codice, errori esatti, configurazioni
    ├── sessioni/<task>.md     bozze automatiche della sessione (comandi, output, diagnosi)
    └── .versioni/             versioni precedenti di PROJECT.md (le ultime 20)
.cestino/<nome>-<data>/        progetti e note eliminati, finché non si svuota il cestino
```

### PROJECT.md

Sezioni fisse, in quest'ordine:

```markdown
# Nome del progetto

## Obiettivo
## Contesto
## Decisioni in vigore
- 2026-11-07 Testo della decisione
## Stato
## Prossimi passi
## Riferimenti
## Solo per me
```

- **Solo per me** non viene mai inviata a nessuna IA (né incollata, né scritta nei file degli agenti) e le
  modifiche proposte dall'IA non la toccano.
- Tetto consigliato: **1000 token** (stima: caratteri / 4), regolabile in *Progetto › Impostazioni dei progetti…*
  (500, 1000, 2000 o 4000: i valori alti servono a chi usa modelli con contesti grandi e accetta di pagare quei
  token a ogni chat). Oltre, Helpix propone *Compatta il progetto*; non blocca niente.
- Una decisione superata esce da `PROJECT.md` e resta nella nota della sessione in cui è stata sostituita
  («Decisione superata: … → …»): l'IA vede solo quelle in vigore.

#### Tipi di progetto

*Nuovo progetto* (e la finestra di «crea progetto X» scritto nella chat) chiede **«Che tipo di progetto è?»**. Il tipo
aggiunge le sue sezioni tra *Contesto* e *Decisioni in vigore* e dà all'IA un'indicazione di una riga; le sezioni di
sempre restano tutte (servono al Grafo e agli aggiornamenti).

| Tipo | Sezioni in più | Indicazione per l'IA, in breve |
|---|---|---|
| Generico | — | — (come prima dei tipi) |
| Applicazione / programma | Funzioni · Bug e problemi aperti · Versioni e rilasci | file, comandi e versioni precisi |
| Studio / tutor | Argomenti · Esercizi · Dubbi | un passo alla volta, verifica che ho capito, niente soluzione subito |
| Ricetta / cucina | Ingredienti · Procedimento · Prove e varianti | dosi precise, cosa è cambiato a ogni prova |
| Problema del PC | Sintomi · Tentativi · Soluzione | errori esatti, niente tentativi già falliti, spiegare i comandi |
| Scrittura | Struttura · Personaggi e temi · Revisioni | rispettare stile e scelte fatte |

- Il tipo sta nelle proprietà in cima a `PROJECT.md`, nel formato di Obsidian; Generico non scrive niente, quindi i
  progetti creati prima restano uguali:

  ```markdown
  ---
  tipo: ricetta
  ---
  # Pane con lievito madre
  ```
- All'IA va la riga «Tipo di progetto: … . indicazione», non le proprietà grezze; la richiesta di aggiornamento
  elenca le sezioni vere del progetto. Se l'IA, compattando, toglie le proprietà, Helpix rimette il tipo.
- Un riepilogo incollato in *Nuovo progetto* riceve le sezioni del tipo che gli mancano (prima delle decisioni);
  quelle che ha già non si toccano. Il pannello Vault mostra «Tipo di progetto: …» al posto delle proprietà.
- I tipi e le loro indicazioni sono in `PROJECT_TYPES` (`helpix/project.py`).

### Note e indice

- Nota: `note/2026-11-07-titolo-breve.md`, con titolo, data, IA usata, testo, decisioni prese e decisioni superate
  (servono al Grafo; l'IA le legge solo se chiede la nota).
- Riga dell'indice: `- 2026-11-07 · [[2026-11-07-titolo-breve|Titolo breve]] — sintesi`.
- All'apertura del progetto si incollano solo le **ultime 3 righe** dell'indice.

## I flussi

### Apri un progetto

Selettore *Progetto* nella barra. Scegliendo un progetto Helpix apre un task nuovo collegato al progetto e:
- **chat web**: incolla in una chat nuova `PROJECT.md` (senza *Solo per me*), le ultime righe dell'indice e le
  istruzioni per chiedere le note; l'utente preme Invio;
- **motore API**: lo stesso testo va nel messaggio di sistema di ogni richiesta;
- **agenti nel terminale**: lo stesso testo va in `CLAUDE.md`/`AGENTS.md`/`GEMINI.md`, con i comandi per leggere
  le note. Questi file stanno nella cartella dell'agente (`agent/` nei dati di Helpix), **in chiaro anche se il
  vault è cifrato**: l'agente deve poterli leggere. Helpix toglie da lì il testo del progetto, la nota letta e
  l'aggiornamento scritto dall'agente quando si chiude il progetto, si blocca il vault o si esce (e all'avvio, se
  si era chiuso male).

Il filtro privacy, se acceso, si applica a tutto quello che esce.

All'avvio Helpix parte sempre **senza progetto** (anche se alla chiusura ce n'era uno aperto): un progetto si apre
solo quando lo sceglie l'utente.

### Salva progetto

Il pulsante chiede all'IA un blocco con **solo le modifiche** e la nota della sessione:

```
HELPIX-PROJECT
NOTA: Titolo breve della sessione
Cosa è stato fatto, risultati, problemi aperti (poche righe).
MODIFICHE:
+ Decisioni in vigore: 2026-11-07 nuova decisione
- Prossimi passi: riga da togliere, come è scritta ora
~ Decisioni in vigore: decisione vecchia => decisione nuova
= Stato: nuovo stato in una o due frasi
```

- `+` aggiunge una riga, `-` la toglie, `~` la sostituisce (in *Decisioni in vigore* la vecchia diventa
  «superata» nella nota), `=` riscrive la sezione.
- Helpix applica le modifiche a `PROJECT.md` (confronto tollerante su maiuscole, spazi, date e trattini) e mostra
  l'anteprima: `PROJECT.md` risultante e nota, entrambi modificabili, più l'elenco delle modifiche e quelle che
  non ha potuto applicare. *Salva* scrive tutto; la versione precedente va in `.versioni/`.
- Come arriva il blocco: chat web → Helpix lo invia e legge la risposta (lo stesso meccanismo del riepilogo del
  task); motore API → una chiamata separata che non tocca la conversazione; agenti → l'agente lo scrive nel file
  `HELPIX-PROJECT.md`, che Helpix legge. In ogni caso funziona anche copiando il blocco a mano.
- Lettura della risposta nella chat web: contano solo i blocchi comparsi **dopo** la richiesta (quelli dei
  salvataggi precedenti nella stessa chat si ignorano); il blocco si cerca nei blocchi di codice e, se l'IA l'ha
  scritto come testo normale, nella risposta dal marcatore in poi. È finito quando resta uguale per due controlli
  senza pulsante Stop, oppure per ~10 secondi anche con un pulsante «Stop» sempre visibile. Il tempo massimo (4
  minuti) si allunga finché l'IA scrive, fino a 15 minuti. Ogni passaggio va in `helpix.log` («riepilogo/progetto:
  …»), anche quando non trova niente.
- **Compatta il progetto**: stessa strada, ma l'IA restituisce `PROJECT.md` intero e più corto (blocco con
  `COMPLETO` sulla seconda riga). *Solo per me* resta quella di prima.

Modalità di aggiornamento (*Progetto › Impostazioni dei progetti…*):
- *Chiedi sempre* (predefinita): anteprima e conferma;
- *Automatico con annullamento*: salva subito e mostra «Progetto aggiornato» con *Annulla*.

### «Salva nel progetto…» e «crea progetto…» scritti nella chat

Nella chat principale (web integrata e motore API; non gli agenti nel terminale, che hanno già i loro comandi) una
frase come «ok abbiamo finito, salva quello che abbiamo fatto nel progetto test» è una richiesta per Helpix, non per
l'IA (`project.parse_save_command` e `match_project`):
- è una richiesta se il messaggio è corto (≤ 300 caratteri), contiene un verbo come *salva/salvalo/aggiorna/save/
  update* seguito da *progetto/project*, la parola prima di *progetto* è del tipo *nel/il/sul/to/the/questo* e non
  comincia come una domanda (*come…*, *perché…*, *how…*): «come salvo un file nel progetto django?» va all'IA;
- il nome è quello che segue *progetto*: si prova la frase intera, poi una parola in meno alla volta («test con le
  ultime modifiche» → *Test*), prima come nome esatto (maiuscole e accenti non contano, anche lo slug), poi come
  inizio di un solo nome; senza nome (o *attivo/questo/current*) vale il progetto aperto;
- trovato il progetto, se non è quello aperto Helpix lo apre **nella stessa chat** (niente task nuovo: si salva la
  conversazione fatta finora) e procede come *Salva progetto*, con anteprima secondo la modalità scelta;
- progetto non trovato: finestra *Progetto non trovato* con il nome proposto (correggibile: «inesistente con le
  modifiche» → *Inesistente*) e *Crea e salva la conversazione · Crea · Invia all'IA · Annulla*. Con *Annulla* il
  messaggio resta nella casella.

«Crea progetto X» (`project.parse_create_command`): *crea/creami/create/make* seguito al massimo da un articolo o
*nuovo/new* e da *progetto/project*, oppure un messaggio che comincia con *nuovo progetto/new project*. Il nome è
quello che segue, fino a *e/dentro/in/con/…* o alla punteggiatura («crea progetto tommaso e salvalo» → *Tommaso*;
tra virgolette resta com'è scritto). Helpix non crea mai da solo: apre sempre la finestra *Nuovo progetto*, con il
nome correggibile e
- *Crea e salva la conversazione* (in evidenza se la frase contiene *salva/salvalo/save*): crea il progetto, lo apre
  nella stessa chat e chiede subito l'aggiornamento con l'anteprima; non c'è nel motore API senza messaggi;
- *Crea*: crea il progetto e lo apre nella stessa chat, vuoto;
- *Invia all'IA*: era una richiesta per l'IA («crea un progetto Django con login»), il messaggio parte così com'è;
- se esiste già un progetto con quel nome (maiuscole e accenti non contano) i pulsanti diventano *Apri «X»* o
  *Salva in «X»*: niente doppioni.
«Creami un file nel progetto X» o «come creo un progetto…?» non passano di qui.

Chat web: uno script nel mondo isolato della pagina (la pagina non lo vede), attivo solo con progetti e opzione
accesi, guarda il messaggio solo al momento dell'invio fatto dall'utente (Invio o pulsante, eventi veri: gli invii di
Helpix passano) e solo se contiene sia *salva/aggiorna/save/update/crea/create/nuovo/new* sia *progetto/project*. In
quel caso trattiene
l'invio e passa il testo a Helpix con una riga della console con un prefisso casuale, che la pagina non può imitare;
se non è una richiesta per Helpix, Helpix lo invia come sempre. Gli altri messaggi non vengono letti. Opzione:
*Impostazioni dei progetti › Capisci «salva nel progetto…» e «crea progetto…» scritti nella chat* (accesa di default).

### Ripescare una nota: HELPIX-NOTA

Nel testo iniziale l'IA trova questa regola: se le serve una nota, scrive su una riga sola
`HELPIX-NOTA: titolo`. L'utente copia la riga (come un comando) e compare la barra *«L'IA chiede la nota
"…"» — Incolla nella chat / Ignora*. Nel motore API Helpix lo vede nella risposta e chiede conferma prima di
inviarla. Niente letture automatiche della pagina, niente ricerche che decidono da sole.

Gli agenti leggono da soli, con due comandi che parlano con Helpix aperto (stesso canale locale della finestra
rapida, accessibile solo all'utente):

```
helpix vault cat "titolo della nota"     # testo della nota (anche PROJECT.md, INDEX.md o file/…)
helpix vault search "parole"             # righe che contengono le parole, con il nome della nota
```

Con il vault bloccato rispondono «vault bloccato». Il testo in chiaro non viene scritto su disco. Su Windows
`Helpix.exe` è un programma a finestre (niente console): le istruzioni per l'agente usano `--out HELPIX-NOTA.md`
e `| Out-Null`, così PowerShell aspetta la fine e l'agente legge il file. I task della finestra rapida non
ricevono il contesto del progetto.

### Salvataggio automatico e promemoria

- **Bozza della sessione**, ogni 10 minuti (5, 10, 15 o spento): Helpix scrive `sessioni/<task>.md` con quello
  che è passato da lui (comandi e output, diagnosi, riepiloghi, note). Nessuna IA, zero token, niente messaggi.
- **Promemoria** «Salvare nel progetto?» nei momenti naturali, solo se ci sono novità dall'ultimo salvataggio:
  cambio di progetto, nuovo task, passaggio a un'altra IA, chiusura di Helpix. Disattivabile.
- **Versioni**: le ultime 20 di `PROJECT.md`, con *Ripristina* dal pannello Vault.

### Il pannello Vault

Finestra separata (dal selettore *Progetto › Apri il vault…*) in tre colonne:
- **sinistra**: nome del vault, ricerca, albero di progetti e note (PROJECT.md, INDEX.md, note, file, sessioni,
  versioni), scheda del lucchetto con *Blocca*;
- **centro**: percorso, titolo, *Leggi/Modifica/Grafo*, *Riprendi con…* (l'assistente attivo), *Incolla nella chat*,
  misuratore dei token di PROJECT.md; nota formattata con le decisioni «in vigore» e «Solo per me» evidenziata
  («mai inviata all'IA»); in modifica *Salva modifiche* / *Annulla le modifiche*; per le versioni *Ripristina*;
- **destra**: cosa va all'IA nella prossima chat (con il totale), «Citata da», note recenti (*nel contesto* /
  *archivio*). Se la finestra è stretta (meno di ~1120 px) questa colonna si nasconde da sola e torna allargandola.

È una finestra indipendente con la stessa barra del titolo di Helpix (bordi arrotondati, pulsanti
riduci/ingrandisci/chiudi): non resta sopra alle altre, si porta in primo piano Helpix con un clic e si chiude da
sola quando esci da Helpix. All'apertura si adatta allo schermo.

In alto una striscia *Beta* con *Esporta in chiaro*, *Importa…* e *Guida*; *Segnala un problema* è nell'ingranaggio delle
impostazioni.

### Grafo: l'albero del progetto

Terzo pulsante accanto a *Leggi/Modifica*. Mostra **cosa è fatto e cosa manca**, da sinistra a destra:
- l'**Obiettivo** (in blu);
- i **rami**: *Prossimi passi* e ogni sezione di PROJECT.md che ha caselle (`- [ ]` / `- [x]`), cioè le sezioni
  del tipo di progetto o sezioni scritte dall'utente. Ogni ramo ha la freccia ▾/▸, il conteggio «fatti/totale» e
  una barretta; un ramo con tutti i punti fatti è **verde e chiuso** («Ramo chiuso · 3/3»);
- i **punti**: ✓ verdi se fatti, gialli se aperti. Le righe rientrate sotto un punto sono un **sotto-ramo**
  (fatto quando lo sono tutti i suoi punti):

  ```markdown
  ## Funzioni
  - [ ] Vault
    - [x] Esporta in .zip
    - [ ] Grafo ad albero
  - [ ] Finestra rapida col progetto
  ```

  Nei *Prossimi passi* una riga senza casella vale come aperta. *Obiettivo, Contesto, Decisioni, Stato,
  Riferimenti* e *Solo per me* non sono rami: sono il racconto del progetto.

Per restare leggibile anche quando il progetto è lungo:
- **Si parte dall'essenziale**: i rami con punti aperti sono aperti, quelli finiti chiusi; con **Solo aperti**
  (predefinito) i punti fatti di ogni ramo o sotto-ramo si raccolgono in una riga «✓ N fatti · Mostra». **Tutti**
  li mostra sempre.
- **Un clic su un ramo** lo apre o lo chiude; per un sotto-ramo la freccia (o il doppio clic). *Apri tutto* /
  *Chiudi tutto* in alto. Helpix ricorda cosa hai aperto in ogni progetto: nelle impostazioni va solo
  un'impronta (hash) dei nomi, mai il testo, perché il file delle impostazioni è in chiaro anche con il vault
  cifrato.
- **Un clic su un punto** apre a destra la **scheda semplice**: percorso, stato, l'ultima nota che lo cita, e
  *Vista dettagliata*, *Segna come fatto* / *Segna come aperto*, *Riprendi con l'IA da qui*.
- **Vista dettagliata**: i punti del sotto-ramo, le note delle sessioni che citano il punto (un clic apre la
  nota), la riga di PROJECT.md. *← Grafo* torna all'albero.
- **Segna come fatto** mette la casella in PROJECT.md (`- [ ]` → `- [x]`; una riga senza casella la riceve), senza
  IA, con una versione precedente salvata come per *Modifica*.
- **Riprendi con l'IA da qui**: chat nuova con il contesto del progetto e la riga «Ripartiamo da questo punto: «…»
  (ramo …)»; nella chat web è in fondo al contesto incollato, con API e agenti è pronta nella casella del messaggio.
- Ctrl + rotella ingrandisce, si trascina lo sfondo per spostarsi.

L'IA tiene aggiornate le caselle: la richiesta di aggiornamento dice di scrivere le cose da fare con la casella e di
segnarle fatte con `~ Sezione: [ ] cosa => [x] cosa` invece di toglierle (il rientro di un sotto-ramo resta). Tutto
viene da PROJECT.md e dalle note (`project.project_tree`, `Project.notes_mentioning`): niente IA, niente token in più.

L'albero si apre e si chiude con un clic (freccia ▸/▾ disegnata da Helpix). Il pulsante «⋯» e il tasto destro
danno *Rinomina il progetto* (cambia il «# titolo», la cartella resta), *Elimina la nota/il file/la bozza* ed
*Elimina il progetto*.

### Cestino

Eliminare non cancella subito: progetti e note vanno in `.cestino/<nome>-<data>/` dentro il vault (cifrati anche
loro, se il vault è cifrato), con gli stessi percorsi. Copia prima, verifica, poi toglie gli originali. Una nota
porta con sé la sua riga dell'indice, che torna al ripristino. *Ripristina* rifiuta se nel frattempo è stato creato
qualcosa con lo stesso nome; *Elimina definitivamente* e *Svuota il cestino* chiedono conferma. Un progetto
eliminato mentre è aperto si chiude.

### Guida a nuvolette

Come il giro di Helpix, con le stesse nuvolette:
- **progetti** (finestra principale): parte da solo la prima volta che si attiva la funzione; si rifà da
  *Progetto › Guida ai progetti* (anche in *Impostazioni › Funzioni sperimentali*);
- **pannello Vault**: parte la prima volta che si apre il pannello; si rifà dal pulsante *Guida*.
I passi su pulsanti non visibili (per esempio il misuratore, che c'è solo su PROJECT.md) si saltano.

## Cifratura (facoltativa)

Fatta da Helpix, senza filesystem montati né driver: funziona uguale su Linux, Windows e (in futuro) macOS.

### Chiavi e slot

- Alla creazione Helpix genera una **chiave master** casuale (256 bit). Da questa, con HKDF-SHA256, ricava la
  chiave dei dati e quella dei nomi dei file.
- La chiave master è chiusa (AES-256-GCM) in più **slot**, come in LUKS:
  - **password** del vault (obbligatoria);
  - **codici usa e getta**: 8, uno slot ciascuno (obbligatori);
  - **file di recupero** (facoltativo, spento di default; si crea o si revoca anche dopo);
  - **portachiavi di sistema** (facoltativo): chiave casuale nel portachiavi, sblocco con polkit su Linux o
    Windows Hello.
- Password e codici diventano chiavi con **scrypt** (N = 2^17, r = 8, p = 1: 128 MiB, da 0,3 a 1 secondo). I
  parametri sono salvati nello slot, per poterli alzare in futuro.
- **Reimpostare la password** = aprire la chiave master con un codice o con il file e richiuderla con la password
  nuova. I file non vengono ricifrati.
- Un **codice usato** viene cancellato (il suo slot sparisce). Sotto i 3 rimasti Helpix propone di rigenerarli;
  rigenerare annulla tutti i vecchi. Un backup vecchio del vault contiene ancora gli slot dei codici usati: per
  questo, dopo un recupero, Helpix consiglia di rigenerare i codici.

### Password e codici

- Password: almeno 12 caratteri; conta la lunghezza, non l'obbligo di simboli. Helpix rifiuta le password comuni o
  ripetitive e mostra la robustezza stimata; il pulsante *Genera* propone 6 parole casuali. Nessuna scadenza.
- Codici: 6 parole casuali da un elenco di oltre 2200 parole italiane senza accenti, separate da trattini
  (`vela-torre-muschio-faro-cedro-lampo`, circa 67 bit). Si accettano anche maiuscole e spazi.
- Per completare la creazione bisogna riscrivere uno dei codici: così si è sicuri di averli salvati.
- File di recupero `Vault-<nome>.helpix-recovery`: chiave casuale di 256 bit. Chi ha il file apre il vault: va
  tenuto fuori dal PC e fuori dalle cartelle sincronizzate.
- Password, codici e file non vengono mai inviati né salvati nel vault; il filtro privacy li oscura.
- Persi password, codici e file, i dati sono persi: non c'è una porta di servizio.

### Formato su disco

- `helpix-vault.json` (in chiaro): formato, versione, identificativo del vault, slot (sale, parametri, nonce,
  chiave master cifrata). Nessun dato dell'utente.
- File: `dati/<HMAC del percorso>.hxv`, ciascuno `HXV1` + nonce + AES-256-GCM. Dentro, il percorso vero e il
  contenuto: i nomi non si vedono da fuori e l'elenco si ricostruisce decifrando i file (nessun indice centrale da
  perdere). Il percorso è anche nei dati autenticati: un file spostato o scambiato viene rifiutato.

### Scrittura sicura

- Ogni file viene scritto in un file temporaneo, riletto, decifrato e confrontato; solo se combacia sostituisce il
  vecchio (`os.replace`). Su Windows, se l'antivirus o un altro programma ha il file aperto, riprova per qualche
  secondo prima di dare errore.
- L'intestazione, prima di ogni modifica, viene copiata in `.backup/` (le ultime 10).
- Il blocco di Helpix (*Impostazioni › Sicurezza*, anche quello per inattività), *Progetto › Blocca il vault* e la
  chiusura di Helpix chiudono il vault: la chiave master viene tolta dalla memoria.

### Uscire dal formato

- *Esporta in chiaro* copia il vault decifrato in una cartella a scelta.
- *Esporta il progetto…* (menu *Progetto* con il progetto aperto, menu ⋯ del progetto o clic destro sul progetto
  nell'elenco del pannello) mette **un solo progetto** in un file `.zip`,
  da passare a un collega o da tenere come copia:
  - *cifrato* (scelta predefinita) con una password solo sua, diversa da quella del vault: stesso formato del vault
    cifrato (AES-256-GCM, scrypt), uno slot *password* e nient'altro (niente codici né file di recupero: se la
    password si perde, si riesporta). Nel file non c'è niente in chiaro, nemmeno il nome del progetto;
  - *in chiaro*: `progetti/<nome>/…` in Markdown, si legge anche con Obsidian.

  Contiene `PROJECT.md`, `INDEX.md`, note e file; bozze delle sessioni e versioni precedenti solo se si spunta la
  casella (le bozze contengono pezzi delle chat). C'è anche un `LEGGIMI.txt` che spiega come aprirlo. Il file si
  scrive con un nome temporaneo, si rilegge (con la password, se cifrato) e solo allora prende il nome scelto; mai
  dentro il vault.
- *Importa un progetto…* (menu *Progetto*, clic destro nell'elenco del pannello, anche nel vuoto) va dritto alla
  scelta del file `.zip`. *Importa…* (striscia *Beta* del pannello, o *Impostazioni dei progetti › Importa un vault…*)
  chiede se importare un file `.zip` o una cartella. Entrambi portano nel vault aperto
  i progetti di un progetto esportato (*Un file .zip…*: chiede la password se è cifrato; il file si legge in memoria,
  senza estrarlo sul disco; anche lo zip fatto a mano di una cartella esportata) o di un'altra cartella
  (*Una cartella…*): un'esportazione, un altro vault in chiaro, un vault cifrato (si sblocca solo per
  l'importazione, poi si richiude) o una cartella con `progetti/<nome>/PROJECT.md`. Ogni progetto entra intero (note,
  file, bozze, versioni), cifrato se il vault di destinazione è cifrato. **Non sovrascrive mai**: un progetto con lo
  stesso nome di cartella e lo stesso contenuto si salta, uno diverso entra come copia *«nome (importato)»*. Prima
  mostra cosa farà e chiede conferma; ogni file si rilegge dopo averlo scritto e, se un progetto non entra tutto, i
  suoi file già scritti si tolgono. Non si importa da questo vault né da una cartella che lo contiene. I progetti
  del vault di origine non vengono toccati; se però lo si apre con un codice usa e getta, quel codice viene
  annullato come sempre (la conferma lo dice).
- `helpix/vault_crypto.py` funziona anche da solo, senza Helpix (serve solo `cryptography`):
  `python3 vault_crypto.py decrypt <vault> <cartella>` chiede password, codice o file di recupero. Vale anche per un
  progetto esportato cifrato, dopo averlo estratto dallo `.zip`.

### Passare da chiaro a cifrato

*Cifra il vault* crea l'intestazione, cifra ogni file, verifica di poterli decifrare tutti e solo allora cancella
le copie in chiaro. Su SSD e dischi con copie automatiche la cancellazione non garantisce che non restino tracce:
Helpix lo dice e consiglia la cifratura del disco (LUKS, BitLocker) per la protezione a PC spento.

## Beta

- Interruttore in *Impostazioni › Funzioni sperimentali*, spento di default.
- Banner nel pannello Vault: *«Funzione in beta: tieni una copia dei dati importanti»*, con *Esporta in chiaro*
  (*Segnala un problema* sta nell'ingranaggio delle impostazioni). Alla creazione di un vault cifrato, avviso più forte.
- Il formato ha un numero di versione dal primo giorno: i vault creati in beta si apriranno con le versioni
  successive.

Per togliere la beta:
- test automatici (cifra/decifra, file e intestazione corrotti, scrittura interrotta, processo terminato a metà,
  recupero con codice e con file, rigenerazione e revoca) verdi su Linux e Windows;
- prove su Windows con l'antivirus attivo e su almeno due distribuzioni;
- alcune settimane di uso reale senza perdite di dati;
- una rilettura esterna del codice di cifratura.

## Limiti noti (beta)

- I task salvati (*Task salvati…*) restano dove sono oggi, non cifrati: la cifratura riguarda il vault.
- La finestra rapida non usa ancora il progetto attivo (i suoi task restano fuori dal progetto).
- Il pannello Vault non ha un editor avanzato: per modifiche lunghe si può aprire la cartella in chiaro con un
  editor esterno (vault non cifrato).
- Stima dei token approssimativa (caratteri / 4).

## Dove sta nel codice

| File | Ruolo |
|---|---|
| `helpix/vault_crypto.py` | Chiavi, slot, cifratura dei file; usabile anche da solo |
| `helpix/vault.py` | Archivio (chiaro o cifrato), progetti, note, indice, versioni, bozze, ricerca |
| `helpix/project.py` | Testo di contesto, richiesta e lettura di `HELPIX-PROJECT`, applicazione delle modifiche, `HELPIX-NOTA` |
| `helpix/passwords.py` | Robustezza della password, codici e frasi casuali (`data/parole-it.txt`) |
| `helpix/ui/vault_panel.py` | Pannello Vault (e la resa Markdown delle note) |
| `helpix/ui/vault_graph.py` | Vista Grafo, l'albero del progetto (`project.project_tree()` dà rami e punti) |
| `helpix/ui/tour.py` | Giri a nuvolette, anche quelli dei progetti e del pannello |
| `helpix/ui/vault_dialogs.py` | Nuovo progetto, salvataggio con anteprima, creazione/sblocco/recupero del vault, impostazioni |
| `helpix/ui/project_mixin.py` | Selettore, apertura, salvataggio, promemoria, bozze, barra HELPIX-NOTA, blocco, `helpix vault` |
| `helpix/ui/main_window.py` | Punti di aggancio (barra, menu, nuovo task, chiusura, blocco, canale locale) |
| `helpix/app.py` | `helpix vault cat/search/project [--out FILE]` |
