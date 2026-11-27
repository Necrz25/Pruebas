<<<<<<< HEAD
import heapq

import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd
import streamlit as st
from matplotlib.patches import Patch


# ============================================================
# 1) A* (adaptado para la demo: parámetro opcional 'traza',
#    contador incrementado tras el append, .get con valor 0)
# ============================================================
def a_star(grafo, origen, destino, heuristica, traza=None):
    abiertos = []
    cerrados = set()
    g = {origen: 0}
    padres = {}
    expandidas = []
    encontrado = False
    contador = 0
    f = {}
    f[origen] = g[origen] + heuristica.get(origen, 0)
    heapq.heappush(abiertos, (f[origen], origen))

    while abiertos and not encontrado:
        f_actual, actual = heapq.heappop(abiertos)
        if actual not in cerrados:
            cerrados.add(actual)
            expandidas.append({
                'estacion': actual, 'f': f_actual,
                'g': g[actual], 'h': heuristica.get(actual, 0),
                'orden': contador,
            })
            contador = contador + 1

            if actual == destino:
                encontrado = True
            else:
                for vecino, coste in grafo[actual].items():
                    nuevo_g = g[actual] + coste
                    if nuevo_g < g.get(vecino, float('inf')):
                        padres[vecino] = actual
                        g[vecino] = nuevo_g
                        f[vecino] = nuevo_g + heuristica.get(vecino, 0)
                        heapq.heappush(abiertos, (f[vecino], vecino))

            if traza is not None:
                traza.append({
                    'g': dict(g),
                    'abiertos': sorted((fv, n) for fv, n in abiertos
                                       if n not in cerrados and fv == f[n]),
                })

    ruta = []
    if encontrado:
        nodo = destino
        ruta.append(nodo)
        while nodo in padres:
            nodo = padres[nodo]
            ruta.append(nodo)
        ruta.reverse()
        coste_total = g[destino]
    else:
        coste_total = float('inf')

    return ruta, coste_total, expandidas


# ============================================================
# 2) EJEMPLOS
# ============================================================
EJEMPLO_BASICO = {
    'titulo': '📘 Ejemplo 1 · 5 estaciones',
    'descripcion': ('Grafo pequeño para ver la mecánica de A*: la cola de '
                    'prioridad, cómo se descartan candidatos con f alto y '
                    'cómo se reconstruye la ruta.'),
    'es_ejercicio': True,
    'pista': ('Orden de expansión: A → B → C → E. Ruta óptima: A→B→C→E, '
              'coste 8. En el paso de B, C entra en la abierta con f=7 '
              '(mejora desde f=8 del camino A→C directo). D nunca llega a '
              'ser el mínimo (f=9) y se queda sin expandir.'),
    'pos': {'A': (0, 1), 'B': (1.5, 2), 'C': (3, 1), 'D': (1.5, 0), 'E': (4.5, 1)},
    'origen': 'A', 'destino': 'E',
    'aristas': {('A', 'B'): 2, ('A', 'C'): 4, ('A', 'D'): 3,
                ('B', 'C'): 1, ('C', 'E'): 5, ('D', 'E'): 7},
    'heuristica': {'A': 7, 'B': 5, 'C': 4, 'D': 6, 'E': 0},
}

EJEMPLO_DIFICIL = {
    'titulo': '🎯 Ejemplo 2 · 7 estaciones (para la presentación)',
    'descripcion': ('Tres rutas alternativas entre S y G. La superior parece '
                    'directa, pero su último tramo (X→G) es muy caro. La '
                    'inferior es más larga pero mucho más barata. La central '
                    'es un distractor. Observa cómo A* cambia de idea a mitad de camino.'),
    'es_ejercicio': False,
    'pista': ('Orden de expansión: S → A → X → B → Y → Z → G. '
              'Ojo: X ofrece a G un camino caro (g=23), pero A* no lo cierra '
              'porque antes aparecen Y y Z con f=13 (menor que 14). '
              'Cuando Y se expande, mejora el camino a G a g=14. Cuando Z se '
              'expande después (f=13 < 14), su arista a G da g=17, que NO '
              'mejora el 14 → se descarta. A* expande TODOS los nodos con '
              'f menor que el coste óptimo (14), aunque al final no formen '
              'parte de la ruta. Ruta óptima: S→B→Y→G, coste 14.'),
    'pos': {
        'S': (0, 0),
        'A': (3, 2.2), 'X': (7, 2.2),
        'B': (3, -2.2), 'Y': (7, -2.2),
        'Z': (5, 0),
        'G': (10, 0),
    },
    'origen': 'S', 'destino': 'G',
    'aristas': {
        ('S', 'A'): 5, ('A', 'X'): 3, ('X', 'G'): 15,
        ('S', 'B'): 4, ('B', 'Y'): 5, ('Y', 'G'): 5,
        ('S', 'Z'): 5, ('Z', 'G'): 12,
    },
    'heuristica': {'S': 12, 'A': 7, 'X': 4, 'B': 9, 'Y': 4, 'Z': 8, 'G': 0},
}

EJEMPLOS = {'basico': EJEMPLO_BASICO, 'dificil': EJEMPLO_DIFICIL}


# ============================================================
# 3) AUXILIARES
# ============================================================
def violaciones_consistencia(grafo, h, tol=1e-9):
    return [(u, v) for u in grafo for v, c in grafo[u].items()
            if h[u] > c + h[v] + tol]


COLOR_SIN_VISITAR = '#e9ecef'
COLOR_CANDIDATO = '#ffd166'
COLOR_EXPANDIDO = '#8fb8de'
COLOR_ULTIMO = '#e76f51'
COLOR_ORIGEN = '#264653'
COLOR_DESTINO = '#2a9d8f'


def dibujar_grafo(ejemplo, h, g_act, expandidos, nodo_actual, candidatos, ruta_final):
    pos = ejemplo['pos']
    aristas = ejemplo['aristas']
    origen, destino = ejemplo['origen'], ejemplo['destino']

    G = nx.Graph()
    G.add_nodes_from(pos)
    G.add_edges_from(aristas)

    colores, bordes, grosores, etiquetas = [], [], [], {}
    for n in G.nodes:
        if n == nodo_actual:
            colores.append(COLOR_ULTIMO)
        elif n in expandidos:
            colores.append(COLOR_EXPANDIDO)
        elif n in candidatos:
            colores.append(COLOR_CANDIDATO)
        else:
            colores.append(COLOR_SIN_VISITAR)

        if n == origen:
            bordes.append(COLOR_ORIGEN); grosores.append(4)
        elif n == destino:
            bordes.append(COLOR_DESTINO); grosores.append(4)
        else:
            bordes.append('#555555'); grosores.append(1)

        if n in g_act:
            etiquetas[n] = f"{n}\ng={g_act[n]}  h={h[n]}\nf={g_act[n] + h[n]}"
        else:
            etiquetas[n] = f"{n}\nh={h[n]}"

    aristas_ruta = {frozenset(p) for p in zip(ruta_final, ruta_final[1:])}
    colores_arista = [COLOR_ULTIMO if frozenset(e) in aristas_ruta else '#9a9a9a'
                      for e in G.edges]
    anchos_arista = [4 if frozenset(e) in aristas_ruta else 1.5 for e in G.edges]

    fig, ax = plt.subplots(figsize=(10, 6))
    fig.patch.set_facecolor('white')
    nx.draw_networkx_edges(G, pos, ax=ax, edge_color=colores_arista, width=anchos_arista)
    nx.draw_networkx_nodes(G, pos, ax=ax, node_color=colores, node_size=5600,
                           edgecolors=bordes, linewidths=grosores)
    nx.draw_networkx_labels(G, pos, labels=etiquetas, ax=ax, font_size=11)
    nx.draw_networkx_edge_labels(
        G, pos, ax=ax, font_size=11, rotate=False,
        edge_labels={e: f"{aristas.get(e, aristas.get(e[::-1]))} min" for e in G.edges},
        bbox=dict(boxstyle='round,pad=0.2', fc='white', ec='none', alpha=0.9))

    leyenda = [
        Patch(facecolor=COLOR_ULTIMO, edgecolor='#555', label='último expandido'),
        Patch(facecolor=COLOR_EXPANDIDO, edgecolor='#555', label='ya expandido'),
        Patch(facecolor=COLOR_CANDIDATO, edgecolor='#555', label='candidato'),
        Patch(facecolor=COLOR_SIN_VISITAR, edgecolor='#555', label='sin visitar'),
        Patch(facecolor='white', edgecolor=COLOR_ORIGEN, linewidth=3, label='origen'),
        Patch(facecolor='white', edgecolor=COLOR_DESTINO, linewidth=3, label='destino'),
    ]
    ax.legend(handles=leyenda, loc='upper center', bbox_to_anchor=(0.5, 0.0),
              ncol=3, fontsize=10, frameon=False)
    ax.margins(0.14)
    ax.axis('off')
    fig.tight_layout()
    return fig


# ============================================================
# 4) INTERFAZ
# ============================================================
st.set_page_config(page_title="A* paso a paso", page_icon="🧭", layout="wide")
st.title("A* paso a paso")
st.caption("En cada paso A* expande el candidato con menor f = g + h. "
           "Pulsa «Siguiente» para ver qué candidato gana y por qué.")

# ---- selector de ejemplo ----
st.sidebar.header("Configuración")
ejemplo_key = st.sidebar.radio(
    "Ejemplo", options=list(EJEMPLOS.keys()),
    format_func=lambda k: EJEMPLOS[k]['titulo'])

ej = EJEMPLOS[ejemplo_key]
es_ejercicio = ej.get('es_ejercicio', False)

grafo = {n: {} for n in ej['pos']}
for (a, b), c in ej['aristas'].items():
    grafo[a][b] = c
    grafo[b][a] = c

origen, destino = ej['origen'], ej['destino']
heuristica = ej['heuristica']

st.sidebar.markdown(f"**Origen:** `{origen}` · **Destino:** `{destino}`")
st.sidebar.markdown(f"**Estaciones:** {len(ej['pos'])} · "
                    f"**Conexiones:** {len(ej['aristas'])}")
st.sidebar.divider()

# ---- pista: oculta en expander si es ejercicio, visible si no ----
if es_ejercicio:
    with st.sidebar.expander("💡 Pista (solución)"):
        st.write(ej['pista'])
else:
    st.sidebar.markdown("**Qué observar**")
    st.sidebar.info(ej['pista'])

# ---- cabecera origen → destino en grande ----
st.markdown(
    f"""
    <div style="
        background: linear-gradient(90deg, #e3f2fd 0%, #fff8e1 100%);
        padding: 14px 22px; border-radius: 12px; margin: 6px 0 18px 0;
        display: flex; align-items: center; gap: 10px; font-size: 16px;
    ">
        <span style="color:#264653;font-weight:700;">📍 Origen</span>
        <span style="background:#264653;color:white;padding:4px 12px;border-radius:8px;
            font-family:monospace;font-weight:700;font-size:17px;">{origen}</span>
        <span style="color:#666;font-size:26px;margin:0 14px;">⟶</span>
        <span style="color:#2a9d8f;font-weight:700;">🎯 Destino</span>
        <span style="background:#2a9d8f;color:white;padding:4px 12px;border-radius:8px;
            font-family:monospace;font-weight:700;font-size:17px;">{destino}</span>
    </div>
    """, unsafe_allow_html=True,
)
st.caption(ej['descripcion'])

# ---- A* con traza ----
traza = []
ruta, coste_total, expandidas = a_star(grafo, origen, destino, heuristica, traza=traza)
max_pasos = len(expandidas)


def ir_a(p):
    st.session_state.paso = p


if 'ejemplo_actual' not in st.session_state or st.session_state.ejemplo_actual != ejemplo_key:
    st.session_state.ejemplo_actual = ejemplo_key
    st.session_state.paso = 0

if 'paso' not in st.session_state:
    st.session_state.paso = 0
st.session_state.paso = min(st.session_state.paso, max_pasos)
paso = st.session_state.paso

# estado de búsqueda
if paso == 0:
    g_act, abierta = {origen: 0}, [(heuristica[origen], origen)]
else:
    g_act, abierta = traza[paso - 1]['g'], traza[paso - 1]['abiertos']
g_ant = traza[paso - 2]['g'] if paso >= 2 else {}
expandidos = [e['estacion'] for e in expandidas[:paso]]
nodo_actual = expandidos[-1] if expandidos else None
hay_siguiente = paso < max_pasos
terminado = paso == max_pasos

# ---- MODO EJERCICIO ----
if es_ejercicio:
    modo_ejercicio = st.sidebar.toggle(
        "Modo ejercicio (responde antes de avanzar)", value=True)
else:
    modo_ejercicio = False

correcto_quiz = True
if modo_ejercicio and hay_siguiente and paso > 0 and abierta:
    st.markdown("**✏️ ¿Qué nodo crees que se expandirá ahora?**")
    opciones = ["— elige un nodo —"] + [n for _, n in abierta]
    resp = st.selectbox(
        "Nodo", opciones,
        key=f"quiz_{ejemplo_key}_{paso}",
        label_visibility="collapsed")
    if resp != "— elige un nodo —":
        if resp == abierta[0][1]:
            st.success(f"✅ ¡Correcto! **{resp}** tiene el menor f de la abierta "
                       f"(f = {abierta[0][0]}).")
        else:
            fv_resp = next((fv for fv, n in abierta if n == resp), None)
            st.error(f"❌ **{resp}** tiene f = {fv_resp}. El mínimo es "
                     f"f = {abierta[0][0]} (**{abierta[0][1]}**).")
            correcto_quiz = False
    else:
        correcto_quiz = False
    st.divider()

# ---- botones ----
b1, b2, b3, b4 = st.columns(4)
b1.button("Reiniciar", on_click=ir_a, args=(0,), disabled=paso == 0, key="b_reiniciar")
b2.button("Anterior", on_click=ir_a, args=(paso - 1,), disabled=paso == 0, key="b_anterior")
b3.button("Siguiente", on_click=ir_a, args=(paso + 1,),
          disabled=paso == max_pasos or (modo_ejercicio and not correcto_quiz),
          type="primary", key="b_siguiente")
b4.button("Final", on_click=ir_a, args=(max_pasos,), disabled=paso == max_pasos, key="b_final")
st.progress(paso / max_pasos if max_pasos else 0, text=f"Paso {paso} de {max_pasos}")

# ---- grafo + panel derecho ----
izq, der = st.columns([1.15, 1])

with izq:
    fig = dibujar_grafo(ej, heuristica, g_act, set(expandidos), nodo_actual,
                        {n for _, n in abierta}, ruta if terminado and ruta else [])
    st.pyplot(fig)
    plt.close(fig)

with der:
    if paso == 0:
        st.subheader("Inicio")
        st.write(f"La abierta solo contiene el origen `{origen}`, "
                 f"con g = 0 y f = h = {heuristica[origen]}.")
    else:
        e = expandidas[paso - 1]
        if e['estacion'] == destino:
            st.subheader(f"Se ha seleccionado {e['estacion']} (destino)")
            st.caption("Al ser el destino, A* termina y no se generan vecinos.")
        else:
            st.subheader(f"Se ha expandido {e['estacion']}")
        m1, m2, m3 = st.columns(3)
        m1.metric("g", e['g']); m2.metric("h", e['h']); m3.metric("f = g + h", e['f'])

    st.markdown("**Candidatos en la lista abierta**")

    # ¿hay quiz activo y aún sin acertar? → ocultamos la respuesta
    quiz_activo = modo_ejercicio and hay_siguiente and paso > 0 and abierta
    revelar = (not quiz_activo) or correcto_quiz

    filas = []
    for fv, n in abierta:
        nota = ''
        if n in g_ant and g_act[n] < g_ant[n]:
            nota = f"g mejora: {g_ant[n]} → {g_act[n]}"
        filas.append({'estación': n, 'g': g_act[n], 'h': heuristica[n],
                      'f': fv, 'nota': nota})
    if filas:
        df = pd.DataFrame(filas)
        if hay_siguiente and revelar:
            df.insert(0, 'siguiente', ['sí'] + [''] * (len(df) - 1))
        st.dataframe(df, hide_index=True, width="stretch")

    if hay_siguiente and revelar:
        fv, n = abierta[0]
        texto = f"Se expandirá **{n}**: tiene la menor f de la abierta (f = {fv})."
        if len(abierta) > 1 and abierta[1][0] == fv:
            texto += (f" Empata con **{abierta[1][1]}** (ambos f = {fv}); "
                      f"se desempata por orden alfabético, no por calidad de la ruta.")
        st.info(texto)
    elif hay_siguiente:
        st.caption("🔒 Responde correctamente al quiz para ver qué nodo se "
                   "expandirá a continuación y cuál es el mínimo de la abierta.")
    elif ruta:
        pasos_ruta = " → ".join(ruta)
        st.success(f"A* termina: el destino **{destino}** ha salido de la abierta. "
                   f"Ruta óptima: {pasos_ruta}, con coste **{coste_total} min**.")
    else:
        st.error("No existe ninguna ruta entre el origen y el destino.")

st.divider()

with st.expander("Nodos expandidos hasta ahora", expanded=True):
    if expandidas[:paso]:
        hist = pd.DataFrame(expandidas[:paso]).rename(columns={'estacion': 'estación'})
        hist['paso'] = hist['orden'] + 1
        st.dataframe(hist[['paso', 'estación', 'g', 'h', 'f']],
                     hide_index=True, width="stretch")
    else:
        st.write("Todavía no se ha expandido ningún nodo.")

with st.expander("Comprobación de la heurística"):
    viol = violaciones_consistencia(grafo, heuristica)
    if viol:
        st.error(f"La heurística no es consistente en {len(viol)} aristas. "
                 "Con este código (no reabre cerrados) podría perderse la ruta óptima.")
    else:
        st.success("Heurística consistente: h(n) ≤ c(n, n') + h(n') en todas las aristas, "
                   "así que la primera vez que se expande un nodo su g ya es la mejor.")

with st.expander("¿Qué es 'lazy deletion'?"):
    st.markdown("""
Cuando A* mejora el coste `g` de un nodo que **ya está en la cola de prioridad**,
no borra la entrada antigua del heap: simplemente añade la nueva con el `f` mejorado.
La entrada obsoleta se descarta cuando sale del heap, gracias a la comprobación
`if actual not in cerrados`. Es más eficiente que buscar y borrar dentro del heap
y no cambia el resultado: siempre se acaba expandiendo la versión con menor `g`.

**Ojo:** esto funciona mientras el nodo **no esté cerrado**. Si ya se cerró, no se
reabre (tu código no lo hace) y por eso `h` tiene que ser **consistente**: así se
garantiza que un nodo cerrado nunca recibe después un camino mejor.
=======
import heapq

import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd
import streamlit as st
from matplotlib.patches import Patch


# ============================================================
# 1) A* (adaptado para la demo: parámetro opcional 'traza',
#    contador incrementado tras el append, .get con valor 0)
# ============================================================
def a_star(grafo, origen, destino, heuristica, traza=None):
    abiertos = []
    cerrados = set()
    g = {origen: 0}
    padres = {}
    expandidas = []
    encontrado = False
    contador = 0
    f = {}
    f[origen] = g[origen] + heuristica.get(origen, 0)
    heapq.heappush(abiertos, (f[origen], origen))

    while abiertos and not encontrado:
        f_actual, actual = heapq.heappop(abiertos)
        if actual not in cerrados:
            cerrados.add(actual)
            expandidas.append({
                'estacion': actual, 'f': f_actual,
                'g': g[actual], 'h': heuristica.get(actual, 0),
                'orden': contador,
            })
            contador = contador + 1

            if actual == destino:
                encontrado = True
            else:
                for vecino, coste in grafo[actual].items():
                    nuevo_g = g[actual] + coste
                    if nuevo_g < g.get(vecino, float('inf')):
                        padres[vecino] = actual
                        g[vecino] = nuevo_g
                        f[vecino] = nuevo_g + heuristica.get(vecino, 0)
                        heapq.heappush(abiertos, (f[vecino], vecino))

            if traza is not None:
                traza.append({
                    'g': dict(g),
                    'abiertos': sorted((fv, n) for fv, n in abiertos
                                       if n not in cerrados and fv == f[n]),
                })

    ruta = []
    if encontrado:
        nodo = destino
        ruta.append(nodo)
        while nodo in padres:
            nodo = padres[nodo]
            ruta.append(nodo)
        ruta.reverse()
        coste_total = g[destino]
    else:
        coste_total = float('inf')

    return ruta, coste_total, expandidas


# ============================================================
# 2) EJEMPLOS
# ============================================================
EJEMPLO_BASICO = {
    'titulo': '📘 Ejemplo 1 · 5 estaciones',
    'descripcion': ('Grafo pequeño para ver la mecánica de A*: la cola de '
                    'prioridad, cómo se descartan candidatos con f alto y '
                    'cómo se reconstruye la ruta.'),
    'es_ejercicio': True,
    'pista': ('Orden de expansión: A → B → C → E. Ruta óptima: A→B→C→E, '
              'coste 8. En el paso de B, C entra en la abierta con f=7 '
              '(mejora desde f=8 del camino A→C directo). D nunca llega a '
              'ser el mínimo (f=9) y se queda sin expandir.'),
    'pos': {'A': (0, 1), 'B': (1.5, 2), 'C': (3, 1), 'D': (1.5, 0), 'E': (4.5, 1)},
    'origen': 'A', 'destino': 'E',
    'aristas': {('A', 'B'): 2, ('A', 'C'): 4, ('A', 'D'): 3,
                ('B', 'C'): 1, ('C', 'E'): 5, ('D', 'E'): 7},
    'heuristica': {'A': 7, 'B': 5, 'C': 4, 'D': 6, 'E': 0},
}

EJEMPLO_DIFICIL = {
    'titulo': '🎯 Ejemplo 2 · 7 estaciones (para la presentación)',
    'descripcion': ('Tres rutas alternativas entre S y G. La superior parece '
                    'directa, pero su último tramo (X→G) es muy caro. La '
                    'inferior es más larga pero mucho más barata. La central '
                    'es un distractor. Observa cómo A* cambia de idea a mitad de camino.'),
    'es_ejercicio': False,
    'pista': ('Orden de expansión: S → A → X → B → Y → Z → G. '
              'Ojo: X ofrece a G un camino caro (g=23), pero A* no lo cierra '
              'porque antes aparecen Y y Z con f=13 (menor que 14). '
              'Cuando Y se expande, mejora el camino a G a g=14. Cuando Z se '
              'expande después (f=13 < 14), su arista a G da g=17, que NO '
              'mejora el 14 → se descarta. A* expande TODOS los nodos con '
              'f menor que el coste óptimo (14), aunque al final no formen '
              'parte de la ruta. Ruta óptima: S→B→Y→G, coste 14.'),
    'pos': {
        'S': (0, 0),
        'A': (3, 2.2), 'X': (7, 2.2),
        'B': (3, -2.2), 'Y': (7, -2.2),
        'Z': (5, 0),
        'G': (10, 0),
    },
    'origen': 'S', 'destino': 'G',
    'aristas': {
        ('S', 'A'): 5, ('A', 'X'): 3, ('X', 'G'): 15,
        ('S', 'B'): 4, ('B', 'Y'): 5, ('Y', 'G'): 5,
        ('S', 'Z'): 5, ('Z', 'G'): 12,
    },
    'heuristica': {'S': 12, 'A': 7, 'X': 4, 'B': 9, 'Y': 4, 'Z': 8, 'G': 0},
}

EJEMPLOS = {'basico': EJEMPLO_BASICO, 'dificil': EJEMPLO_DIFICIL}


# ============================================================
# 3) AUXILIARES
# ============================================================
def violaciones_consistencia(grafo, h, tol=1e-9):
    return [(u, v) for u in grafo for v, c in grafo[u].items()
            if h[u] > c + h[v] + tol]


COLOR_SIN_VISITAR = '#e9ecef'
COLOR_CANDIDATO = '#ffd166'
COLOR_EXPANDIDO = '#8fb8de'
COLOR_ULTIMO = '#e76f51'
COLOR_ORIGEN = '#264653'
COLOR_DESTINO = '#2a9d8f'


def dibujar_grafo(ejemplo, h, g_act, expandidos, nodo_actual, candidatos, ruta_final):
    pos = ejemplo['pos']
    aristas = ejemplo['aristas']
    origen, destino = ejemplo['origen'], ejemplo['destino']

    G = nx.Graph()
    G.add_nodes_from(pos)
    G.add_edges_from(aristas)

    colores, bordes, grosores, etiquetas = [], [], [], {}
    for n in G.nodes:
        if n == nodo_actual:
            colores.append(COLOR_ULTIMO)
        elif n in expandidos:
            colores.append(COLOR_EXPANDIDO)
        elif n in candidatos:
            colores.append(COLOR_CANDIDATO)
        else:
            colores.append(COLOR_SIN_VISITAR)

        if n == origen:
            bordes.append(COLOR_ORIGEN); grosores.append(4)
        elif n == destino:
            bordes.append(COLOR_DESTINO); grosores.append(4)
        else:
            bordes.append('#555555'); grosores.append(1)

        if n in g_act:
            etiquetas[n] = f"{n}\ng={g_act[n]}  h={h[n]}\nf={g_act[n] + h[n]}"
        else:
            etiquetas[n] = f"{n}\nh={h[n]}"

    aristas_ruta = {frozenset(p) for p in zip(ruta_final, ruta_final[1:])}
    colores_arista = [COLOR_ULTIMO if frozenset(e) in aristas_ruta else '#9a9a9a'
                      for e in G.edges]
    anchos_arista = [4 if frozenset(e) in aristas_ruta else 1.5 for e in G.edges]

    fig, ax = plt.subplots(figsize=(10, 6))
    fig.patch.set_facecolor('white')
    nx.draw_networkx_edges(G, pos, ax=ax, edge_color=colores_arista, width=anchos_arista)
    nx.draw_networkx_nodes(G, pos, ax=ax, node_color=colores, node_size=5600,
                           edgecolors=bordes, linewidths=grosores)
    nx.draw_networkx_labels(G, pos, labels=etiquetas, ax=ax, font_size=11)
    nx.draw_networkx_edge_labels(
        G, pos, ax=ax, font_size=11, rotate=False,
        edge_labels={e: f"{aristas.get(e, aristas.get(e[::-1]))} min" for e in G.edges},
        bbox=dict(boxstyle='round,pad=0.2', fc='white', ec='none', alpha=0.9))

    leyenda = [
        Patch(facecolor=COLOR_ULTIMO, edgecolor='#555', label='último expandido'),
        Patch(facecolor=COLOR_EXPANDIDO, edgecolor='#555', label='ya expandido'),
        Patch(facecolor=COLOR_CANDIDATO, edgecolor='#555', label='candidato'),
        Patch(facecolor=COLOR_SIN_VISITAR, edgecolor='#555', label='sin visitar'),
        Patch(facecolor='white', edgecolor=COLOR_ORIGEN, linewidth=3, label='origen'),
        Patch(facecolor='white', edgecolor=COLOR_DESTINO, linewidth=3, label='destino'),
    ]
    ax.legend(handles=leyenda, loc='upper center', bbox_to_anchor=(0.5, 0.0),
              ncol=3, fontsize=10, frameon=False)
    ax.margins(0.14)
    ax.axis('off')
    fig.tight_layout()
    return fig


# ============================================================
# 4) INTERFAZ
# ============================================================
st.set_page_config(page_title="A* paso a paso", page_icon="🧭", layout="wide")
st.title("A* paso a paso")
st.caption("En cada paso A* expande el candidato con menor f = g + h. "
           "Pulsa «Siguiente» para ver qué candidato gana y por qué.")

# ---- selector de ejemplo ----
st.sidebar.header("Configuración")
ejemplo_key = st.sidebar.radio(
    "Ejemplo", options=list(EJEMPLOS.keys()),
    format_func=lambda k: EJEMPLOS[k]['titulo'])

ej = EJEMPLOS[ejemplo_key]
es_ejercicio = ej.get('es_ejercicio', False)

grafo = {n: {} for n in ej['pos']}
for (a, b), c in ej['aristas'].items():
    grafo[a][b] = c
    grafo[b][a] = c

origen, destino = ej['origen'], ej['destino']
heuristica = ej['heuristica']

st.sidebar.markdown(f"**Origen:** `{origen}` · **Destino:** `{destino}`")
st.sidebar.markdown(f"**Estaciones:** {len(ej['pos'])} · "
                    f"**Conexiones:** {len(ej['aristas'])}")
st.sidebar.divider()

# ---- pista: oculta en expander si es ejercicio, visible si no ----
if es_ejercicio:
    with st.sidebar.expander("💡 Pista (solución)"):
        st.write(ej['pista'])
else:
    st.sidebar.markdown("**Qué observar**")
    st.sidebar.info(ej['pista'])

# ---- cabecera origen → destino en grande ----
st.markdown(
    f"""
    <div style="
        background: linear-gradient(90deg, #e3f2fd 0%, #fff8e1 100%);
        padding: 14px 22px; border-radius: 12px; margin: 6px 0 18px 0;
        display: flex; align-items: center; gap: 10px; font-size: 16px;
    ">
        <span style="color:#264653;font-weight:700;">📍 Origen</span>
        <span style="background:#264653;color:white;padding:4px 12px;border-radius:8px;
            font-family:monospace;font-weight:700;font-size:17px;">{origen}</span>
        <span style="color:#666;font-size:26px;margin:0 14px;">⟶</span>
        <span style="color:#2a9d8f;font-weight:700;">🎯 Destino</span>
        <span style="background:#2a9d8f;color:white;padding:4px 12px;border-radius:8px;
            font-family:monospace;font-weight:700;font-size:17px;">{destino}</span>
    </div>
    """, unsafe_allow_html=True,
)
st.caption(ej['descripcion'])

# ---- A* con traza ----
traza = []
ruta, coste_total, expandidas = a_star(grafo, origen, destino, heuristica, traza=traza)
max_pasos = len(expandidas)


def ir_a(p):
    st.session_state.paso = p


if 'ejemplo_actual' not in st.session_state or st.session_state.ejemplo_actual != ejemplo_key:
    st.session_state.ejemplo_actual = ejemplo_key
    st.session_state.paso = 0

if 'paso' not in st.session_state:
    st.session_state.paso = 0
st.session_state.paso = min(st.session_state.paso, max_pasos)
paso = st.session_state.paso

# estado de búsqueda
if paso == 0:
    g_act, abierta = {origen: 0}, [(heuristica[origen], origen)]
else:
    g_act, abierta = traza[paso - 1]['g'], traza[paso - 1]['abiertos']
g_ant = traza[paso - 2]['g'] if paso >= 2 else {}
expandidos = [e['estacion'] for e in expandidas[:paso]]
nodo_actual = expandidos[-1] if expandidos else None
hay_siguiente = paso < max_pasos
terminado = paso == max_pasos

# ---- MODO EJERCICIO ----
if es_ejercicio:
    modo_ejercicio = st.sidebar.toggle(
        "Modo ejercicio (responde antes de avanzar)", value=True)
else:
    modo_ejercicio = False

correcto_quiz = True
if modo_ejercicio and hay_siguiente and paso > 0 and abierta:
    st.markdown("**✏️ ¿Qué nodo crees que se expandirá ahora?**")
    opciones = ["— elige un nodo —"] + [n for _, n in abierta]
    resp = st.selectbox(
        "Nodo", opciones,
        key=f"quiz_{ejemplo_key}_{paso}",
        label_visibility="collapsed")
    if resp != "— elige un nodo —":
        if resp == abierta[0][1]:
            st.success(f"✅ ¡Correcto! **{resp}** tiene el menor f de la abierta "
                       f"(f = {abierta[0][0]}).")
        else:
            fv_resp = next((fv for fv, n in abierta if n == resp), None)
            st.error(f"❌ **{resp}** tiene f = {fv_resp}. El mínimo es "
                     f"f = {abierta[0][0]} (**{abierta[0][1]}**).")
            correcto_quiz = False
    else:
        correcto_quiz = False
    st.divider()

# ---- botones ----
b1, b2, b3, b4 = st.columns(4)
b1.button("Reiniciar", on_click=ir_a, args=(0,), disabled=paso == 0, key="b_reiniciar")
b2.button("Anterior", on_click=ir_a, args=(paso - 1,), disabled=paso == 0, key="b_anterior")
b3.button("Siguiente", on_click=ir_a, args=(paso + 1,),
          disabled=paso == max_pasos or (modo_ejercicio and not correcto_quiz),
          type="primary", key="b_siguiente")
b4.button("Final", on_click=ir_a, args=(max_pasos,), disabled=paso == max_pasos, key="b_final")
st.progress(paso / max_pasos if max_pasos else 0, text=f"Paso {paso} de {max_pasos}")

# ---- grafo + panel derecho ----
izq, der = st.columns([1.15, 1])

with izq:
    fig = dibujar_grafo(ej, heuristica, g_act, set(expandidos), nodo_actual,
                        {n for _, n in abierta}, ruta if terminado and ruta else [])
    st.pyplot(fig)
    plt.close(fig)

with der:
    if paso == 0:
        st.subheader("Inicio")
        st.write(f"La abierta solo contiene el origen `{origen}`, "
                 f"con g = 0 y f = h = {heuristica[origen]}.")
    else:
        e = expandidas[paso - 1]
        if e['estacion'] == destino:
            st.subheader(f"Se ha seleccionado {e['estacion']} (destino)")
            st.caption("Al ser el destino, A* termina y no se generan vecinos.")
        else:
            st.subheader(f"Se ha expandido {e['estacion']}")
        m1, m2, m3 = st.columns(3)
        m1.metric("g", e['g']); m2.metric("h", e['h']); m3.metric("f = g + h", e['f'])

    st.markdown("**Candidatos en la lista abierta**")

    # ¿hay quiz activo y aún sin acertar? → ocultamos la respuesta
    quiz_activo = modo_ejercicio and hay_siguiente and paso > 0 and abierta
    revelar = (not quiz_activo) or correcto_quiz

    filas = []
    for fv, n in abierta:
        nota = ''
        if n in g_ant and g_act[n] < g_ant[n]:
            nota = f"g mejora: {g_ant[n]} → {g_act[n]}"
        filas.append({'estación': n, 'g': g_act[n], 'h': heuristica[n],
                      'f': fv, 'nota': nota})
    if filas:
        df = pd.DataFrame(filas)
        if hay_siguiente and revelar:
            df.insert(0, 'siguiente', ['sí'] + [''] * (len(df) - 1))
        st.dataframe(df, hide_index=True, width="stretch")

    if hay_siguiente and revelar:
        fv, n = abierta[0]
        texto = f"Se expandirá **{n}**: tiene la menor f de la abierta (f = {fv})."
        if len(abierta) > 1 and abierta[1][0] == fv:
            texto += (f" Empata con **{abierta[1][1]}** (ambos f = {fv}); "
                      f"se desempata por orden alfabético, no por calidad de la ruta.")
        st.info(texto)
    elif hay_siguiente:
        st.caption("🔒 Responde correctamente al quiz para ver qué nodo se "
                   "expandirá a continuación y cuál es el mínimo de la abierta.")
    elif ruta:
        pasos_ruta = " → ".join(ruta)
        st.success(f"A* termina: el destino **{destino}** ha salido de la abierta. "
                   f"Ruta óptima: {pasos_ruta}, con coste **{coste_total} min**.")
    else:
        st.error("No existe ninguna ruta entre el origen y el destino.")

st.divider()

with st.expander("Nodos expandidos hasta ahora", expanded=True):
    if expandidas[:paso]:
        hist = pd.DataFrame(expandidas[:paso]).rename(columns={'estacion': 'estación'})
        hist['paso'] = hist['orden'] + 1
        st.dataframe(hist[['paso', 'estación', 'g', 'h', 'f']],
                     hide_index=True, width="stretch")
    else:
        st.write("Todavía no se ha expandido ningún nodo.")

with st.expander("Comprobación de la heurística"):
    viol = violaciones_consistencia(grafo, heuristica)
    if viol:
        st.error(f"La heurística no es consistente en {len(viol)} aristas. "
                 "Con este código (no reabre cerrados) podría perderse la ruta óptima.")
    else:
        st.success("Heurística consistente: h(n) ≤ c(n, n') + h(n') en todas las aristas, "
                   "así que la primera vez que se expande un nodo su g ya es la mejor.")

with st.expander("¿Qué es 'lazy deletion'?"):
    st.markdown("""
Cuando A* mejora el coste `g` de un nodo que **ya está en la cola de prioridad**,
no borra la entrada antigua del heap: simplemente añade la nueva con el `f` mejorado.
La entrada obsoleta se descarta cuando sale del heap, gracias a la comprobación
`if actual not in cerrados`. Es más eficiente que buscar y borrar dentro del heap
y no cambia el resultado: siempre se acaba expandiendo la versión con menor `g`.

**Ojo:** esto funciona mientras el nodo **no esté cerrado**. Si ya se cerró, no se
reabre (tu código no lo hace) y por eso `h` tiene que ser **consistente**: así se
garantiza que un nodo cerrado nunca recibe después un camino mejor.
>>>>>>> d20052586725c73b45c10ad1022d1b62b448732e
    """)