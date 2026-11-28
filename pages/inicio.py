from PIL import Image, ImageOps
import streamlit as st

from src.data import buscar_imagen, cargar_datos, resumen


# ---------------------------------
# CARGA DE DATOS
# ---------------------------------

df = cargar_datos()
r = resumen(df)


# ---------------------------------
# ENCABEZADO
# ---------------------------------

st.title("🎵 Vibra Musical")
st.caption("Explora, descubre y juega con canciones en inglés de todos los géneros.")
st.write(
    "Bienvenida a nuestra aplicación interactiva: filtra canciones por género, "
    "artista o año, pon a prueba tus conocimientos en el juego y arma tu lista personal."
)

st.divider()


# ---------------------------------
# ESTADÍSTICAS
# ---------------------------------

st.subheader("📊 Resumen del catálogo")
st.caption("Un vistazo rápido a la variedad musical disponible en Vibra Musical.")

c1, c2, c3, c4 = st.columns(4)

with c1:
    with st.container(border=True):
        st.metric("🎵 Canciones", r["canciones"])

with c2:
    with st.container(border=True):
        st.metric("🎤 Artistas", r["artistas"])

with c3:
    with st.container(border=True):
        st.metric("🎧 Géneros", r["generos"])

with c4:
    with st.container(border=True):
        st.metric("📅 Años", f'{r["anio_min"]} – {r["anio_max"]}')

st.info(
    f"🎶 Explora **{r['canciones']} canciones** interpretadas por **{r['artistas']} artistas** "
    f"a través de **{r['generos']} géneros** entre **{r['anio_min']}** y **{r['anio_max']}**."
)

st.divider()


# ---------------------------------
# FUNCIONES DE LA PÁGINA
# ---------------------------------

st.subheader("✨ ¿Qué puedes hacer aquí?")

funciones = [
    (
        "🔎 Explorar",
        "Filtra canciones por género, año o artista y revisa gráficos del catálogo.",
        "Ir a Explorar",
        "pages/explorar.py",
        "btn_explorar",
    ),
    (
        "🎮 Jugar",
        "Pon a prueba lo que sabes adivinando el género y la década de cada canción.",
        "Ir a Jugar",
        "pages/jugar.py",
        "btn_jugar",
    ),
    (
        "❤️ Mi música",
        "Guarda tus canciones favoritas, organiza tu lista y descárgala en CSV.",
        "Ir a Mi música",
        "pages/mi_musica.py",
        "btn_mi_musica",
    ),
]

cols_funciones = st.columns(3)

for col, (titulo, descripcion, texto_boton, destino, clave) in zip(cols_funciones, funciones):
    with col:
        with st.container(border=True):
            st.markdown(f"### {titulo}")
            st.write(descripcion)
            if st.button(texto_boton, key=clave, use_container_width=True):
                st.switch_page(destino)

st.divider()


# ---------------------------------
# EQUIPO
# ---------------------------------

st.subheader("💜 Nuestro equipo")

integrantes = [
    ("foto_estudiante_1", "Leydy Peñates"),
    ("foto_estudiante_2", "Katherine Jaramillo"),
]

cols_equipo = st.columns(2)

for col, (archivo, nombre) in zip(cols_equipo, integrantes):
    with col:
        with st.container(border=True):
            ruta = buscar_imagen(archivo)
            if ruta:
                try:
                    img = Image.open(ruta)
                    img_cuadrada = ImageOps.fit(img, (240, 240), centering=(0.5, 0.35))
                    st.image(img_cuadrada, width=240)
                except Exception:
                    st.info(f"No se pudo cargar la foto de {nombre}.")
            else:
                st.info(f"Falta la foto de {nombre} en assets/")
            st.markdown(f"#### {nombre}")
            