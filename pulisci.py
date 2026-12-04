#!/usr/bin/env python3
"""Pulizia in blocco delle conversazioni di Messaggi (macOS in italiano), in base al CONTENUTO.

  python3 pulisci.py elenco   mostra cosa verrebbe eliminato (non tocca niente, non serve Messaggi)
  python3 pulisci.py una      elimina UNA sola conversazione
  python3 pulisci.py tutte    elimina tutte quelle in elenco

L'archivio chat.db viene solo LETTO: le cancellazioni le fa l'app Messaggi, dal suo menu.
Idea ripresa da github.com/junhey/imessage-spam-cleanup (MIT).
"""
import collections, os, re, sqlite3, subprocess, sys, tempfile, time

QUI = os.path.dirname(os.path.abspath(__file__))
DB = os.environ.get("PULIZIA_DB", os.path.expanduser("~/Library/Messages/chat.db"))
GIORNI = 60  # per i mittenti di mittenti-vecchi.txt: i più recenti restano

# Messaggi da buttare anche se recenti (una espressione regolare per riga; aggiungi le tue in frasi.txt).
FRASI = [
    r"ho cercato alle( ore)? \d{1,2}[:.]\d{2} del \d{1,2}/\d{1,2}",
    r"ho chiamato il \d{1,2}/\d{1,2}(/\d+)? alle",
    r"codice (di )?(verifica|sicurezza|conferma|autenticazione)",
    r"verification code|security code|è il (tuo|suo) codice|il (tuo|suo) codice.{0,30}è|\bOTP\b",
]

def righe(nome):
    try:
        with open(os.path.join(QUI, nome), encoding="utf-8") as f:
            return [r.strip() for r in f if r.strip() and not r.startswith("#")]
    except FileNotFoundError:
        return []

def pulito(titolo):
    """Il titolo della finestra scritto come nell'archivio. La stessa regola è in APPLESCRIPT."""
    r = re.sub(r"[\s\u00a0\u200e\u200f\u202a-\u202e\u2066-\u2069]", "", titolo)
    return re.sub(r"[-().‐-–]", "", r) if r.startswith("+") else r

def da_eliminare(messaggi, mittente_vecchio, frase, adesso):
    """messaggi: lista di (testo, secondi dal 2001, scritto_da_me)."""
    if any(mio for _, _, mio in messaggi):
        return False  # se hai risposto, la conversazione resta
    if all(frase.search(t) for t, _, _ in messaggi):
        return True
    return mittente_vecchio and adesso - max(d for _, d, _ in messaggi) > GIORNI * 86400

def candidate():
    frase = re.compile("(?i)" + "|".join(FRASI + righe("frasi.txt")), re.S)
    db = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    chat = collections.defaultdict(list)
    for chi, testo, corpo, data, mio in db.execute(
            "select c.chat_identifier, m.text, m.attributedBody, m.date, m.is_from_me from message m "
            "join chat_message_join j on j.message_id = m.ROWID join chat c on c.ROWID = j.chat_id"):
        # Spesso "text" è vuoto e il testo sta dentro il blocco binario "attributedBody".
        chat[chi].append((testo or (corpo or b"").decode("utf-8", "ignore"), data / 1e9, mio))
    vecchi = set(righe("mittenti-vecchi.txt"))
    tieni = {pulito(r) for r in righe("white-list.txt")}
    adesso = time.time() - 978307200  # Messaggi conta i secondi dal 01-01-2001
    si, no = {}, set()
    for chi, messaggi in chat.items():
        if da_eliminare(messaggi, chi in vecchi, frase, adesso):
            si[pulito(chi)] = len(messaggi)
        else:
            no.add(pulito(chi))
    # Se due conversazioni hanno lo stesso titolo e una va tenuta, nel dubbio si tengono entrambe.
    return {k: n for k, n in si.items() if k not in no | tieni}

APPLESCRIPT = r'''
on pulito(t)
  set AppleScript's text item delimiters to {space, tab, character id 160, character id 8201, character id 8206, character id 8207, character id 8239, character id 8234, character id 8235, character id 8236, character id 8237, character id 8238, character id 8294, character id 8295, character id 8296, character id 8297}
  set pezzi to text items of t
  set AppleScript's text item delimiters to ""
  set r to pezzi as text
  if r starts with "+" then
    set AppleScript's text item delimiters to {"-", "(", ")", ".", character id 8208, character id 8209, character id 8210, character id 8211}
    set pezzi to text items of r
    set AppleScript's text item delimiters to ""
    set r to pezzi as text
  end if
  return r
end pulito

on run argv
  set ammessi to linefeed & (read POSIX file (item 1 of argv) as «class utf8») & linefeed
  set massimo to (item 2 of argv) as integer
  set visti to linefeed
  set tolti to 0
  set fermo to 0
  tell application "Messages" to activate
  delay 0.8
  tell application "System Events" to tell process "Messages"
    repeat 5000 times
      if not frontmost then error "Messaggi non e' in primo piano"
      set t to name of window 1
      set n to my pulito(t)
      considering case
        set ammesso to ammessi contains (linefeed & n & linefeed)
        set gia to visti contains (linefeed & n & linefeed)
      end considering
      if ammesso then
        if name of window 1 is not t then error "la conversazione e' cambiata"
        click menu item "Elimina conversazione…" of menu 1 of menu bar item "Conversazione" of menu bar 1
        repeat 60 times
          if exists sheet 1 of window 1 then exit repeat
          delay 0.05
        end repeat
        if not (exists button "Elimina" of sheet 1 of window 1) then
          key code 53
          error "il pulsante Elimina non c'e'"
        end if
        click button "Elimina" of sheet 1 of window 1
        repeat 100 times
          if name of window 1 is not t then exit repeat
          delay 0.05
        end repeat
        if name of window 1 is t then error t & " risulta ancora aperta dopo Elimina"
        set tolti to tolti + 1
        set fermo to 0
        log "eliminata " & tolti & ": " & t
        if tolti is massimo then exit repeat
      else
        if gia then
          set fermo to fermo + 1
          if fermo is 3 then exit repeat
        else
          set fermo to 0
          set visti to visti & n & linefeed
        end if
        click menu item "Vai alla conversazione successiva" of menu 1 of menu bar item "Finestra" of menu bar 1
        repeat 20 times
          if name of window 1 is not t then exit repeat
          delay 0.05
        end repeat
      end if
    end repeat
  end tell
end run
'''

def main(modo):
    trovate = candidate()
    for chi, n in sorted(trovate.items()):
        print(f"  {chi} ({n})")
    print(f"Conversazioni da eliminare: {len(trovate)}, messaggi: {sum(trovate.values())}")
    if modo == "elenco" or not trovate:
        return
    print("In Messaggi seleziona la PRIMA conversazione in cima, poi non toccare il Mac.")
    if input("Scrivi SI per continuare: ") != "SI":
        return
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".txt") as f:
        f.write("\n".join(trovate))
        f.flush()
        subprocess.run(["osascript", "-", f.name, "1" if modo == "una" else "0"], input=APPLESCRIPT, text=True)

if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else "elenco"
    if modo not in ("elenco", "una", "tutte"):
        sys.exit(__doc__)
    main(modo)
