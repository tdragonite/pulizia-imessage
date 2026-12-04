"""Prova su un archivio finto: non tocca Messaggi né i tuoi dati."""
import os, sqlite3, tempfile, time
percorso = os.path.join(tempfile.mkdtemp(), "chat.db")
os.environ["PULIZIA_DB"] = percorso
import pulisci

db = sqlite3.connect(percorso)
db.executescript("create table chat(chat_identifier text);"
                 "create table message(text text, attributedBody blob, date integer, is_from_me integer);"
                 "create table chat_message_join(chat_id integer, message_id integer);")
adesso = int((time.time() - 978307200) * 1e9)
for chi, messaggi in {"+390000000001": [("Ho chiamato il 01/12 alle ore 13:53", 0)],
                      "+390000000002": [("Ti ho cercato alle 10:05 del 3/12.", 0), ("ok", 1)],
                      "+390000000003": [("123 è il tuo codice di verifica", 0), ("ciao, come stai?", 0)],
                      "AMICO": [("ti ho cercato ieri, richiamami", 0)]}.items():
    c = db.execute("insert into chat values(?)", (chi,)).lastrowid
    for testo, mio in messaggi:
        m = db.execute("insert into message values(?,null,?,?)", (testo, adesso, mio)).lastrowid
        db.execute("insert into chat_message_join values(?,?)", (c, m))
db.commit()

assert pulisci.candidate() == {"+390000000001": 1}, pulisci.candidate()
assert pulisci.pulito("+46 72-050 67 88") == "+46720506788" and pulisci.pulito("TIM-187") == "TIM-187"
f = pulisci.re.compile("saldi")
assert pulisci.da_eliminare([("saldi!", 0, 0)], False, f, 0)
assert pulisci.da_eliminare([("promo", 0, 0)], True, f, 61 * 86400)
assert not pulisci.da_eliminare([("promo", 0, 0)], True, f, 59 * 86400)
print("Tutto ok")
