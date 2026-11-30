import os

import pandas as pd
import streamlit as st

from src.data import cargar_datos

# ---------------------------------------------------------------------------
# Configuración
# ---------------------------------------------------------------------------
RUTA_GUARDADO = "data/mi_musica.csv"  # aquí se guarda todo con pandas
COLUMNAS = ["titulo", "artista", "genero", "anio"]
COLUMNAS_CSV = COLUMNAS + ["favorita", "escuchada", "propia"]


def con_clave(tabla: pd.DataFrame) -> pd.Series:
    return tabla["titulo"] + " — " + tabla["artista"]


st.title("❤️ Mi Música")
df = cargar_datos()


# ---------------------------------------------------------------------------
# Guardar y cargar con pandas (CSV)
# ---------------------------------------------------------------------------
def cargar_estado() -> None:
    """Lee el CSV (si existe) y llena la sesión."""
    if os.path.exists(RUTA_GUARDADO):
        guardado = pd.read_csv(RUTA_GUARDADO)
        for col in ["favorita", "escuchada", "propia"]:
            guardado[col] = guardado[col].fillna(False).astype(bool)
    else:
        guardado = pd.DataFrame(columns=COLUMNAS_CSV)

    claves = con_clave(guardado)
    st.session_state.propias = guardado.loc[guardado["propia"], COLUMNAS].to_dict("records")
    st.session_state.sel_favoritas = claves[guardado["favorita"]].tolist()
    st.session_state.sel_escuchadas = claves[guardado["escuchada"]].tolist()


def guardar_estado() -> None:
    """Escribe en un CSV las canciones propias y las marcadas del catálogo."""
    favoritas = set(st.session_state.sel_favoritas)
    escuchadas = set(st.session_state.sel_escuchadas)

    propias = pd.DataFrame(st.session_state.propias, columns=COLUMNAS)
    propias["propia"] = True

    catalogo = df[COLUMNAS].copy()
    catalogo = catalogo[con_clave(catalogo).isin(favoritas | escuchadas)]
    catalogo["propia"] = False

    tabla = pd.concat([catalogo, propias], ignore_index=True)
    claves = con_clave(tabla)
    tabla["favorita"] = claves.isin(favoritas)
    tabla["escuchada"] = claves.isin(escuchadas)

    carpeta = os.path.dirname(RUTA_GUARDADO)
    if carpeta:
        os.makedirs(carpeta, exist_ok=True)
    tabla[COLUMNAS_CSV].to_csv(RUTA_GUARDADO, index=False)


if "inicializado" not in st.session_state:
    cargar_estado()
    st.session_state.inicializado = True

# ---------------------------------------------------------------------------
# Biblioteca = catálogo + canciones agregadas por mí
# ---------------------------------------------------------------------------
propias_df = pd.DataFrame(st.session_state.propias, columns=COLUMNAS)
biblioteca = pd.concat([df[COLUMNAS], propias_df], ignore_index=True)
biblioteca["clave"] = con_clave(biblioteca)
biblioteca = biblioteca.drop_duplicates(subset="clave").reset_index(drop=True)
opciones = biblioteca["clave"].tolist()

# Evita errores si alguna guardada ya no está en la biblioteca
st.session_state.sel_favoritas = [k for k in st.session_state.sel_favoritas if k in opciones]
st.session_state.sel_escuchadas = [k for k in st.session_state.sel_escuchadas if k in opciones]


def seleccion(claves: list) -> pd.DataFrame:
    return biblioteca[biblioteca["clave"].isin(claves)][COLUMNAS]


# ---------------------------------------------------------------------------
# Callback para agregar canción (se ejecuta antes de redibujar la página)
# ---------------------------------------------------------------------------
def agregar_cancion() -> None:
    titulo = st.session_state.f_titulo.strip()
    artista = st.session_state.f_artista.strip()

    if not titulo or not artista:
        st.session_state.aviso = ("error", "Escribe el título y el artista.")
        return

    k = f"{titulo} — {artista}"
    if k in opciones:
        st.session_state.aviso = ("warning", "Esa canción ya está en tu biblioteca.")
        return

    st.session_state.propias.append(
        {
            "titulo": titulo,
            "artista": artista,
            "genero": st.session_state.f_genero,
            "anio": int(st.session_state.f_anio),
        }
    )
    if st.session_state.f_fav:
        st.session_state.sel_favoritas = st.session_state.sel_favoritas + [k]
    if st.session_state.f_esc:
        st.session_state.sel_escuchadas = st.session_state.sel_escuchadas + [k]

    guardar_estado()
    st.session_state.f_titulo = ""
    st.session_state.f_artista = ""
    st.session_state.aviso = ("success", "Canción agregada y guardada ✅")


# ---------------------------------------------------------------------------
# Interfaz
# ---------------------------------------------------------------------------
tab_fav, tab_esc, tab_add, tab_datos = st.tabs(
    ["⭐ Mis favoritas", "🎧 Ya escuchadas", "➕ Agregar canción", "📁 Sobre los datos"]
)

# --- Favoritas -------------------------------------------------------------
with tab_fav:
    st.multiselect(
        "Elige tus canciones favoritas",
        opciones,
        key="sel_favoritas",
        on_change=guardar_estado,
    )
    favs = seleccion(st.session_state.sel_favoritas)

    if favs.empty:
        st.info("Aún no tienes favoritas. ¡Elige algunas arriba!")
    else:
        st.dataframe(favs, use_container_width=True, hide_index=True)
        st.subheader("Tus géneros favoritos")
        st.bar_chart(favs["genero"].value_counts())
        st.download_button(
            "⬇️ Descargar mis favoritas (CSV)",
            favs.to_csv(index=False).encode("utf-8"),
            file_name="mis_favoritas.csv",
            mime="text/csv",
        )

# --- Ya escuchadas ---------------------------------------------------------
with tab_esc:
    st.multiselect(
        "Marca las canciones que ya escuchaste",
        opciones,
        key="sel_escuchadas",
        on_change=guardar_estado,
    )
    escuchadas = seleccion(st.session_state.sel_escuchadas)

    if escuchadas.empty:
        st.info("Todavía no has marcado canciones como escuchadas.")
    else:
        c1, c2 = st.columns(2)
        c1.metric("Canciones escuchadas", len(escuchadas))
        c2.metric("Artistas distintos", escuchadas["artista"].nunique())
        st.dataframe(escuchadas, use_container_width=True, hide_index=True)

# --- Agregar canción -------------------------------------------------------
with tab_add:
    with st.form("nueva_cancion"):
        st.text_input("Título", key="f_titulo")
        st.text_input("Artista", key="f_artista")
        st.selectbox("Género", sorted(df["genero"].unique()), key="f_genero")
        st.number_input("Año", min_value=1900, max_value=2030, value=2020, step=1, key="f_anio")
        st.checkbox("⭐ Agregar a mis favoritas", value=True, key="f_fav")
        st.checkbox("🎧 Ya la escuché", value=False, key="f_esc")
        st.form_submit_button("Agregar", on_click=agregar_cancion)

    aviso = st.session_state.pop("aviso", None)
    if aviso:
        getattr(st, aviso[0])(aviso[1])

# --- Sobre los datos -------------------------------------------------------
with tab_datos:
    st.write(f"El catálogo tiene **{df.shape[0]} filas** y **{df.shape[1]} columnas**.")
    st.write(f"Canciones agregadas por ti: **{len(st.session_state.propias)}**.")
    st.write("Valores nulos por columna:")
    st.dataframe(df.isna().sum().rename("nulos"))
    st.write("Vista previa:")
    st.dataframe(df.head(10), hide_index=True)