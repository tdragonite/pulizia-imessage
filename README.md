# pulizia-imessage: pulizia SMS e iMessage in blocco (macOS)

Cancellare a mano centinaia di «Ho chiamato…», codici scaduti e pubblicità è eterno. Questo script li trova **dal contenuto** e li elimina comandando l'app Messaggi.

## Come funziona
- Legge `~/Library/Messages/chat.db` in **sola lettura**.
- Elimina **conversazioni intere**, e solo se **tutti** i messaggi rientrano nelle regole. Se hai risposto, restano.
- La cancellazione la fa Messaggi dal suo menu: le conversazioni finiscono in **Eliminati di recente**.
- Con **Messaggi su iCloud** spariscono anche da iPhone e iPad.

## Requisiti
- macOS con Messaggi **in italiano** (per altre lingue vanno cambiati i nomi dei menu nello script).
- Python 3.
- Per il Terminale: **Accesso completo al disco** e, in Privacy e sicurezza, **Accessibilità** (su macOS 27 si chiama «Controllo del dispositivo ed accesso ai dati»). A lavoro finito, spegnili.

## Uso
```sh
python3 prova.py            # controllo su un archivio finto
python3 pulisci.py elenco   # cosa verrebbe eliminato
python3 pulisci.py una      # una sola, per verificare
python3 pulisci.py tutte
```
Prima di `una` e `tutte` seleziona la **prima conversazione in cima**. Per fermarlo basta cliccare su un'altra app; rilanciandolo riprende.

## Regole
- `frasi.txt`: altre espressioni regolari, valide anche se recenti.
- `mittenti-vecchi.txt`: pubblicità e transazioni. La conversazione viene eliminata solo se non arriva niente da più di 60 giorni.
- `white-list.txt`: da non toccare mai.

Non pubblicare le tue liste: contengono numeri e abitudini.

## Limiti
- Le conversazioni che Messaggi mostra col **nome di un contatto** vengono saltate.
- Le conversazioni miste restano intere: non si cancellano singoli messaggi.
- Usato su un solo Mac (macOS 27, in italiano). Questa versione ripulita è verificata su un archivio finto, non ancora su cancellazioni vere. Nessuna garanzia: guarda `elenco` e prova con `una`.

## Crediti
Idea del giro tramite titolo della finestra e menu: [junhey/imessage-spam-cleanup](https://github.com/junhey/imessage-spam-cleanup) (MIT).
