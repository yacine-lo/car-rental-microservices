import sys, os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from PIL import Image

ROOT = sys.argv[1]
CAP = os.path.join(ROOT, "captures")
OUT = os.path.join(ROOT, "rapport", "Rapport_Projet_Location_Voitures.docx")
ACCENT = RGBColor(0x1F, 0x4E, 0x8C)

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21), Cm(29.7)
for side in ("left_margin", "right_margin"):
    setattr(sec, side, Cm(2.2))
sec.top_margin = sec.bottom_margin = Cm(2)
USABLE = 21 - 4.4

st = doc.styles["Normal"]
st.font.name = "Calibri"; st.font.size = Pt(11)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
st.paragraph_format.space_after = Pt(6)
for name, size, before in (("Heading 1", 16, 18), ("Heading 2", 13, 12)):
    h = doc.styles[name]
    h.font.name = "Calibri"; h.font.size = Pt(size); h.font.bold = True; h.font.color.rgb = ACCENT
    h.element.rPr.rFonts.set(qn("w:asciiTheme"), "") if False else None
    rf = h.element.rPr.find(qn("w:rFonts"))
    for a in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        if rf is not None and rf.get(qn(a)) is not None:
            del rf.attrib[qn(a)]
    h.paragraph_format.space_before = Pt(before); h.paragraph_format.space_after = Pt(6)
    h.paragraph_format.keep_with_next = True

def para(text="", bold=False, italic=False, size=None, align=None, after=None):
    p = doc.add_paragraph()
    if text:
        add_runs(p, text, bold=bold, italic=italic, size=size)
    if align: p.alignment = align
    if after is not None: p.paragraph_format.space_after = Pt(after)
    return p

def add_runs(p, text, bold=False, italic=False, size=None):
    """Texte avec **gras**, `code` et [[à compléter]] (surligné)."""
    import re
    for part in re.split(r"(\*\*.+?\*\*|`.+?`|\[\[.+?\]\])", text):
        if not part: continue
        if part.startswith("**"):
            r = p.add_run(part[2:-2]); r.bold = True
        elif part.startswith("`"):
            r = p.add_run(part[1:-1]); r.font.name = "Consolas"; r.font.size = Pt(9.5)
            r.font.color.rgb = RGBColor(0x8B, 0x1A, 0x1A)
        elif part.startswith("[["):
            r = p.add_run(part[2:-2]); r.font.highlight_color = WD_COLOR_INDEX.YELLOW; r.bold = True
        else:
            r = p.add_run(part)
        if bold: r.bold = True
        if italic: r.italic = True
        if size: r.font.size = Pt(size)

def bullet(text):
    p = doc.add_paragraph(style="List Bullet")
    add_runs(p, text); p.paragraph_format.space_after = Pt(2)
    return p

def shade(cell, hex_):
    tcPr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement("w:shd"); sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), hex_)
    tcPr.append(sh)

def table(rows, widths, header=True):
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            c = t.cell(i, j); c.width = Cm(widths[j])
            c.paragraphs[0].paragraph_format.space_after = Pt(0)
            add_runs(c.paragraphs[0], val, bold=(header and i == 0), size=10)
            if header and i == 0: shade(c, "DCE6F2")
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t

def code(lines):
    for k, line in enumerate(lines):
        p = doc.add_paragraph()
        pf = p.paragraph_format; pf.space_after = Pt(0); pf.space_before = Pt(0); pf.left_indent = Cm(0.3)
        pf.keep_with_next = k < len(lines) - 1; pf.keep_together = True
        r = p.add_run(line if line else " "); r.font.name = "Consolas"; r.font.size = Pt(8.5)
        pPr = p._p.get_or_add_pPr(); sh = OxmlElement("w:shd")
        sh.set(qn("w:val"), "clear"); sh.set(qn("w:color"), "auto"); sh.set(qn("w:fill"), "F2F2F2"); pPr.append(sh)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)

fig = [0]
def figure(fname, caption, max_h=9.0, max_w=USABLE):
    path = os.path.join(CAP, fname) if not os.path.isabs(fname) else fname
    w, h = Image.open(path).size
    width = min(max_w, max_h * w / h)
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True; p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(path, width=Cm(width))
    fig[0] += 1
    c = doc.add_paragraph(); c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    c.paragraph_format.space_after = Pt(10)
    r = c.add_run(f"Figure {fig[0]} – "); r.italic = True; r.bold = True; r.font.size = Pt(9.5)
    add_runs(c, caption, italic=True, size=9.5)

# ---------------- Page de titre ----------------
for _ in range(5): para()
para("Projet de Programmation distribuée", bold=True, size=26, align=WD_ALIGN_PARAGRAPH.CENTER).runs[0].font.color.rgb = ACCENT
para("Location de voitures en microservices", size=18, align=WD_ALIGN_PARAGRAPH.CENTER)
para("Spring Boot · Docker · Kubernetes · Istio · Redis · PostgreSQL", italic=True, size=12, align=WD_ALIGN_PARAGRAPH.CENTER, after=40)
para("Master MLSD – 2026/2027", size=13, align=WD_ALIGN_PARAGRAPH.CENTER)
para("Binôme : [[Prénom NOM]] – [[Prénom NOM]]", size=13, align=WD_ALIGN_PARAGRAPH.CENTER)
para("Enseignant : Benoît Charroux", size=13, align=WD_ALIGN_PARAGRAPH.CENTER, after=40)
para("Code source : https://github.com/yacine-lo/car-rental-microservices", size=11, align=WD_ALIGN_PARAGRAPH.CENTER)
para("Images Docker : https://hub.docker.com/u/yacinelo38", size=11, align=WD_ALIGN_PARAGRAPH.CENTER)
para("Décembre 2026", size=11, align=WD_ALIGN_PARAGRAPH.CENTER)
doc.add_page_break()

# ---------------- 1. Résumé ----------------
doc.add_heading("1. Résumé", level=1)
para("Nous avons réalisé une application de **location de voitures** découpée en trois microservices Spring Boot "
     "(Java 25), conteneurisés avec Docker, publiés sur Docker Hub et déployés dans un cluster Kubernetes local (minikube) "
     "derrière une gateway Istio. Les services communiquent en **REST** et par **événements Redis**, stockent leurs données "
     "dans **PostgreSQL**, et le cluster est sécurisé (mTLS, autorisations Istio, RBAC, conteneurs non-root).")
table([
    ["Palier du sujet", "Réalisé", "Section"],
    ["Un service + Dockerfile + Docker Hub + Deployment/Service Kubernetes (10/20)", "✅", "4.1"],
    ["Gateway (12/20) – Istio Ingress Gateway", "✅", "4.2"],
    ["Deuxième service qui communique en REST (14/20)", "✅", "4.3"],
    ["Troisième service via une liste d'événements Redis", "✅", "4.4"],
    ["Base de données (16/20) – PostgreSQL avec disque persistant", "✅", "4.5"],
    ["Sécurisation du cluster (18/20) – RBAC, mTLS, autorisations, registre", "✅", "4.6"],
    ["Déploiement dans un cloud (option)", "non réalisé", "–"],
], [11.5, 2.2, 2.0])

# ---------------- 2. Application ----------------
doc.add_heading("2. L'application", level=1)
para("Un client consulte les voitures disponibles, loue une voiture pour une période donnée (le prix total est calculé), "
     "puis la rend. Chaque location et chaque retour déclenche une notification.")
table([
    ["Service", "Rôle", "Principales routes (via la gateway)"],
    ["car-service", "Catalogue des voitures, état loué / disponible", "`GET /cars`, `GET /cars/{plaque}`, `GET /cars?available=true`"],
    ["rental-service", "Locations : client, dates, prix ; appelle car-service ; publie les événements", "`GET /rentals`, `POST /rentals`, `PUT /rentals/{id}/return`"],
    ["notification-service", "Consomme les événements et garde l'historique des notifications", "`GET /notifications`"],
], [3.6, 6.0, 7.0])
para("Exemple de location :")
code(['curl -X POST http://localhost:8090/rentals -H "Content-Type: application/json" \\',
      '  -d \'{"plateNumber":"11AA22","customerName":"Yacine","beginDate":"2027-01-10","endDate":"2027-01-15"}\'',
      '→ {"id":2,"plateNumber":"11AA22","totalPrice":500,"status":"ACTIVE", ...}'])

# ---------------- 3. Architecture ----------------
doc.add_heading("3. Architecture", level=1)
figure(os.path.join(ROOT, "rapport", "architecture.png"), "Architecture déployée dans le cluster", max_h=10)
bullet("**Point d'entrée unique** : la gateway Istio route `/cars`, `/rentals` et `/notifications` vers le bon service (`k8s/gateway.yaml`).")
bullet("**Communication synchrone (REST)** : rental-service appelle car-service pour vérifier la voiture et la marquer louée ou rendue.")
bullet("**Communication asynchrone (événements)** : rental-service pousse `RENTAL_CREATED` / `CAR_RETURNED` dans une liste Redis, notification-service les consomme.")
bullet("**Une base par service** (`cardb`, `rentaldb`, `notificationdb`) dans PostgreSQL : aucun service ne lit les données d'un autre.")
bullet("**Chaque pod contient deux conteneurs** (2/2) : l'application et le proxy Envoy d'Istio, qui chiffre et filtre le trafic.")

# ---------------- 4. Réalisation ----------------
doc.add_heading("4. Réalisation, palier par palier", level=1)

doc.add_heading("4.1 Un service conteneurisé et déployé (10/20)", level=2)
para("car-service est une application Spring Boot (REST + JPA). Le `Dockerfile` est en deux étapes : compilation Gradle "
     "dans une image JDK, puis exécution dans une image JRE plus légère. L'image est publiée sur Docker Hub "
     "(`yacinelo38/car-service`) puis déployée avec un **Deployment** et un **Service** Kubernetes (`car-service/k8s/car-service.yaml`).")
figure("01-k8s-car-service-pod.png", "Le pod car-service tourne dans minikube ; le Service est accessible par `kubectl port-forward`", max_h=5)

doc.add_heading("4.2 Gateway Istio (12/20)", level=2)
para("Istio est installé avec `istioctl install --set profile=demo` et l'injection automatique du proxy est activée sur le namespace. "
     "Une **Gateway** ouvre le port 80 du cluster et un **VirtualService** associe chaque préfixe d'URL à un service. "
     "Le Service car-service passe en `ClusterIP` : il n'est plus joignable que par la gateway.")
figure("02-gateway-istio-cars.png", "Requête `/cars` passant par la gateway Istio (port 8090 → 80 de l'ingress gateway)", max_h=11)
figure("03-istio-pods-2sur2-gateway.png", "Pod en 2/2 (application + proxy Istio), Gateway et VirtualService créés", max_h=6)

doc.add_heading("4.3 Deuxième service en REST (14/20)", level=2)
para("rental-service gère les locations. À la création, il interroge car-service (`GET /cars/{plaque}`), calcule le prix "
     "(nombre de jours × prix journalier), demande la location (`PUT /cars/{plaque}?rent=true`) puis enregistre la location. "
     "Dans Kubernetes il joint car-service par son nom DNS : `http://car-service:8080` (variable `CAR_SERVICE_URL`). "
     "Les erreurs de car-service sont traduites : voiture inconnue → 404, déjà louée → 409.")
figure("04-pods-car-et-rental.png", "Les deux services déployés", max_h=3.5)
figure("05-rentals-liste.png", "Liste des locations : prix calculé et statut (ACTIVE / RETURNED)", max_h=10)
figure(os.path.join(ROOT, "rapport", "fig-409-recadre.png"), "Relouer une voiture déjà louée est refusé (409 Conflict)", max_h=4)
figure("07-car-service-ferrari-louee.png", "car-service a bien été mis à jour par rental-service (`rented: true`)", max_h=8)

doc.add_heading("4.4 Troisième service : événements Redis", level=2)
para("Les événements échangés sont `RENTAL_CREATED` (location créée) et `CAR_RETURNED` (voiture rendue), au format JSON. "
     "**Émetteur** : rental-service les ajoute dans la liste Redis `rental-events` (`LPUSH`). "
     "**Récepteur** : notification-service lit la liste en boucle (`BRPOP` bloquant) et enregistre une notification lisible.")
para("Intérêt : rental-service n'attend pas notification-service. Si celui-ci est arrêté, les locations fonctionnent toujours "
     "et les événements restent dans Redis jusqu'à son redémarrage, comme le montrent les figures suivantes.")
figure("08-pods-4-services-redis.png", "Redis et notification-service ajoutés au cluster", max_h=3.5)
figure("09-notifications.png", "Notification produite à partir d'un événement", max_h=8)
figure(os.path.join(ROOT, "rapport", "fig-redis-recadre.png"), "notification-service arrêté : la location réussit et l'événement attend dans Redis (`LRANGE`)", max_h=5)
figure("11-notification-rattrapee.png", "Au redémarrage, l'événement est traité : `eventTime` 14:10:56, `receivedAt` 14:11:49", max_h=8)

doc.add_heading("4.5 Base de données PostgreSQL (16/20)", level=2)
para("Le développement s'est d'abord fait avec la base en mémoire H2 (toujours utilisée pour les tests). Dans le cluster, "
     "`k8s/postgres.yaml` déploie PostgreSQL avec :")
bullet("un **Secret** pour l'utilisateur et le mot de passe, injectés dans les services par variables d'environnement (créé par `kubectl create secret`, jamais commité dans Git) ;")
bullet("une **ConfigMap** contenant le script qui crée les trois bases au premier démarrage ;")
bullet("un **PersistentVolumeClaim** (1 Go) : les données survivent à la recréation des pods.")
para("Chaque service reçoit `DB_URL`, `DB_USER`, `DB_PASSWORD` et `DDL_AUTO=update` (Hibernate crée les tables sans les effacer).")
figure("12-pods-avec-postgres.png", "PostgreSQL ajouté au cluster", max_h=4)
figure("13-postgres-table-rental.png", "La location est stockée dans la table `rental` de la base `rentaldb`", max_h=4)
figure("15-pods-pendant-redemarrage.png", "Redémarrage volontaire de rental-service et PostgreSQL (`kubectl rollout restart`)", max_h=4)
figure("16-rentals-apres-redemarrage.png", "Après le redémarrage, la location est toujours présente", max_h=8)
figure("17-pods-tous-2sur2-apres-redemarrage.png", "Retour à la normale : Kubernetes a relancé seul rental-service, démarré avant la base", max_h=3.5)

doc.add_heading("4.6 Sécurisation du cluster (18/20)", level=2)
para("Nous avons mis en place cinq mesures de sécurité (fichiers dans `k8s/security/`) :")
table([
    ["Couche", "Mise en œuvre"],
    ["Conteneurs non-root", "Utilisateur dédié `app` (UID 10001) dans les Dockerfile ; `runAsNonRoot`, `allowPrivilegeEscalation: false`, capacités Linux supprimées"],
    ["RBAC Kubernetes", "Un ServiceAccount par service, **sans aucun droit** sur l'API et sans token monté ; un compte `developer-readonly` qui lit pods et logs mais pas les Secrets"],
    ["mTLS strict", "`PeerAuthentication` en mode `STRICT` : tout le trafic entre pods est chiffré, le trafic en clair est refusé"],
    ["Autorisations Istio", "`AuthorizationPolicy` : tout est refusé par défaut, puis seules les communications nécessaires sont autorisées (ex. seul rental-service peut faire `PUT /cars/*`)"],
    ["Registre d'images", "Connexion à Docker Hub par **Personal Access Token** limité aux dépôts, au lieu du mot de passe"],
], [3.6, 13.0])
figure("18-secu-put-direct-refuse.png", "Depuis l'extérieur, modifier une voiture sans passer par rental-service est refusé", max_h=2.5)
figure("19-secu-pirate-dans-maillage-403.png", "Un pod du maillage avec une identité non autorisée est refusé (403)", max_h=2)
figure("20-secu-pirate-hors-maillage-mtls.png", "Un pod hors du maillage, sans certificat mTLS, voit sa connexion coupée (curl code 56)", max_h=2.5)
figure("21-secu-rbac-can-i.png", "RBAC : rental-service ne peut rien faire sur l'API ; le développeur lit les pods mais pas les Secrets", max_h=3)
figure("22-secu-parcours-normal-ok.png", "Malgré ces règles, le parcours normal fonctionne toujours", max_h=8)
figure("23-dockerhub-login-token.png", "Connexion à Docker Hub avec un token d'accès", max_h=3.5)
figure("24-dockerhub-token-liste.png", "Token « Repo Read & Write » ; sa date de dernière utilisation correspond à la connexion", max_h=2.5)

# ---------------- 5. Difficultés ----------------
doc.add_heading("5. Difficultés rencontrées", level=1)
table([
    ["Problème", "Cause", "Solution"],
    ["Cluster saturé (3,8 Go / 3,9 Go), API Kubernetes injoignable", "Sans limite, chaque JVM réservait une grande partie de la mémoire du nœud", "Limites `resources` sur chaque pod et `-XX:MaxRAMPercentage=70` : ~2,3 Go utilisés"],
    ["Données perdues à chaque redémarrage", "Base H2 en mémoire", "PostgreSQL avec volume persistant"],
    ["Erreurs 503 juste après un déploiement", "Kubernetes envoyait du trafic avant la fin du démarrage de Spring", "`readinessProbe` sur chaque service"],
    ["Nouvelle image non prise en compte", "Même tag réutilisé : minikube gardait l'image en cache", "Un nouveau numéro de version à chaque changement d'image"],
], [5.0, 5.6, 6.0])

# ---------------- 6. Lancer ----------------
doc.add_heading("6. Lancer le projet", level=1)
para("Le fichier `README.md` du dépôt détaille chaque étape. En résumé :").paragraph_format.keep_with_next = True
code(["minikube start --driver=docker",
      "istioctl install --set profile=demo -y",
      "kubectl label namespace default istio-injection=enabled",
      "kubectl create secret generic postgres-credentials --from-literal=username=carrental \\",
      "  --from-literal=password=\"$(openssl rand -hex 12)\"     # mot de passe hors du dépôt",
      "kubectl apply -f k8s/security/rbac.yaml -f k8s/postgres.yaml -f k8s/redis.yaml",
      "kubectl apply -f car-service/k8s/ -f rental-service/k8s/ -f notification-service/k8s/",
      "kubectl apply -f k8s/gateway.yaml -f k8s/security/mtls.yaml -f k8s/security/authorization.yaml",
      "kubectl -n istio-system port-forward svc/istio-ingressgateway 8090:80",
      "# puis http://localhost:8090/cars, /rentals, /notifications"])

# ---------------- 7. Suite ----------------
doc.add_heading("7. Suite prévue", level=1)
bullet("**gRPC** entre rental-service et car-service (bonus du sujet).")
bullet("**Interface web** pour louer une voiture depuis le navigateur.")

# ---------------- 8. Google Labs ----------------
doc.add_heading("8. Activité Google Labs", level=1)
para("[[Insérer ici les captures individuelles de l'activité Google Labs de chaque membre du binôme (page Activité du profil).]]")

doc.save(OUT)
print(OUT, fig[0], "figures")
