import numpy as np
import matplotlib.pyplot as plt
import matplotlib.animation as animation

# --- SCELTA DEL MODELLO (Input utente) ---
print("=== SIMULATORE DI CADUTA LIBERA NEL CENTRO DELLA TERRA ===")
print("Scegli il modello di densità e gravità:")
print("1: Modello Ideale (Densità Uniforme - Teoria Lineare)")
print("2: Modello Reale (Mantello leggero, Nucleo denso - Teoria Non Lineare)")
scelta = input("Inserisci 1 o 2 e premi Invio: ")

if scelta not in ['1', '2']:
    print("Scelta non riconosciuta. Uso il Modello Ideale di default.")
    scelta = '1'

# --- PARAMETRI FISICI ---
R = 6371000        # Raggio della Terra (m)
R_core = 3480000   # Confine Mantello-Nucleo (m)
g0 = 9.81          # Gravità in superficie (m/s²)
g_core = 10.7      # Gravità massima al confine del nucleo (m/s²)

def get_gravity(y):
    """Calcola l'accelerazione di gravità a una data distanza y dal centro."""
    r = abs(y)
    if scelta == '1':
        # Modello Lineare (Ideale)
        g = g0 * (r / R)
    else:
        # Modello Non Lineare (Reale approssimato - PREM)
        if r <= R_core:
            g = g_core * (r / R_core)
        else:
            g = g_core - (g_core - g0) * (r - R_core) / (R - R_core)
    
    # L'accelerazione tira sempre verso il centro
    return -g if y > 0 else g if y < 0 else 0

# --- MOTORE FISICO (Integrazione Numerica di Eulero-Cromer) ---
dt = 2.0  # Calcoliamo la fisica ogni 2 secondi di simulazione
y_current = R
v_current = 0.0
t_current = 0.0

y_data, v_data, t_data, g_data = [], [], [], []

print("Calcolo della traiettoria in corso. Attendere...")

# Simuliamo il viaggio finché non arriviamo esattamente dall'altra parte
while y_current > -R:
    y_data.append(y_current)
    v_data.append(v_current)
    t_data.append(t_current)
    g_data.append(abs(get_gravity(y_current)))
    
    # Calcola l'accelerazione attuale
    a = get_gravity(y_current)
    # Aggiorna velocità e poi posizione
    v_current += a * dt
    y_current += v_current * dt
    t_current += dt

# Assicuriamoci che l'ultimo frame sia fermo in superficie
y_data.append(-R)
v_data.append(0)
t_data.append(t_current)
g_data.append(g0)

# Prendiamo un frame ogni 15 per rendere l'animazione riproducibile a schermo fluido
step = max(1, len(y_data) // 300)
y_anim, v_anim, t_anim, g_anim = y_data[::step], v_data[::step], t_data[::step], g_data[::step]

# --- SETUP GRAFICO ---
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 7))
titolo_finestra = "Teoria Lineare (Ideale)" if scelta == '1' else "Teoria Non Lineare (Reale)"
fig.canvas.manager.set_window_title(f"Simulatore - {titolo_finestra}")

# 1. Grafico Animazione Tunnel
ax1.set_xlim(-R*1.5, R*1.5)
ax1.set_ylim(-R*1.5, R*1.5)
ax1.set_aspect('equal')
ax1.axis('off')
ax1.set_title(f"La Caduta: {titolo_finestra}", fontsize=14, fontweight='bold')

earth = plt.Circle((0, 0), R, color='#87CEEB', alpha=0.5, label="Mantello")
core = plt.Circle((0, 0), R_core, color='#FFA500', alpha=0.6, label="Nucleo (Denso)")
ax1.add_patch(earth)
ax1.add_patch(core)
ax1.plot([0, 0], [-R, R], color='black', lw=2, linestyle='--')

particle, = ax1.plot([], [], 'ro', markersize=12, label="Tu")
data_text = ax1.text(-R*1.4, R*1.1, '', fontsize=11, bbox=dict(facecolor='white', alpha=0.9))
ax1.legend(loc="lower right")

# 2. Grafico Linea Gravità
ax2.set_xlim(0, R/1000)
ax2.set_ylim(0, 12)
ax2.set_xlabel('Distanza dal centro (km)', fontsize=12)
ax2.set_ylabel('Gravità Locale (m/s²)', fontsize=12)
ax2.set_title('Profilo di Gravità in Tempo Reale', fontsize=14, fontweight='bold')
ax2.grid(True, linestyle=':', alpha=0.7)

# Disegna la curva del modello scelto come riferimento visivo
r_plot = np.linspace(0, R, 100)
g_plot = [abs(get_gravity(y)) for y in r_plot]
ax2.plot(r_plot/1000, g_plot, 'b-' if scelta == '1' else 'r-', lw=3, alpha=0.7)

graph_point, = ax2.plot([], [], 'ko', markersize=10, markerfacecolor='yellow')

# --- LOGICA DI ANIMAZIONE ---
def init():
    particle.set_data([], [])
    graph_point.set_data([], [])
    data_text.set_text('')
    return particle, graph_point, data_text

def animate(i):
    particle.set_data([0], [y_anim[i]])
    
    dist_km = abs(y_anim[i]) / 1000
    graph_point.set_data([dist_km], [g_anim[i]])
    
    v_kmh = abs(v_anim[i]) * 3.6
    mins = t_anim[i] / 60
    
    testo = (f"Tempo Trascorso: {mins:.1f} min\n"
             f"Velocità Attuale: {v_kmh:,.0f} km/h\n"
             f"Forza di Gravità: {g_anim[i]:.2f} m/s²")
    data_text.set_text(testo)
    
    return particle, graph_point, data_text

ani = animation.FuncAnimation(fig, animate, frames=len(y_anim), init_func=init, blit=True, interval=30)
plt.tight_layout()
plt.show()