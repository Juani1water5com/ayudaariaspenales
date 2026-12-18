"""
AYUDÁ A ARIAS A NO ATAJAR PENALES
---------------------------------
Sos Gabriel Arias, arquero de Racing (#21). Tu misión: NO atajar ningún penal.
Cada gol que te hacen suma puntos. Cada penal que atajás te baja puntos.
Si atajás 3, se termina el partido (nadie te va a creer que sos Arias).

Controles:
  ← / →   moverse
  ↓       agacharse (las pelotas altas te pasan por arriba)
  ESPACIO empezar / reiniciar
  ESC     salir

Solo necesita Python 3 (usa tkinter, que viene incluido).
"""

import random
import tkinter as tk

ANCHO, ALTO = 800, 600
FPS_MS = 16

# Arco
ARCO_IZQ, ARCO_DER = 170, 630
TRAVESANO, LINEA = 110, 330

# Arias
ARIAS_ANCHO = 56
ARIAS_ALTO = 120
ARIAS_ALTO_AGACHADO = 62
ARIAS_VEL = 7

PUNTOS_GOL = 100
PUNTOS_ATAJADA = -250
MAX_ATAJADAS = 3

MSG_GOL = [
    "¡GOOOL! Arias ni se enteró",
    "¡Fiel a su estilo!",
    "¡Gol! La hinchada ya lo sabía",
    "¡Adentro! Arias saluda a la tribuna",
    "¡Gol! Ni lo vio pasar",
    "¡Clásico de Arias!",
]
MSG_ATAJADA = [
    "¡¿QUÉ HACÉS ATAJANDO?!",
    "¡Atajaste! Eso no es de Arias",
    "¡NOOO! ¡Era gol!",
    "¿Quién sos? ¿Dibu?",
    "¡Atajada! Te bajan puntos",
]
MSG_AFUERA = [
    "Afuera... ni el pateador quiso",
    "¡Al tercer anillo!",
    "Se fue desviada",
]


class Juego:
    def __init__(self, root):
        self.root = root
        self.cv = tk.Canvas(root, width=ANCHO, height=ALTO, bg="#2e8b3a",
                            highlightthickness=0)
        self.cv.pack()
        self.teclas = set()
        root.bind("<KeyPress>", self.tecla_abajo)
        root.bind("<KeyRelease>", self.tecla_arriba)
        self.record = 0
        self.estado = "inicio"
        self.reiniciar()
        self.loop()

    # ---------------------------------------------------------------- estado
    def reiniciar(self):
        self.puntos = 0
        self.atajadas = 0
        self.goles = 0
        self.racha = 0
        self.penales = 0
        self.arias_x = ANCHO / 2
        self.agachado = False
        self.pelota = None
        self.mensaje = ""
        self.msg_color = "white"
        self.msg_timer = 0
        self.espera = 60  # frames hasta el próximo penal

    def nuevo_penal(self):
        self.penales += 1
        r = random.random()
        if r < 0.45:
            # le patea directo a Arias: hay que esquivarla
            tx = self.arias_x + random.uniform(-15, 15)
        elif r < 0.92:
            tx = random.uniform(ARCO_IZQ + 20, ARCO_DER - 20)
        else:
            # afuera
            tx = random.choice([ARCO_IZQ - 60, ARCO_DER + 60])
        alta = random.random() < 0.35
        ty = (random.uniform(TRAVESANO + 25, LINEA - ARIAS_ALTO_AGACHADO - 18)
              if alta else random.uniform(LINEA - 50, LINEA - 15))
        # cada vez más rápido
        dur = max(28, 75 - self.penales * 2)
        self.pelota = {"x0": ANCHO / 2, "y0": 540, "tx": tx, "ty": ty,
                       "t": 0, "dur": dur, "aviso": 35}

    # ---------------------------------------------------------------- input
    def tecla_abajo(self, e):
        k = e.keysym
        self.teclas.add(k)
        if k == "Escape":
            self.root.destroy()
        elif k == "space" and self.estado in ("inicio", "fin"):
            self.reiniciar()
            self.estado = "jugando"

    def tecla_arriba(self, e):
        self.teclas.discard(e.keysym)

    # ---------------------------------------------------------------- lógica
    def actualizar(self):
        if self.estado != "jugando":
            return
        if "Left" in self.teclas:
            self.arias_x -= ARIAS_VEL
        if "Right" in self.teclas:
            self.arias_x += ARIAS_VEL
        self.arias_x = max(ARCO_IZQ + ARIAS_ANCHO / 2,
                           min(ARCO_DER - ARIAS_ANCHO / 2, self.arias_x))
        self.agachado = "Down" in self.teclas

        if self.msg_timer > 0:
            self.msg_timer -= 1

        if self.pelota is None:
            self.espera -= 1
            if self.espera <= 0:
                self.nuevo_penal()
            return

        p = self.pelota
        if p["aviso"] > 0:          # el pateador toma carrera
            p["aviso"] -= 1
            return
        p["t"] += 1
        if p["t"] >= p["dur"]:
            self.resolver()

    def caja_arias(self):
        alto = ARIAS_ALTO_AGACHADO if self.agachado else ARIAS_ALTO
        return (self.arias_x - ARIAS_ANCHO / 2 - 8, LINEA - alto,
                self.arias_x + ARIAS_ANCHO / 2 + 8, LINEA)

    def resolver(self):
        p = self.pelota
        x, y = p["tx"], p["ty"]
        x1, y1, x2, y2 = self.caja_arias()
        radio = 10
        if not (ARCO_IZQ < x < ARCO_DER):
            self.decir(random.choice(MSG_AFUERA), "#dddddd")
            self.racha = 0
        elif x1 - radio < x < x2 + radio and y1 - radio < y < y2 + radio:
            self.atajadas += 1
            self.racha = 0
            self.puntos += PUNTOS_ATAJADA
            self.decir(random.choice(MSG_ATAJADA) + f"  ({PUNTOS_ATAJADA})",
                       "#ff4040")
            if self.atajadas >= MAX_ATAJADAS:
                self.estado = "fin"
                self.record = max(self.record, self.puntos)
        else:
            self.goles += 1
            self.racha += 1
            bonus = PUNTOS_GOL * self.racha
            self.puntos += bonus
            self.decir(random.choice(MSG_GOL) + f"  (+{bonus})", "#7dff7d")
            self.record = max(self.record, self.puntos)
        self.pelota = None
        self.espera = 45

    def decir(self, txt, color):
        self.mensaje, self.msg_color, self.msg_timer = txt, color, 70

    # ---------------------------------------------------------------- dibujo
    def dibujar(self):
        c = self.cv
        c.delete("all")
        # césped a rayas
        for i in range(0, ALTO, 50):
            c.create_rectangle(0, i, ANCHO, i + 25, fill="#33993f", width=0)
        # tribuna
        c.create_rectangle(0, 0, ANCHO, 70, fill="#1a1a2e", width=0)
        for i in range(0, ANCHO, 24):
            c.create_rectangle(i, 0, i + 12, 70, fill="#6cace4", width=0)
        c.create_text(ANCHO / 2, 35, text="RACING CLUB  ·  LA ACADEMIA",
                      fill="white", font=("Helvetica", 18, "bold"))
        # área y punto penal
        c.create_line(60, LINEA, ANCHO - 60, LINEA, fill="white", width=3)
        c.create_line(60, LINEA, 20, ALTO, fill="white", width=3)
        c.create_line(ANCHO - 60, LINEA, ANCHO - 20, ALTO, fill="white",
                      width=3)
        c.create_oval(ANCHO / 2 - 5, 535, ANCHO / 2 + 5, 545, fill="white",
                      width=0)
        # red
        for x in range(ARCO_IZQ, ARCO_DER + 1, 20):
            c.create_line(x, TRAVESANO, x, LINEA, fill="#cfcfcf")
        for y in range(TRAVESANO, LINEA + 1, 20):
            c.create_line(ARCO_IZQ, y, ARCO_DER, y, fill="#cfcfcf")
        # palos
        c.create_line(ARCO_IZQ, LINEA, ARCO_IZQ, TRAVESANO, ARCO_DER,
                      TRAVESANO, ARCO_DER, LINEA, fill="white", width=8)

        self.dibujar_arias()
        self.dibujar_pateador_y_pelota()
        self.dibujar_hud()

        if self.estado == "inicio":
            self.cartel("AYUDÁ A ARIAS A NO ATAJAR PENALES",
                        "Cada gol suma. Cada atajada RESTA.\n"
                        "← → moverse   ↓ agacharse\n\n"
                        "ESPACIO para empezar")
        elif self.estado == "fin":
            self.cartel("¡ATAJASTE 3 PENALES!",
                        "Racing pidió el ADN: no sos Arias.\n"
                        f"Puntos: {self.puntos}   Goles recibidos: "
                        f"{self.goles}\nRécord: {self.record}\n\n"
                        "ESPACIO para jugar de nuevo")

    def dibujar_arias(self):
        c = self.cv
        x = self.arias_x
        alto = ARIAS_ALTO_AGACHADO if self.agachado else ARIAS_ALTO
        base = LINEA
        top = base - alto
        cabeza = 22
        # piernas
        c.create_rectangle(x - 18, base - alto * 0.35, x - 4, base,
                           fill="#111", width=0)
        c.create_rectangle(x + 4, base - alto * 0.35, x + 18, base,
                           fill="#111", width=0)
        # camiseta (arquero: buzo amarillo flúo)
        cuerpo_top = top + cabeza
        c.create_rectangle(x - ARIAS_ANCHO / 2, cuerpo_top,
                           x + ARIAS_ANCHO / 2, base - alto * 0.33,
                           fill="#e6ff2e", outline="#333", width=2)
        c.create_text(x, (cuerpo_top + base - alto * 0.33) / 2, text="21",
                      font=("Helvetica", 16 if not self.agachado else 11,
                            "bold"), fill="#1b3a8a")
        # brazos (relajados, como corresponde)
        c.create_line(x - ARIAS_ANCHO / 2, cuerpo_top + 8, x - 38,
                      cuerpo_top + 30, fill="#e6ff2e", width=9)
        c.create_line(x + ARIAS_ANCHO / 2, cuerpo_top + 8, x + 38,
                      cuerpo_top + 30, fill="#e6ff2e", width=9)
        for gx in (x - 40, x + 40):
            c.create_oval(gx - 7, cuerpo_top + 25, gx + 7, cuerpo_top + 39,
                          fill="white", outline="#333")
        # cabeza
        c.create_oval(x - cabeza / 2, top, x + cabeza / 2, top + cabeza,
                      fill="#e0ac69", outline="#333")
        c.create_text(x, base + 14, text="ARIAS", fill="white",
                      font=("Helvetica", 10, "bold"))

    def dibujar_pateador_y_pelota(self):
        c = self.cv
        p = self.pelota
        # pateador (camiseta rival, roja)
        px, py = ANCHO / 2 - 40, 520
        if p and p["aviso"] > 0:
            px -= p["aviso"] * 1.2  # toma carrera
        c.create_oval(px - 10, py - 60, px + 10, py - 40, fill="#e0ac69")
        c.create_rectangle(px - 15, py - 40, px + 15, py, fill="#c0392b",
                           width=0)
        c.create_rectangle(px - 12, py, px - 3, py + 30, fill="#222", width=0)
        c.create_rectangle(px + 3, py, px + 12, py + 30, fill="#222", width=0)

        if p is None:
            c.create_oval(ANCHO / 2 - 12, 528, ANCHO / 2 + 12, 552,
                          fill="white", outline="black", width=2)
            return
        if p["aviso"] > 0:
            # mira: dónde va a patear (para que puedas "esquivar")
            r = 14
            c.create_oval(p["tx"] - r, p["ty"] - r, p["tx"] + r, p["ty"] + r,
                          outline="#ff3030", width=2, dash=(4, 3))
            c.create_oval(ANCHO / 2 - 12, 528, ANCHO / 2 + 12, 552,
                          fill="white", outline="black", width=2)
            return
        t = p["t"] / p["dur"]
        x = p["x0"] + (p["tx"] - p["x0"]) * t
        y = p["y0"] + (p["ty"] - p["y0"]) * t - 60 * t * (1 - t)
        r = 12 - 4 * t
        c.create_oval(x - r + 4, y - r + 6, x + r + 4, y + r + 6,
                      fill="#226b2c", width=0)  # sombra
        c.create_oval(x - r, y - r, x + r, y + r, fill="white",
                      outline="black", width=2)
        c.create_oval(x - r / 3, y - r / 3, x + r / 3, y + r / 3,
                      fill="black", width=0)

    def dibujar_hud(self):
        c = self.cv
        c.create_rectangle(0, ALTO - 40, ANCHO, ALTO, fill="#0d1b2a",
                           width=0)
        c.create_text(15, ALTO - 20, anchor="w", fill="white",
                      font=("Helvetica", 14, "bold"),
                      text=f"PUNTOS: {self.puntos}")
        c.create_text(220, ALTO - 20, anchor="w", fill="#7dff7d",
                      font=("Helvetica", 13), text=f"Goles: {self.goles}")
        c.create_text(340, ALTO - 20, anchor="w", fill="#ffd166",
                      font=("Helvetica", 13), text=f"Racha: x{self.racha}")
        c.create_text(470, ALTO - 20, anchor="w", fill="#ff6060",
                      font=("Helvetica", 13, "bold"),
                      text="Atajadas: " + "🧤" * self.atajadas
                      + "·" * (MAX_ATAJADAS - self.atajadas))
        c.create_text(ANCHO - 15, ALTO - 20, anchor="e", fill="#aaa",
                      font=("Helvetica", 12), text=f"Récord: {self.record}")
        if self.msg_timer > 0 and self.estado == "jugando":
            c.create_text(ANCHO / 2 + 2, 402, text=self.mensaje, fill="black",
                          font=("Helvetica", 24, "bold"))
            c.create_text(ANCHO / 2, 400, text=self.mensaje,
                          fill=self.msg_color,
                          font=("Helvetica", 24, "bold"))

    def cartel(self, titulo, texto):
        c = self.cv
        c.create_rectangle(100, 150, ANCHO - 100, 470, fill="#0d1b2a",
                           outline="#6cace4", width=4)
        c.create_text(ANCHO / 2, 195, text=titulo, fill="#6cace4",
                      font=("Helvetica", 22, "bold"))
        c.create_text(ANCHO / 2, 330, text=texto, fill="white",
                      font=("Helvetica", 16), justify="center")

    # ---------------------------------------------------------------- loop
    def loop(self):
        self.actualizar()
        self.dibujar()
        self.root.after(FPS_MS, self.loop)


if __name__ == "__main__":
    root = tk.Tk()
    root.title("Ayudá a Arias a no atajar penales")
    root.resizable(False, False)
    Juego(root)
    root.mainloop()
