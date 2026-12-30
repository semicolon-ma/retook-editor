"""Daylight, the worked example, in French. The speaker is a drawing and the voice is your Mac's own French one (Thomas).
The figures are an example and they add up: 500 x 18 = 9 000, 20 % = 1 800, x 3 = 5 400.
 1    three homes, how much a month? complete on the first frame   | sum (a question)
 2-5  the calculation, each line on its words                      | sum, a ring on the result
 6    three in the morning, the phone rings                        | 3-12-am (evening)
 7    four jobs, one head                                          | many-hats
 8    the turn: it is not you, eye to eye                          | FACE
 9    all your tools in one app                                    | one-app
 10   the aim, eye to eye                                          | FACE
 11   the one thing to do                                          | ring-the-doorbell"""
import os, sys; sys.path[:0] = [os.environ["STUDIO"] + "/examples", os.environ["STUDIO"] + "/styles/daylight"]; import standin; from daylight import *
P = standin.folder("example-daylight")
L = standin.voice(P, [("Trois logements à gérer. Tu crois que ça suffit ?", .3), ("Fais le calcul.", .12), ("Cinq cents dirhams, fois dix-huit nuits, neuf mille.", .15), ("Vingt pour cent pour toi, mille huit cents.", .15), ("Fois trois logements, cinq mille quatre cents dirhams.", .5), ("Et à trois heures du matin, ton téléphone sonne.", .4),
                      ("Commercial, support, comptable, concierge. Tu fais tout.", .4), ("Le problème, ce n'est pas toi. C'est ta façon de travailler.", .3), ("Mets tous tes outils dans une seule application, et respire.", .4), ("Le soir, ton téléphone reste dans ta poche.", .3), ("La démo est dans la bio.", 1.6)], "Thomas", 205)
standin.speaker(P, ("Dessin provisoire :", "ici, ta vraie vidéo")); standin.preview(P, "Daylight"); a = lambda i: L[i - 1]["a"]; at = lambda i, k: a(i) + k * (L[i - 1]["b"] - a(i))
M = Daylight(P, series="Un exemple, épisode 1", head=standin.HEAD, music={"id": "lo-fi-02", "db": -27.0, "duck": -5.0}); T = M.T
M.layout([(0, "stage"), (a(8), "face"), (a(9), "stage"), (a(10), "face"), (a(11), "stage")])
M.title(0, a(2), "Le piège des", "[3 logements]", now=True); M.sum("s0", 0, a(2), [("3 logements à gérer", 0), ("= ? MAD par mois", 0)], ring="? MAD par mois", t_ring=.3, homes=[0, 0, 0])
M.title(a(2), a(6), "Fais le calcul"); M.sum("s1", a(2), a(6), [[("500 MAD", at(3, .1)), ("× 18 nuits", at(3, .4)), ("= 9 000", at(3, .75))], [("× 20 % pour toi", at(4, .1)), ("= 1 800", at(4, .6))], [("× 3 logements", at(5, .08)), ("= 5 400 MAD", at(5, .4))]], ring="5 400 MAD", t_ring=at(5, .75), homes=[a(2) + .2, at(5, .08), at(5, .16)])
M.title(a(6), a(7), "À 3 h du matin"); M.pic("p1", a(6), a(7), "3-12-am", times=[at(6, .15), at(6, .4), at(6, .62)])
M.title(a(7), a(8), "Qui fait tout ?"); M.pic("p2", a(7), a(8), "many-hats", times=[at(7, .05), at(7, .24), at(7, .4), at(7, .57), at(7, .72)], words={"Le CEO": "Toi"})
M.title(a(9), a(10), "Tous tes outils"); M.pic("p3", a(9), a(10), "one-app", times=[at(9, .1), at(9, .22), at(9, .34), at(9, .46), at(9, .58)])
M.title(a(11), T, "À toi de jouer", stay=True); M.pic("p5", a(11), T, "ring-the-doorbell", times=[at(11, .05), at(11, .2), at(11, .34), at(11, .5)], words={"Réservez": "Regarde", "votre démo.": "la démo."}, stay=True)
M.caps(); M.finish_style()
