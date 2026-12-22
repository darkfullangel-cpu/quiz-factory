"""Grand Quiz n°2 « 3 vies » (validé le 22/12/2026) : questions, répliques et prises de voix."""
import json, os
VOICE_ID = "30MA7zYVNHAmlXqFhk8P"
# (question affichée, choix, bonne réponse, explication affichée, question dite, révélation dite, image)
Q = [
 ("Combien de joueurs par équipe sur un terrain de basket ?", ["4","5","6","7"], 1, "Cinq ! On s'échauffe.", "Combien de joueurs par équipe sur un terrain de basket ?", "Cinq ! Facile, on s'échauffe."),
 ("Quel animal est sur le logo de Ferrari ?", ["Taureau","Jaguar","Lion","Cheval"], 3, "Un cheval cabré ! Le taureau, c'est Lamborghini.", None, "Un cheval cabré ! Le taureau, c'est Lamborghini."),
 ("Dans quel pays se trouve le Machu Picchu ?", ["Pérou","Mexique","Chili","Bolivie"], 0, "Au Pérou !", "Dans quel pays se trouve le Machu Picchu ?", "Au Pérou !"),
 ("Quel métal est liquide à température ambiante ?", ["Plomb","Étain","Mercure","Zinc"], 2, "Le mercure !", None, "Le mercure !"),
 ("Qui a peint « Guernica » ?", ["Dalí","Picasso","Miró","Matisse"], 1, "Pablo Picasso, en 1937 !", "Qui a peint Guernica ?", "Pablo Picasso, en mille neuf cent trente-sept !"),
 ("Combien de touches a un piano classique ?", ["72","78","84","88"], 3, "88 : 52 blanches et 36 noires !", None, "Quatre-vingt-huit ! Cinquante-deux blanches et trente-six noires."),
 ("Dans quelle ville se trouve la Sagrada Família ?", ["Madrid","Séville","Barcelone","Valence"], 2, "À Barcelone ! Son chantier a commencé en 1882.", None, "À Barcelone ! Son chantier a commencé en mille huit cent quatre-vingt-deux."),
 ("Quelle est la plus grande planète du système solaire ?", ["Jupiter","Saturne","Neptune","Uranus"], 0, "Jupiter ! Plus de mille Terres tiendraient dedans.", None, "Jupiter ! Plus de mille Terres tiendraient dedans."),
 ("Quel est ce pays ?", ["Grèce","Italie","Portugal","Croatie"], 1, "L'Italie, la célèbre botte !", None, "L'Italie, la célèbre botte !", "map:380"),
 ("Quel est ce drapeau ?", ["Jamaïque","Portugal","Sénégal","Brésil"], 3, "Le Brésil !", None, "Le Brésil !", "flag:br"),
 ("Quel est cet animal ?", ["Cigogne","Héron","Flamant rose","Autruche"], 2, "Le flamant rose ! Il naît gris.", None, "Le flamant rose ! Il naît gris : sa couleur vient de ce qu'il mange.", "bird"),
 ("Quel est ce drapeau ?", ["Corée du Sud","Japon","Taïwan","Singapour"], 0, "La Corée du Sud !", None, "La Corée du Sud !", "flag:kr"),
 ("Quel est ce pays ?", ["Argentine","Norvège","Chili","Vietnam"], 2, "Le Chili : plus de 4 000 km de long !", None, "Le Chili ! Plus de quatre mille kilomètres de long.", "map:152"),
 ("Quelle est cette île ?", ["Irlande","Islande","Cuba","Sri Lanka"], 1, "L'Islande !", None, "L'Islande !", "map:352"),
 ("On voit la Grande Muraille de Chine à l'œil nu depuis la Lune.", None, 1, "Faux ! Elle est bien trop étroite.", None, "Faux ! Elle est bien trop étroite."),
 ("La tomate est un fruit.", None, 0, "Vrai ! Pour les botanistes, c'est un fruit.", None, "Vrai ! Pour les botanistes, c'est un fruit."),
 ("Le bananier est un arbre.", None, 1, "Faux ! C'est une herbe géante.", None, "Faux ! C'est une herbe géante."),
 ("Vénus met plus de temps à tourner sur elle-même qu'à faire le tour du Soleil.", None, 0, "Vrai ! 243 jours contre 225.", None, "Vrai ! Deux cent quarante-trois jours, contre deux cent vingt-cinq."),
 ("Napoléon était plus petit que la moyenne de son époque.", None, 1, "Faux ! Environ 1,69 m : dans la moyenne.", None, "Faux ! Avec un mètre soixante-neuf environ, il était dans la moyenne."),
 ("On n'utilise que 10 % de notre cerveau.", None, 1, "Faux ! On se sert de tout le cerveau.", "On n'utilise que dix pour cent de notre cerveau.", "Faux ! On se sert de tout le cerveau."),
 ("Cléopâtre a vécu plus près de nous que de la construction de la pyramide de Khéops.", None, 0, "Vrai ! 2 500 ans d'un côté, 2 000 de l'autre.", None, "Vrai ! Il y a environ deux mille cinq cents ans entre la pyramide et elle, et deux mille entre elle et nous."),
 ("L'Australie est plus large que la Lune.", None, 0, "Vrai ! Environ 4 000 km contre 3 474.", None, "Vrai ! Environ quatre mille kilomètres, contre trois mille quatre cent soixante-quatorze pour la Lune."),
 ("Trouve l'intrus !", ["Harpe","Violon","Clarinette","Guitare"], 2, "La clarinette : un instrument à vent !", None, "La clarinette ! C'est un instrument à vent, les autres ont des cordes."),
 ("Trouve l'intrus !", ["Dauphin","Requin","Baleine","Orque"], 1, "Le requin : c'est un poisson !", None, "Le requin ! C'est un poisson, les autres sont des mammifères."),
 ("Trouve l'intrus !", ["Zurich","Vienne","Lisbonne","Varsovie"], 0, "Zurich ! Les autres sont des capitales.", None, "Zurich ! Les autres sont des capitales."),
 ("Trouve l'intrus !", ["Molière","Racine","Corneille","Zola"], 3, "Zola ! Les autres sont du XVIIe siècle.", None, "Zola ! Il écrit au dix-neuvième siècle, les autres au dix-septième."),
 ("Trouve l'intrus !", ["17","21","29","31"], 1, "21 = 3 × 7. Les autres sont premiers.", None, "Vingt et un ! C'est trois fois sept, les autres sont des nombres premiers."),
 ("Quelle est la capitale du Kazakhstan ?", ["Almaty","Tachkent","Astana","Bichkek"], 2, "Astana ! Noursoultan de 2019 à 2022.", None, "Astana ! Elle s'est appelée Noursoultan de deux mille dix-neuf à deux mille vingt-deux."),
 ("Quel métal a pour symbole W ?", ["Titane","Tungstène","Vanadium","Zirconium"], 1, "Le tungstène ! W comme wolfram.", "Quel métal a pour symbole la lettre double vé ?", "Le tungstène ! Double vé, comme wolfram, son autre nom."),
 ("Avec quel pays la France a-t-elle sa plus longue frontière terrestre ?", ["Espagne","Allemagne","Belgique","Brésil"], 3, "Le Brésil ! 730 km, grâce à la Guyane.", None, "Le Brésil ! Sept cent trente kilomètres, grâce à la Guyane."),
]
# rattrapages, après les questions 8, 14, 22, 27
B = [
 ("Combien de minutes dure un match de rugby à XV ?", ["60","70","80","90"], 2, "80 minutes ! +1 vie", "Combien de minutes dure un match de rugby à quinze ?", "Quatre-vingts minutes ! Bien joué, tu récupères une vie."),
 ("Quel est ce pays ?", ["Inde","Afrique du Sud","Mexique","Australie"], 3, "L'Australie ! +1 vie", None, "L'Australie ! Une vie de plus.", "map:036"),
 ("Les chauves-souris sont aveugles.", None, 1, "Faux, elles voient ! +1 vie", "Les chauves-souris sont aveugles.", "Faux, elles voient ! Et toi, tu reprends une vie."),
 ("Trouve l'intrus !", ["Terre","Mars","Lune","Saturne"], 2, "La Lune : c'est un satellite ! +1 vie", None, "La Lune ! C'est un satellite."),
]
NUM = "un deux trois quatre cinq six sept huit neuf dix onze douze treize quatorze quinze seize dix-sept dix-huit dix-neuf vingt vingt-et-un vingt-deux vingt-trois vingt-quatre vingt-cinq vingt-six vingt-sept vingt-huit vingt-neuf trente".split()
L = {}
def add(k, t): L[k] = t
def ask(a, b): 
    for i in range(a, b + 1):
        q = Q[i - 1]
        add(f"q{i}", ("" if i == 30 else f"Question {NUM[i-1]} ! ") + (q[4] or q[0])); add(f"r{i}", q[5])
def bonus(n):
    q = B[n - 1]; add(f"bq{n}", q[4] or q[0]); add(f"br{n}", q[5])
add("intro", "[excited] Avec quel pays la France a-t-elle sa plus longue frontière ? La réponse va te surprendre ! C'est la question trente. Mais il va falloir survivre jusque-là.")
add("rules", "Tu as trois vies. Une erreur, une vie en moins. Trois erreurs, t'es éliminé ! Compte bien tes vies, c'est parti !")
add("m1", "[excited] Manche un : l'échauffement. Cinq secondes par question !"); ask(1, 8)
add("bt1", "[excited] Question de rattrapage ! Si tu trouves, tu regagnes une vie."); bonus(1)
add("m2", "[excited] Manche deux : l'image mystère. Ouvre grand les yeux !"); ask(9, 14)
add("bt2", "T'as perdu des vies ? Voilà de quoi te rattraper !"); bonus(2)
add("m3", "[excited] Manche trois : vrai ou faux. Attention, c'est plein de pièges !"); ask(15, 22)
add("bt3", "[excited] Rattrapage ! Même si t'es à zéro, tu peux revenir dans la partie."); bonus(3)
add("m4", "[excited] Manche quatre : trouve l'intrus. Un seul n'a rien à faire là !"); ask(23, 27)
add("bt4", "Dernier rattrapage avant la finale. Ne le rate pas !"); bonus(4)
add("m5", "[excited] La finale ! Mort subite : tes vies ne comptent plus. Une seule erreur, et c'est fini !"); ask(28, 29)
add("pre30", "Et voilà la question trente. Tu l'attendais !"); ask(30, 30)
add("outro", "[excited] Alors, t'as survécu ? Dis-moi en commentaire à quelle question t'es tombé ! Et abonne-toi pour le prochain Grand Quiz.")
TAKES = {"T1": ("intro", "bt1"), "T2": ("bq1", "br2"), "T3": ("m3", "br3"), "T4": ("m4", "outro")}
def take_keys(t):
    ks = list(L); a, b = TAKES[t]; return ks[ks.index(a):ks.index(b) + 1]
def prompt(t): return "\n\n".join(L[k] for k in take_keys(t))
if __name__ == "__main__":
    for t in TAKES: print("=====", t, len(prompt(t))); print(prompt(t))
