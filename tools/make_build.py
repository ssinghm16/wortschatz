"""Writes content/build.json: the sentence kit (starters + ideas + endings) and the bank of openers and closers.
Every starter knows which form of an idea it needs, so every combination is a correct sentence."""
import json, os
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'content', 'build.json')

# id | groups (m I do, t together, f a favour I ask for, p may I / is it possible) | level | rest | infinitive | with zu | ich form | split part | haben/sein | participle | wrong participle | en base | en -ing | en past
IDEAS = """
kaffee|mt|A1|einen Kaffee|trinken|zu trinken|trinke||habe|getrunken|getrinkt|have a coffee|having a coffee|had a coffee
deutsch|mt|A1|Deutsch|lernen|zu lernen|lerne||habe|gelernt|gelernen|study German|studying German|studied German
arbeiten|m|A1||arbeiten|zu arbeiten|arbeite||habe|gearbeitet|gearbeiten|work|working|worked
hause|mt|A1|zu Hause|bleiben|zu bleiben|bleibe||bin|geblieben|gebleibt|stay at home|staying at home|stayed at home
nachhause|mtp|A1|nach Hause|gehen|zu gehen|gehe||bin|gegangen|gegeht|go home|going home|went home
essen|mtp|A1|etwas|essen|zu essen|esse||habe|gegessen|geesst|eat something|eating something|ate something
kochen|mt|A1|etwas Leckeres|kochen|zu kochen|koche||habe|gekocht|gekochen|cook something nice|cooking something nice|cooked something nice
film|mt|A1|einen Film|schauen|zu schauen|schaue||habe|geschaut|geschauen|watch a film|watching a film|watched a film
fussball|mt|A1|Fußball|spielen|zu spielen|spiele||habe|gespielt|gespielen|play football|playing football|played football
pause|mtp|A1|eine Pause|machen|zu machen|mache||habe|gemacht|gemachen|take a break|taking a break|took a break
sport|m|A1|Sport|machen|zu machen|mache||habe|gemacht|gemachen|do some sport|doing some sport|did some sport
einkaufen|m|A1||einkaufen|einzukaufen|kaufe|ein|habe|eingekauft|geeinkauft|go shopping|going shopping|went shopping
familie|m|A1|meine Familie|anrufen|anzurufen|rufe|an|habe|angerufen|geanruft|call my family|calling my family|called my family
frueh|m|A1|früh|aufstehen|aufzustehen|stehe|auf|bin|aufgestanden|geaufsteht|get up early|getting up early|got up early
freunde|m|A1|Freunde|treffen|zu treffen|treffe||habe|getroffen|getrefft|meet friends|meeting friends|met friends
berlin|mt|A1|nach Berlin|fahren|zu fahren|fahre||bin|gefahren|gefahrt|go to Berlin|going to Berlin|went to Berlin
spazieren|mt|A1||spazieren gehen|spazieren zu gehen|gehe|spazieren|bin|spazieren gegangen|spazieren gegeht|go for a walk|going for a walk|went for a walk
mail|m|A1|eine Mail|schreiben|zu schreiben|schreibe||habe|geschrieben|geschreibt|write an email|writing an email|wrote an email
kollegen|m|A2|meinen Kollegen|fragen|zu fragen|frage||habe|gefragt|gefragen|ask my colleague|asking my colleague|asked my colleague
wohnung|m|A2|die Wohnung|aufräumen|aufzuräumen|räume|auf|habe|aufgeräumt|geaufräumt|tidy the flat|tidying the flat|tidied the flat
termin|mp|A2|einen Termin|machen|zu machen|mache||habe|gemacht|gemachen|make an appointment|making an appointment|made an appointment
geschenk|mt|A1|ein Geschenk|kaufen|zu kaufen|kaufe||habe|gekauft|gekaufen|buy a present|buying a present|bought a present
ausruhen|m|A2|mich|ausruhen|auszuruhen|ruhe|aus|habe|ausgeruht|geausruht|get some rest|getting some rest|got some rest
projekt|m|A2|an einem Projekt|arbeiten|zu arbeiten|arbeite||habe|gearbeitet|gearbeiten|work on a project|working on a project|worked on a project
zeichnung|m|A2|die Zeichnung|ändern|zu ändern|ändere||habe|geändert|geändern|change the drawing|changing the drawing|changed the drawing
maschine|mf|A2|die Maschine|prüfen|zu prüfen|prüfe||habe|geprüft|geprüfen|check the machine|checking the machine|checked the machine
markt|mt|A2|auf den Weihnachtsmarkt|gehen|zu gehen|gehe||bin|gegangen|gegeht|go to the Christmas market|going to the Christmas market|went to the Christmas market
karte|p|A1|mit Karte|zahlen|zu zahlen|zahle||habe|gezahlt|gezahlen|pay by card|paying by card|paid by card
parken|p|A1||parken|zu parken|parke||habe|geparkt|geparken|park|parking|parked
fenster|pf|A1|das Fenster|zumachen|zuzumachen|mache|zu|habe|zugemacht|gezumacht|close the window|closing the window|closed the window
toilette|p|A1|kurz auf die Toilette|gehen|zu gehen|gehe||bin|gegangen|gegeht|go to the toilet|going to the toilet|went to the toilet
frage|p|A1|etwas|fragen|zu fragen|frage||habe|gefragt|gefragen|ask something|asking something|asked something
helfen|f|A1|mir|helfen|zu helfen|helfe||habe|geholfen|gehelft|help me|helping me|helped me
langsamer|f|A1|etwas langsamer|sprechen|zu sprechen|spreche||habe|gesprochen|gesprecht|speak a bit more slowly|speaking more slowly|spoke more slowly
erklaeren|f|A2|mir das noch mal|erklären|zu erklären|erkläre||habe|erklärt|geerklärt|explain that to me again|explaining that again|explained that again
zeigen|f|A1|mir das kurz|zeigen|zu zeigen|zeige||habe|gezeigt|gezeigen|show me that quickly|showing me that|showed me that
warten|f|A1|einen Moment|warten|zu warten|warte||habe|gewartet|gewarten|wait a moment|waiting a moment|waited a moment
datei|f|A2|mir die Datei|schicken|zu schicken|schicke||habe|geschickt|geschicken|send me the file|sending me the file|sent me the file
salz|f|A1|mir das Salz|geben|zu geben|gebe||habe|gegeben|gegebt|pass me the salt|passing me the salt|passed me the salt
speichern|m|A1|die Datei|speichern|zu speichern|speichere||habe|gespeichert|gespeichern|save the file|saving the file|saved the file
chef|m|A1|meinen Chef|fragen|zu fragen|frage||habe|gefragt|gefragen|ask my manager|asking my manager|asked my manager
drucken|m|A1|die Zeichnung|ausdrucken|auszudrucken|drucke|aus|habe|ausgedruckt|geausdruckt|print the drawing|printing the drawing|printed the drawing
messen|m|A1|das Teil|messen|zu messen|messe||habe|gemessen|gemesst|measure the part|measuring the part|measured the part
pumpe|m|A1|die Pumpe|testen|zu testen|teste||habe|getestet|getesten|test the pump|testing the pump|tested the pump
teile|m|A2|neue Teile|bestellen|zu bestellen|bestelle||habe|bestellt|gebestellt|order new parts|ordering new parts|ordered new parts
baugruppe|m|A2|die Baugruppe|öffnen|zu öffnen|öffne||habe|geöffnet|geöffnen|open the assembly|opening the assembly|opened the assembly
stueckliste|m|A2|die Stückliste|prüfen|zu prüfen|prüfe||habe|geprüft|geprüfen|check the parts list|checking the parts list|checked the parts list
durchfluss|m|A2|den Durchfluss|berechnen|zu berechnen|berechne||habe|berechnet|geberechnet|calculate the flow rate|calculating the flow rate|calculated the flow rate
bohrung|m|A2|eine Bohrung|einfügen|einzufügen|füge|ein|habe|eingefügt|geeinfügt|add a hole|adding a hole|added a hole
simulation|m|A2|eine Simulation|starten|zu starten|starte||habe|gestartet|gestarten|start a simulation|starting a simulation|started a simulation
problem|mt|A2|das Problem|lösen|zu lösen|löse||habe|gelöst|gelösen|solve the problem|solving the problem|solved the problem
zusammen|t|A2|das zusammen|anschauen|anzuschauen|schaue|an|habe|angeschaut|geanschaut|look at it together|looking at it together|looked at it together
mittag|t|A1|zusammen Mittag|essen|zu essen|esse||habe|gegessen|geesst|have lunch together|having lunch together|had lunch together
masse|f|A2|mir die Maße|geben|zu geben|gebe||habe|gegeben|gegebt|give me the dimensions|giving me the dimensions|gave me the dimensions
grund|f|A2|mir den Grund|erklären|zu erklären|erkläre||habe|erklärt|geerklärt|explain the reason to me|explaining the reason to me|explained the reason to me
ansehen|f|A2|die Zeichnung kurz|ansehen|anzusehen|sehe|an|habe|angesehen|geansehen|have a quick look at the drawing|having a quick look at the drawing|had a quick look at the drawing
modell|f|A2|mir das im Modell|zeigen|zu zeigen|zeige||habe|gezeigt|gezeigen|show me that in the model|showing me that in the model|showed me that in the model
toleranz|f|A2|die Toleranz|prüfen|zu prüfen|prüfe||habe|geprüft|geprüfen|check the tolerance|checking the tolerance|checked the tolerance
foto|p|A1|ein Foto|machen|zu machen|mache||habe|gemacht|gemachen|take a photo|taking a photo|took a photo
pizza|mt|A1|eine Pizza|essen|zu essen|esse||habe|gegessen|geesst|have a pizza|having a pizza|had a pizza
kino|mt|A1|ins Kino|gehen|zu gehen|gehe||bin|gegangen|gegeht|go to the cinema|going to the cinema|went to the cinema
musik|mt|A1|Musik|hören|zu hören|höre||habe|gehört|gehören|listen to music|listening to music|listened to music
"""

# id | shape | group | level | who (a anyone, f du, s Sie) | German (the verb in *stars*) | before the end (only shape x: the last verb) | mark | English | endings it can take | ideas that make no sense with it
# shapes: i infinitive at the end, z ", ... zu ...", v verb second then ich, k main clause after a comma, p Perfekt, x weil/dass/wenn/ob + infinitive + last verb, e wenn ich ... verb last
# where each idea belongs: o office, f with friends or private; t = technical (hidden for people in another job)
WHERE = {'o': 'kaffee deutsch arbeiten nachhause essen pause mail kollegen termin projekt zeichnung! maschine! fenster toilette frage helfen langsamer erklaeren zeigen warten datei speichern chef drucken! messen! pumpe! teile! baugruppe! stueckliste! durchfluss! bohrung! simulation! problem zusammen mittag masse! grund ansehen! modell! toleranz! foto parken',
         'f': 'kaffee deutsch hause nachhause essen kochen film fussball pause sport einkaufen familie frueh freunde berlin spazieren wohnung geschenk ausruhen markt karte parken fenster toilette frage helfen langsamer zeigen warten salz foto pizza kino musik'}

# a thing or a problem: id | where | level | who or what | verb | rest | last word | English | the same as an English question | word for word: who, verb, rest, last | colour of the rest | starts that make no sense with it
FACTS = """
niedrig|o!|A2|der Durchfluss|ist|zu niedrig||the flow rate is too low|is the flow rate too low|the flow rate|is|too low|||schade
druck|o!|A2|der Druck|ist|zu hoch||the pressure is too high|is the pressure too high|the pressure|is|too high|||schade
laeuft|o!|A1|die Pumpe|läuft|nicht||the pump isn't running|isn't the pump running|the pump|runs|not|||obdu,obsie,schade
undicht|o!|A2|die Pumpe|ist|undicht||the pump is leaking|is the pump leaking|the pump|is|leaky|||schade
dick|o!|A1|das Teil|ist|so dick||the part is so thick|is the part so thick|the part|is|so thick|||glaubec,obdu,obsie,vielc,seitwann,chefsagt,leiderc,schade
klein|o!|A2|die Toleranz|ist|so klein||the tolerance is so small|is the tolerance so small|the tolerance|is|so small|||glaubec,obdu,obsie,vielc,seitwann,chefsagt,leiderc,schade
mass|o!|A2|das Maß|stimmt|nicht||the dimension is wrong|is the dimension wrong|the dimension|is right|not|||seitwann,obdu,obsie,schade
edelstahl|o!|A2|wir|nehmen|hier Edelstahl||we use stainless steel here|do we use stainless steel here|we|take|stainless steel here||a|leiderc,schade,vielc
aendern|o!|A2|wir|müssen|das Teil|ändern|we have to change the part|do we have to change the part|we|must|the part|change|a|seitwann,schade
schraube|o!|A1|die Schraube|passt|nicht||the screw doesn't fit|doesn't the screw fit|the screw|fits|not|||seitwann,obdu,obsie,schade
fehler|o|A1|die Datei|hat|einen Fehler||the file has an error|does the file have an error|the file|has|an error||a|schade
teuer|o!|A2|das Material|ist|so teuer||the material is so expensive|is the material so expensive|the material|is|so expensive|||glaubec,obdu,obsie,vielc,chefsagt,leiderc,schade
fertig|o|A1|die Zeichnung|ist|noch nicht fertig||the drawing isn't ready yet|isn't the drawing ready yet|the drawing|is|not ready yet|||seitwann,deshalbc,obdu,obsie
kunde|o|A2|der Kunde|braucht|das Teil morgen||the customer needs the part tomorrow|does the customer need the part tomorrow|the customer|needs|the part tomorrow||a|seitwann,leiderc,schade
dauert|o|A2|die Besprechung|dauert|so lange||the meeting takes so long|does the meeting take so long|the meeting|lasts|so long|||glaubec,obdu,obsie,vielc,seitwann,chefsagt,leiderc,schade
alex|f|A1|Alex|kommt|heute nicht||Alex isn't coming today|isn't Alex coming today|Alex|comes|not today|||seitwann,obdu,obsie
zug|f|A1|der Zug|kommt|nicht||the train isn't coming|isn't the train coming|the train|comes|not|||seitwann,obdu,obsie,schade
essenteuer|f|A1|das Essen|ist|hier so teuer||the food is so expensive here|is the food so expensive here|the food|is|here so expensive|||glaubec,obdu,obsie,vielc,chefsagt,leiderc,seitwann
schmeckt|f|A1|der Kaffee|schmeckt|heute so gut||the coffee tastes so good today|does the coffee taste so good today|the coffee|tastes|so good today|||glaubec,obdu,obsie,vielc,seitwann,leiderc,schade,problem,chefsagt,warumsie,warumdu
laden|f|A2|der Laden|hat|heute zu||the shop is closed today|is the shop closed today|the shop|has|closed today|||seitwann
regnet|f|A1|es|regnet|schon wieder||it's raining again|is it raining again|it|rains|already again|||seitwann,chefsagt,deshalbc,warumsie,warumdu
wartenwir|f|A2|wir|müssen|so lange|warten|we have to wait so long|do we have to wait so long|we|must|so long|wait||glaubec,obdu,obsie,vielc,chefsagt,leiderc,schade,seitwann
morgen|f|A2|wir|können|morgen nicht|kommen|we can't come tomorrow|can't we come tomorrow|we|can|not tomorrow|come||seitwann,obdu,obsie
"""

# "Seit wann" asks how long: German Praesens, English "has been"
HOW = {'niedrig': 'has the flow rate been too low', 'druck': 'has the pressure been too high', 'laeuft': 'has the pump not been running', 'undicht': 'has the pump been leaking', 'edelstahl': 'have we been using stainless steel here',
       'fehler': 'has the file had an error', 'teuer': 'has the material been so expensive'}

START = """
moechte|i|m|A1|a|Ich *möchte*||.|I'd like to {b}|geht,kurz,spaeter,so|speichern,baugruppe,drucken
muss|i|m|A1|a|Ich *muss* noch||.|I still have to {b}|kurz,okay,unddu|ausruhen,frueh,pizza,kino,musik
heutemuss|i|m|A1|a|Heute *muss* ich||.|I have to {b} today|kurz,unddu|kaffee,markt,speichern,baugruppe
morgenwill|i|m|A1|a|Morgen *will* ich||.|Tomorrow I want to {b}|unddu,geht,so|speichern,baugruppe
wollenwir|i|t|A1|f|*Wollen* wir||?|Shall we {b}|so,kurz|
lassuns|i|t|A2|f|*Lass* uns||.|Let's {b}|okay,kurz,so|
wirkoennen|i|t|A1|a|Wir *können*||.|We can {b}|oder,so,willst,spaeter|
kannich|i|p|A1|a|*Kann* ich hier||?|Can I {b} here|kurz|nachhause
darfich|i|p|A1|a|*Darf* ich||?|May I {b}|kurz|parken,termin
sollich|i|m|A1|a|*Soll* ich||?|Should I {b}||deutsch,arbeiten,film,fussball,freunde,kino,pizza,musik,essen,sport,kaffee,frueh,projekt
kannstdu|i|f|A1|f|*Kannst* du||?|Can you {b}|bitte,zeit|
koenntensie|i|f|A2|s|*Könnten* Sie||?|Could you {b}|bitte,zeits|
gern|i|m|A2|a|Ich *würde* gern||.|I'd like to {b}|geht,spaeter,ehrlich|arbeiten,ausruhen,speichern,baugruppe,chef
wollte|i|m|A2|a|Eigentlich *wollte* ich||.|I actually wanted to {b}|unddu,ehrlich|speichern,baugruppe
heute|v|m|A1|a|Heute||.|Today I'm {i}|unddu,glaub,so|essen,speichern,baugruppe
wochenende|v|m|A1|a|Am Wochenende||.|At the weekend I'm {i}|unddu,glaub,so|essen,nachhause,speichern,drucken,messen,pumpe,baugruppe,stueckliste,durchfluss,bohrung,simulation,problem,chef,teile
danach|v|m|A1|a|Danach||.|After that I'll {b}|unddu,glaub|frueh
jedentag|v|m|A1|a|Jeden Tag||.|I {b} every day|unddu|geschenk,markt,berlin,termin,zeichnung,wohnung,hause,essen,nachhause,drucken,messen,baugruppe,durchfluss,bohrung,simulation,problem,teile,stueckliste,kino,pizza,chef,speichern
vielleicht|v|m|A1|a|Vielleicht||.|Maybe I'll {b}|unddu,so,kurz|speichern,baugruppe,problem
normal|v|m|A2|a|Normalerweise||.|I normally {b}|unddu|geschenk,markt,berlin,termin,zeichnung,essen,speichern,drucken,messen,pumpe,baugruppe,durchfluss,bohrung,simulation,problem,teile,chef,pizza,kino,musik
deshalb|v|m|A2|a|Deshalb||.|That's why I'm {i}||
glaube|k|m|A1|a|Ich *glaube*,||.|I think I'll {b}|unddu,spaeter|arbeiten,projekt,speichern,baugruppe,problem
gestern|p|m|A1|a|Gestern||.|Yesterday I {p}|unddu|essen
morgens|p|m|A1|a|Heute Morgen||.|This morning I {p}|unddu|markt,film,kino,pizza
wochenendep|p|m|A1|a|Am Wochenende||.|At the weekend I {p}|unddu|essen,nachhause,speichern,drucken,messen,pumpe,baugruppe,stueckliste,durchfluss,bohrung,simulation,problem,chef,teile
letztewoche|p|m|A2|a|Letzte Woche||.|Last week I {p}|unddu|frueh,essen,nachhause,speichern,drucken,baugruppe,musik
keinezeit|z|m|A2|a|Ich *habe* keine Zeit,||.|I don't have time to {n}||frueh,hause,speichern,baugruppe
hastdulust|z|t|A2|f|*Hast* du Lust,||?|Do you feel like {i}|so,kurz|problem,zusammen
vor|z|m|A2|a|Ich *habe* vor,||.|I'm planning to {b}|unddu|kaffee,essen,speichern,baugruppe,drucken,musik,pizza
vergessen|z|m|A2|a|Ich *habe* vergessen,||.|I forgot to {b}||projekt,freunde,kochen,hause,nachhause,frueh,film,fussball,berlin,ausruhen,spazieren,deutsch,arbeiten,sport,markt,simulation,problem,pizza,kino,musik,baugruppe
weil|x|m|A2|a|Ich *kann* nicht kommen, weil ich|muss|.|I can't come because I have to {b}||kaffee,film,fussball,essen,markt,pause,geschenk,spazieren,freunde,pizza,kino,musik,speichern,baugruppe,drucken,chef,bohrung
dass|x|m|A2|a|Ich *glaube*, dass ich|muss|.|I think that I have to {b}||kaffee,film,pause,pizza,kino,musik
bescheid|x|t|A2|f|*Sag* mir Bescheid, wenn du|willst|.|Let me know if you want to {b}|okay|problem,zusammen,mittag
obsoll|x|m|A2|a|Ich *weiß* nicht, ob ich|soll|.|I don't know whether I should {b}||
wissensie|x|p|A2|s|*Wissen* Sie, ob man hier|kann|?|Do you know if you can {b} here||nachhause,toilette,frage,essen
warum|w|c|A1|a|Warum||?|Why {q}||
seitwann|w|c|A2|a|Seit wann||?|How long {h}||
vielc|w|c|A1|a|Vielleicht||.|Maybe {c}||
leiderc|w|c|A1|a|Leider||.|Unfortunately {c}||
deshalbc|w|c|A2|a|Deshalb||.|That's why {c}||
glaubec|k|c|A1|a|Ich *glaube*,||.|I think {c}||
problem|d|c|A2|a|Das Problem *ist*, dass||.|The problem is that {c}||
warumsie|d|c|A2|s|*Können* Sie mir erklären, warum||?|Can you explain to me why {c}||
warumdu|d|c|A2|f|*Kannst* du mir erklären, warum||?|Can you explain to me why {c}||
verstehe|d|c|A2|a|Ich *verstehe* nicht, warum||.|I don't understand why {c}||
obsie|d|c|A2|s|*Wissen* Sie, ob||?|Do you know if {c}||
obdu|d|c|A2|f|*Weißt* du, ob||?|Do you know if {c}||
chefsagt|d|c|A2|a|Mein Chef *sagt*, dass||.|My manager says that {c}||
schade|d|c|A2|a|Schade, dass||.|It's a pity that {c}||
schreibe|e|m|A2|f|Ich *schreibe* dir, wenn ich||.|I'll text you when I {b}|okay|mail,deutsch,kaffee,film,essen,pause,sport,projekt,zeichnung,maschine,ausruhen,termin,arbeiten,kochen,fussball,kollegen,hause,speichern,drucken,messen,pumpe,baugruppe,stueckliste,durchfluss,bohrung,simulation,chef,pizza,kino,musik,problem
"""

# id | German | English | mark it needs ('' = keep the mark)
ENDS = """
unddu|, und du|, what about you|?|speichern,baugruppe,problem
oder|, oder|, right|?
okay|, okay|, okay|?
glaub|, glaube ich|, I think|
geht|, wenn das geht|, if that's possible||chef,problem
bitte|, bitte|, please|
zeit|, wenn du Zeit hast|, if you have time||salz,langsamer,warten,fenster,masse
zeits|, wenn Sie Zeit haben|, if you have time||salz,langsamer,warten,fenster,masse
willst|, wenn du willst|, if you like|
kurz|, aber nur kurz|, but only for a bit||+kaffee,deutsch,arbeiten,essen,pause,sport,einkaufen,fussball,freunde,berlin,spazieren,markt,parken,frage,projekt,musik
spaeter|, aber erst später|, but not until later||frueh,hause
so| oder so| or something||speichern,drucken,messen,pumpe,baugruppe,stueckliste,durchfluss,bohrung,simulation,problem,chef,teile,zusammen,mail,zeichnung,maschine,projekt,termin,kollegen,familie
ehrlich|, ehrlich gesagt|, to be honest||speichern,chef,drucken,messen,pumpe,teile,baugruppe,stueckliste,durchfluss,bohrung,simulation,problem,foto,zeichnung,maschine,mail,datei
leider|, leider|, unfortunately||pizza,kino,musik
"""

# title | the rule | trick | a link to English | a link to Hindi (only where Hindi grammar really works the same) | why-question, right reason, two wrong reasons
SHAPES = {
    'k': ['Ich glaube, + normal sentence', 'After "Ich glaube," you say a normal sentence: ich, verb, rest. No extra word for "will": ich gehe is I go, I\'m going and I\'ll go.', 'The easiest shape. Not sure? Use this one.', 'Just like English: "I think I\'ll stay at home."', '',
          'Why does the verb come right after ich here?', 'After the comma a normal sentence starts: who, then the verb.', 'The verb always goes to the end after a comma.', 'Because ich glaube is a question.'],
    'v': ['Start, VERB, ich', 'You can start with any word: heute, danach, vielleicht. The verb still comes second, so ich moves behind it. No extra word for "will" or "-ing".', 'Clap it: START, VERB, ich, rest. The verb sits on seat number 2 and never gives it away.', 'English still has this in "Here COMES the bus."', '',
          'Why does ich come after the verb here?', 'Another word took the first place, and the verb always stays second.', 'Because it is a question.', 'Because the sentence is about the past.'],
    'i': ['Two verbs: one early, one last', 'möchte, muss, kann, will come early. The second verb waits at the very end.', 'A sandwich: the two verbs are the bread, everything else goes in between.', 'English keeps both verbs together: "I want to drink a coffee." German pulls them apart.', 'Like Hindi, the thing comes before the action verb: first coffee, then peena.',
          'Why is "{v}" at the very end?', 'It is the second verb, and the second verb waits at the end.', 'It is a question.', 'Long words always go to the end.'],
    'p': ['Yesterday: habe ... ge-', 'habe or bin comes early, the ge- word waits at the very end. This is the normal past when you speak.', 'Going from A to B (gehen, fahren, aufstehen) or bleiben: bin. Almost everything else: habe.', 'Think of "I have my homework done": have early, done last.', 'Like Hindi, the finished action comes after the thing: coffee, then pi hai.',
          'Why is "{v}" at the very end?', 'In the past, habe or bin comes early and the ge- word waits at the end.', 'Because gestern is a time word.', 'Because it is the longest word.'],
    'z': ['Comma, ... zu + verb', 'First your main part and a comma. Then the rest, and zu + verb at the very end.', 'zu hugs its verb and both wait at the end. With einkaufen, zu jumps inside: einzukaufen.', 'English "time to drink a coffee" becomes "time, a coffee to drink".', 'Like Hindi, the verb comes last: coffee peene ka time.',
          'Why is "{v}" at the very end?', 'zu and its verb always stand together at the end.', 'Because the sentence is polite.', 'Because of the word ich.'],
    'x': ['weil, dass, wenn, ob: verb LAST', 'These little words kick the verb to the very end. With two verbs, muss, will or kann comes last of all.', 'Say weil and see a boot: it kicks the verb to the end.', 'Yoda speaks like this: "because I to the shop go must".', 'Exactly like Hindi: the verb is the last thing you say.',
          'Why is "{v}" the very last word?', 'weil, dass, wenn and ob send the verb to the end.', 'Because the sentence has a comma, the verb is dropped.', 'Because it is about the future.'],
}
SHAPES['e'] = SHAPES['x']
SHAPES['d'] = ['dass, ob, warum in the middle: verb LAST', 'After dass, ob or warum in the middle of a sentence, the verb goes to the very end.', 'Picture a train: dass, ob and warum are the engine, the verb is the last wagon.', 'English keeps the order: "why the part is so thick". German says "why the part so thick is".', '',
               'Why is "{v}" the very last word?', 'dass, ob and warum in the middle send the verb to the end.', 'Because it is a question.', 'Because short words go last.']
SHAPES['w'] = ['Warum + VERB + the thing', 'The first word is warum, leider or vielleicht. The verb takes seat 2, and the person or thing comes after it.', 'Seat 2 is reserved for the verb. Whoever sits on seat 1, the verb does not move.', 'English does it in questions: "Why is the part so thick?" German does it after leider and vielleicht too.', '',
               'Why does the verb come before the person or thing?', 'Another word took the first place, and the verb always stays second.', 'Because the sentence is polite.', 'Because the verb is short.']
# one line for the moment a slide changes the sentence: what moved. {v} the last word, {k} the first word or the little word
MOVES = {'k': 'After the comma nothing jumps: who, then the verb.', 'v': '{k} took seat 1. The verb keeps seat 2, so ich moves behind it.', 'i': 'Two verbs now: one early, and {v} waits at the end.', 'p': 'The past: {a} comes early, {v} waits at the end.',
         'z': 'After the comma: {v} at the very end.', 'x': '{k} pushes the verb to the very end.', 'e': 'wenn pushes the verb to the very end.', 'd': '{k} pushes the verb to the very end.', 'w': '{k} took seat 1. The verb keeps seat 2, then comes the person or thing.'}

# openers and closers for a conversation: group | level | who | German | English | what comes next | example | English
BANK = """
Start talking|A1|a|Entschuldigung, ...|Excuse me, ...|then your question|Entschuldigung, wo ist der Bahnhof?|Excuse me, where is the station?
Start talking|A1|a|Kurze Frage: ...|Quick question: ...|then your question|Kurze Frage: Wann ist die Pause?|Quick question: when is the break?
Start talking|A1|f|Sag mal, ...?|Tell me, ...?|then a question|Sag mal, hast du morgen Zeit?|Tell me, do you have time tomorrow?
Start talking|A2|a|Übrigens, ...|By the way, ...|then a normal sentence|Übrigens, ich habe morgen frei.|By the way, I have tomorrow off.
Start talking|A2|f|Du, ich wollte dich fragen, ob ...|Hey, I wanted to ask you if ...|the verb goes to the end|Du, ich wollte dich fragen, ob du mir helfen kannst.|Hey, I wanted to ask you if you can help me.
Start talking|A2|f|Weißt du schon, ...?|Do you know yet ...?|then wann, wo or wie, and the verb goes to the end|Weißt du schon, wann du kommst?|Do you know yet when you're coming?
Say what you think|A1|a|Ich glaube, ...|I think ...|then a normal sentence|Ich glaube, das ist richtig.|I think that's right.
Say what you think|A1|a|Ich finde, ...|I think ... (my opinion)|then a normal sentence|Ich finde, das ist zu teuer.|I think that's too expensive.
Say what you think|A2|a|Ich finde es gut, dass ...|I like it that ...|the verb goes to the end|Ich finde es gut, dass du Deutsch lernst.|I like it that you're learning German.
Say what you think|A2|a|Meiner Meinung nach ...|In my opinion ...|the verb comes straight after it|Meiner Meinung nach ist das kein Problem.|In my opinion that's no problem.
Say what you think|A2|a|Ehrlich gesagt ...|To be honest ...|the verb comes straight after it|Ehrlich gesagt habe ich keine Lust.|To be honest, I don't feel like it.
Say what you think|A2|a|Kommt drauf an.|It depends.|a full answer by itself|Kommst du mit? – Kommt drauf an.|Are you coming? – It depends.
Buy time to think|A1|a|Moment, ...|One moment, ...|then a normal sentence|Moment, ich muss kurz überlegen.|One moment, I need to think.
Buy time to think|A1|a|Also, ...|So, ... / Well, ...|then a normal sentence|Also, ich komme aus Indien.|So, I come from India.
Buy time to think|A1|a|Wie sagt man ... auf Deutsch?|How do you say ... in German?|put the English word in|Wie sagt man „screw“ auf Deutsch?|How do you say "screw" in German?
Buy time to think|A2|a|Na ja, ...|Well, ...|then a normal sentence|Na ja, es geht so.|Well, it's so-so.
Buy time to think|A2|a|Wie soll ich sagen ...|How should I put it ...|then a normal sentence|Es ist, wie soll ich sagen, ein bisschen kompliziert.|It's, how should I put it, a bit complicated.
Ask politely|A1|a|Ich hätte gern ...|I'd like ...|a thing, in the Akk.: einen, eine, ein|Ich hätte gern einen Kaffee.|I'd like a coffee.
Ask politely|A1|f|Kannst du mir ...?|Can you ... me?|second verb at the end|Kannst du mir helfen?|Can you help me?
Ask politely|A2|s|Könnten Sie mir sagen, ...?|Could you tell me ...?|question word, verb last|Könnten Sie mir sagen, wo das Büro ist?|Could you tell me where the office is?
Ask politely|A2|a|Wäre es möglich, ... zu ...?|Would it be possible to ...?|zu + verb at the end|Wäre es möglich, den Termin zu verschieben?|Would it be possible to move the appointment?
Give a reason|A1|a|..., denn ...|..., because ...|a normal sentence|Ich bleibe zu Hause, denn ich bin krank.|I'm staying at home because I'm ill.
Give a reason|A2|a|..., weil ...|..., because ...|the verb goes to the end|Ich bleibe zu Hause, weil ich krank bin.|I'm staying at home because I'm ill.
Give a reason|A2|a|Deshalb ...|That's why ...|the verb comes straight after it|Ich bin krank. Deshalb bleibe ich zu Hause.|I'm ill. That's why I'm staying at home.
Give a reason|A2|a|Trotzdem ...|Still ... / Even so ...|the verb comes straight after it|Es regnet. Trotzdem gehe ich raus.|It's raining. I'm going out anyway.
Tell a story|A1|a|Zuerst ... Dann ...|First ... Then ...|the verb comes straight after it|Zuerst esse ich etwas. Dann lerne ich.|First I eat something. Then I study.
Tell a story|A2|a|Auf einmal ...|Suddenly ...|the verb comes straight after it|Auf einmal war die Maschine aus.|Suddenly the machine was off.
Tell a story|A2|a|Zum Glück ...|Luckily ...|the verb comes straight after it|Zum Glück hatte ich Zeit.|Luckily I had time.
Finish a sentence|A1|a|..., oder?|..., right?|you want a yes|Das ist richtig, oder?|That's right, isn't it?
Finish a sentence|A1|f|..., und du?|..., and you?|gives the question back|Ich komme aus Indien, und du?|I'm from India, and you?
Finish a sentence|A2|a|... oder so.|... or something.|when it is not exact|Wir treffen uns um acht oder so.|We're meeting at eight or something.
Finish a sentence|A2|a|..., glaube ich.|..., I think.|when you are not sure|Er kommt morgen, glaube ich.|He's coming tomorrow, I think.
Finish a sentence|A2|a|..., wenn das okay ist.|..., if that's okay.|makes any wish polite|Ich gehe heute früher, wenn das okay ist.|I'm leaving earlier today, if that's okay.
Finish a sentence|A2|f|..., weißt du?|..., you know?|to friends|Das war einfach zu viel, weißt du?|It was just too much, you know?
Leave politely|A1|a|Ich muss los.|I have to go.|enough by itself|Schon so spät! Ich muss los.|Is it that late already? I have to go.
Leave politely|A1|f|Danke für deine Hilfe!|Thanks for your help!|to Sie: für Ihre Hilfe|Danke für deine Hilfe! Bis morgen!|Thanks for your help! See you tomorrow!
Leave politely|A2|f|War schön, dich zu sehen.|It was nice to see you.|to Sie: Sie zu sehen|War schön, dich zu sehen. Bis bald!|It was nice to see you. See you soon!
Leave politely|A2|a|Ich melde mich.|I'll be in touch.|enough by itself|Okay, ich melde mich morgen.|Okay, I'll be in touch tomorrow.
"""

# word for word: the rest (a = Akkusativ, d = Dativ, - = place, time or no case to show) | rest in English | the verb in English
LIT = """
kaffee|a|a coffee|drink
deutsch|a|German|study
arbeiten|-||work
hause|-|at home|stay
nachhause|-|to home|go
essen|a|something|eat
kochen|a|something tasty|cook
film|a|a film|watch
fussball|a|football|play
pause|a|a break|make
sport|a|sport|make
einkaufen|-||shop
familie|a|my family|call
frueh|-|early|get up
freunde|a|friends|meet
berlin|-|to Berlin|travel
spazieren|-||walk
mail|a|an email|write
kollegen|a|my colleague|ask
wohnung|a|the flat|tidy up
termin|a|an appointment|make
geschenk|a|a present|buy
ausruhen|a|myself|rest
projekt|d|on a project|work
zeichnung|a|the drawing|change
maschine|a|the machine|check
markt|-|to the Christmas market|go
karte|-|with card|pay
parken|-||park
fenster|a|the window|close
toilette|-|quickly to the toilet|go
frage|a|something|ask
helfen|d|me|help
langsamer|-|a bit slower|speak
erklaeren|d|me that again|explain
zeigen|d|me that quickly|show
warten|a|a moment|wait
datei|d|me the file|send
salz|d|me the salt|give
speichern|a|the file|save
chef|a|my boss|ask
drucken|a|the drawing|print out
messen|a|the part|measure
pumpe|a|the pump|test
teile|a|new parts|order
baugruppe|a|the assembly|open
stueckliste|a|the parts list|check
durchfluss|a|the flow rate|calculate
bohrung|a|a hole|insert
simulation|a|a simulation|start
problem|a|the problem|solve
zusammen|a|that together|look at
mittag|-|together lunch|eat
masse|d|me the dimensions|give
grund|d|me the reason|explain
ansehen|a|the drawing quickly|look at
modell|d|me that in the model|show
toleranz|a|the tolerance|check
foto|a|a photo|make
pizza|a|a pizza|eat
kino|-|to the cinema|go
musik|a|music|hear
"""
# the starters word for word
SLIT = """
moechte|I would-like
muss|I must still
heutemuss|Today must I
morgenwill|Tomorrow want I
wollenwir|Want we
lassuns|Let us
wirkoennen|We can
kannich|Can I here
darfich|May I
sollich|Should I
kannstdu|Can you
koenntensie|Could you (formal)
gern|I would gladly
wollte|Actually wanted I
heute|Today
wochenende|At-the weekend
danach|After that
jedentag|Every day
vielleicht|Maybe
normal|Normally
deshalb|That's why
glaube|I think,
gestern|Yesterday
morgens|Today morning
wochenendep|At-the weekend
letztewoche|Last week
keinezeit|I have no time,
hastdulust|Have you desire,
vor|I have before-me,
vergessen|I have forgotten,
weil|I can not come, because I
dass|I think, that I
bescheid|Tell me word, if you
obsoll|I know not, whether I
wissensie|Know you, whether one here
warum|Why
seitwann|Since when
vielc|Maybe
leiderc|Unfortunately
deshalbc|That's why
glaubec|I think,
problem|The problem is, that
warumsie|Can you me explain, why
warumdu|Can you me explain, why
verstehe|I understand not, why
obsie|Know you, whether
obdu|Know you, whether
chefsagt|My boss says, that
schade|Pity, that
schreibe|I write you, when I
"""

def rows(t): return [l.split('|') for l in t.strip().split('\n')]

K_IDEA = ['id', 'g', 'lv', 'r', 'inf', 'zu', 'ich', 'sep', 'aux', 'pp', 'ppx', 'b', 'i', 'p']
K_START = ['id', 's', 'g', 'lv', 'who', 'de', 'last', 'm', 'en', 'ends', 'not']
ideas = [dict(zip(K_IDEA, r)) for r in rows(IDEAS)]
starts = [dict(zip(K_START, r)) for r in rows(START)]
ends = [dict(zip(['id', 'de', 'en', 'm', 'not'], r + [''] * (5 - len(r)))) for r in rows(ENDS)]   # the ideas an ending does not fit (with + in front: the only ones it fits)
bank = [dict(zip(['c', 'lv', 'who', 'de', 'en', 'next', 'ex', 'exEn'], r)) for r in rows(BANK)]
assert all(len(r) == 14 for r in rows(IDEAS)) and all(len(r) == 11 for r in rows(START)) and all(len(r) in (4, 5) for r in rows(ENDS)), 'columns'
for r in rows(BANK): assert len(r) == 8, r
for x, l in zip(ideas, rows(LIT)):
    assert x['id'] == l[0] and len(l) == 4, l
    x['c'], x['rE'], x['vE'] = ('' if l[1] == '-' else l[1]), l[2], l[3]
for x, l in zip(starts, rows(SLIT)):
    assert x['id'] == l[0], l
    x['lit'] = l[1]
for x in ideas: x['w'] = ''.join(k for k in 'of' if x['id'] in WHERE[k].replace('!', '').split()) + ('t' if x['id'] + '!' in WHERE['o'].split() else ''); assert x['w'], x['id']
facts = []
for f in rows(FACTS):
    assert len(f) == 15, (len(f), f)
    facts.append({'h': HOW.get(f[0], ''), 'id': 'c-' + f[0], 'g': 'c', 'w': f[1].replace('!', 't'), 'lv': f[2], 's': f[3], 'v': f[4], 'r': f[5], 'l': f[6], 'c1': f[7], 'q': f[8], 'sE': f[9], 'vE': f[10], 'rE': f[11], 'lE': f[12], 'c': f[13], 'nf': [x for x in f[14].split(',') if x]})
I, E = {x['id'] for x in ideas}, {x['id'] for x in ends}
for e in ends:
    n = [x for x in e['not'].lstrip('+').split(',') if x]; assert set(n) <= I, e
    e['not'] = [x['id'] for x in ideas if x['id'] not in n] if e['not'][:1] == '+' else n
for x in ideas: x.update({'essen': {'n': 'eat anything'}, 'sport': {'n': 'do any sport'}, 'ausruhen': {'n': 'get any rest'}}.get(x['id'], {}))   # the English after a negative
for x in facts: assert set(x['nf']) <= {s['id'] for s in starts}, x
for s in starts:
    s['ends'] = [x for x in s['ends'].split(',') if x]; s['not'] = [x for x in s['not'].split(',') if x]
    if s['g'] == 'c': s['not'] = [x['id'] for x in facts if s['id'] in x['nf']]
    if s['id'] == 'seitwann': assert all(x['h'] for x in facts if x['id'] not in s['not']), 'Seit wann needs its own English'
    s['w'] = {'chefsagt': 'o', 'schade': 'f', 'wochenende': 'f', 'wochenendep': 'f', 'hastdulust': 'f', 'bescheid': 'f'}.get(s['id'], 'o' if s['who'] == 's' else 'of')
    assert set(s['ends']) <= E and set(s['not']) <= I | {x['id'] for x in facts} and s['s'] in SHAPES, s['id']


def say(s, x, e=None):
    "the finished sentence, the same way the app joins it (for proofreading)"
    j = lambda *a: ' '.join(p for p in a if p)
    d = s['de'].replace('*', ''); k = s['s']
    if s['g'] == 'c':
        de = {'w': j(d, x['v'], x['s'], x['r'], x['l']), 'k': j(d, x['s'], x['v'], x['r'], x['l']), 'd': j(d, x['s'], x['r'], x['l'], x['v'])}[k]
        return de + s['m'], s['en'].format(c=x['c1'], q=x['q'], h=x['h']) + s['m']
    fin = x['ich'] if not x['sep'] else (x['sep'] + (' ' if x['sep'] == 'spazieren' else '') + x['ich'])
    de = {'i': lambda: j(d, x['r'], x['inf']), 'z': lambda: j(d, x['r'], x['zu']), 'v': lambda: j(d, x['ich'], 'ich', x['r'], x['sep']), 'k': lambda: j(d, 'ich', x['ich'], x['r'], x['sep']),
          'p': lambda: j(d, x['aux'], 'ich', x['r'], x['pp']), 'x': lambda: j(d, x['r'], x['inf'], s['last']), 'e': lambda: j(d, x['r'], fin)}[k]()
    en = s['en'].format(n=x.get('n', x['b']), b=x['b'], i=x['i'], p=x['p'])
    if e: de += e['de']; en += e['en']
    m = (e and e['m']) or s['m']
    return de + m, en + m


ideas += facts
for x in facts: x.pop('nf')
json.dump({'moves': MOVES, 'ideas': ideas, 'starts': starts, 'ends': ends, 'shapes': SHAPES, 'bank': bank}, open(OUT, 'w', encoding='utf-8', newline='\n'), ensure_ascii=False, indent=0)
if __name__ == '__main__':
    import sys
    allS = [(s, x) for s in starts for x in ideas if s['g'] in x['g'] and x['id'] not in s['not']]
    print(len(starts), 'starters,', len(ideas), 'ideas,', len(allS), 'sentences,', sum(1 + sum(e['id'] in s['ends'] and x['id'] not in e['not'] for e in ends) for s, x in allS), 'with endings;', len(bank), 'openers and closers')
    if '--list' in sys.argv:
        for s, x in allS: print(' = '.join(say(s, x)))
        for s in starts:
            for e in ends:
                if e['id'] in s['ends']:
                    for x in ideas:
                        if s['g'] in x['g'] and x['id'] not in s['not'] and x['id'] not in e['not']: print(' = '.join(say(s, x, e)))
