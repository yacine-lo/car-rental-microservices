import math, sys
from PIL import Image, ImageDraw, ImageFont
out = sys.argv[1]
W, H = 2000, 1150
img = Image.new("RGB", (W, H), "white")
d = ImageDraw.Draw(img)
F = "/System/Library/Fonts/Supplemental/"
f_title = ImageFont.truetype(F + "Arial Bold.ttf", 34)
f_box = ImageFont.truetype(F + "Arial Bold.ttf", 30)
f_small = ImageFont.truetype(F + "Arial.ttf", 23)
f_lbl = ImageFont.truetype(F + "Arial.ttf", 24)

def box(x1, y1, x2, y2, title, sub, fill, outline):
    d.rounded_rectangle((x1, y1, x2, y2), 18, fill=fill, outline=outline, width=4)
    cx = (x1 + x2) / 2
    lines = [(title, f_box, "#1a1a1a")] + [(s, f_small, "#333333") for s in sub]
    hs = [d.textbbox((0, 0), t, font=f)[3] for t, f, _ in lines]
    total = sum(hs) + 10 * (len(lines) - 1)
    y = (y1 + y2) / 2 - total / 2
    for (t, f, c), h in zip(lines, hs):
        w = d.textlength(t, font=f)
        d.text((cx - w / 2, y), t, font=f, fill=c)
        y += h + 10

def arrow(p1, p2, label=None, color="#444444", off=(0, -32), dash=False):
    x1, y1 = p1; x2, y2 = p2
    if dash:
        n = int(math.hypot(x2 - x1, y2 - y1) // 18)
        for i in range(0, n, 2):
            a, b = i / n, min((i + 1) / n, 1)
            d.line((x1 + (x2 - x1) * a, y1 + (y2 - y1) * a, x1 + (x2 - x1) * b, y1 + (y2 - y1) * b), fill=color, width=4)
    else:
        d.line((x1, y1, x2, y2), fill=color, width=4)
    ang = math.atan2(y2 - y1, x2 - x1)
    L = 22
    pts = [(x2, y2), (x2 - L * math.cos(ang - 0.4), y2 - L * math.sin(ang - 0.4)), (x2 - L * math.cos(ang + 0.4), y2 - L * math.sin(ang + 0.4))]
    d.polygon(pts, fill=color)
    if label:
        mx, my = (x1 + x2) / 2 + off[0], (y1 + y2) / 2 + off[1]
        w = d.textlength(label, font=f_lbl)
        d.rectangle((mx - w / 2 - 6, my - 2, mx + w / 2 + 6, my + 28), fill="white")
        d.text((mx - w / 2, my), label, font=f_lbl, fill=color)

# Cluster
d.rounded_rectangle((320, 60, 1960, 1110), 28, fill="#f6f8fb", outline="#7a8aa0", width=4)
d.text((350, 78), "Cluster Kubernetes (minikube) – namespace default – Istio mTLS STRICT", font=f_title, fill="#2d3e55")

BLUE, BLUE_O = "#dceafe", "#2f6fd6"
box(40, 470, 270, 600, "Client", ["navigateur / curl"], "#eeeeee", "#777777")
box(380, 450, 650, 610, "Istio Gateway", ["port 80", "(Ingress)"], "#ece3fb", "#7a4fc9")
box(840, 150, 1200, 300, "car-service", ["voitures – REST + JPA"], BLUE, BLUE_O)
box(840, 460, 1200, 620, "rental-service", ["locations – REST + JPA", "émetteur d'événements"], BLUE, BLUE_O)
box(840, 820, 1200, 980, "notification-service", ["récepteur d'événements", "REST + JPA"], BLUE, BLUE_O)
box(1650, 150, 1920, 980, "PostgreSQL", ["une base par service :", "cardb", "rentaldb", "notificationdb", "", "disque persistant", "(PVC 1 Go)"], "#dff3e4", "#2e8b57")
box(1290, 690, 1560, 840, "Redis", ["liste", "« rental-events »"], "#fde8d7", "#d2691e")

arrow((270, 535), (380, 535))
arrow((650, 490), (840, 230), "/cars (GET)", off=(-30, -30))
arrow((650, 535), (840, 540), "/rentals", off=(0, -36))
arrow((650, 580), (840, 890), "/notifications", off=(-40, 10))
arrow((1020, 460), (1020, 300), "REST GET / PUT", color="#2f6fd6", off=(115, -14))
arrow((1200, 590), (1290, 735), "LPUSH", color="#d2691e", off=(-55, -20))
arrow((1290, 800), (1200, 900), "BRPOP", color="#d2691e", off=(70, 5))
for y in (225, 505, 940):
    arrow((1200, y), (1650, y), "JDBC", color="#2e8b57", dash=True, off=(0, -34))

d.text((350, 1050), "Chaque pod = application + proxy Istio (2/2). Les appels entre pods sont chiffrés (mTLS) et filtrés par des AuthorizationPolicy.", font=f_small, fill="#2d3e55")
img.save(out)
