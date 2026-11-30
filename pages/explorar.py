import streamlit as st

from src.data import cargar_datos, filtrar


# ---------------------------------
# CARGA DE DATOS
# ---------------------------------

df = cargar_datos()


# ---------------------------------
# ENCABEZADO Y FILTROS LATERALES
# ---------------------------------

st.title("🔎 Explorar canciones")
st.caption("Filtra el catálogo por género, rango de años o búsqueda por título y artista.")

st.sidebar.header("🎛️ Filtros")

generos_disponibles = sorted(df["genero"].dropna().unique())
generos = st.sidebar.multiselect("Género", generos_disponibles)

anio_min, anio_max = int(df["anio"].min()), int(df["anio"].max())
if anio_min < anio_max:
    rango = st.sidebar.slider("Años", anio_min, anio_max, (anio_min, anio_max))
else:
    rango = (anio_min, anio_max)
    st.sidebar.caption(f"Año disponible: {anio_min}")

texto = st.sidebar.text_input(
    "Buscar título o artista",
    placeholder="Ej. Bowie o Rock",
)

if st.sidebar.button("Limpiar filtros", use_container_width=True):
    st.rerun()


# ---------------------------------
# APLICAR FILTROS Y RESUMEN
# ---------------------------------

res = filtrar(df, generos, rango, texto)

m1, m2, m3 = st.columns(3)
with m1:
    with st.container(border=True):
        st.metric("🎵 Canciones encontradas", len(res))
with m2:
    with st.container(border=True):
        artistas_unicos = res["artista"].nunique() if not res.empty else 0
        st.metric("🎤 Artistas", artistas_unicos)
with m3:
    with st.container(border=True):
        generos_unicos = res["genero"].nunique() if not res.empty else 0
        st.metric("🎧 Géneros", generos_unicos)

st.divider()


# ---------------------------------
# PESTAÑAS: TABLA Y GRÁFICOS
# ---------------------------------

def barras(conteo, color_unico, un_color_por_barra=True):
    """Dibuja barras. Si un_color_por_barra es True, cada categoría tiene su color."""
    tabla = conteo.rename_axis("categoria").reset_index(name="canciones")
    tabla["categoria"] = tabla["categoria"].astype(str)
    st.bar_chart(
        tabla,
        x="categoria",
        y="canciones",
        color="categoria" if un_color_por_barra else color_unico,
    )


tab1, tab2 = st.tabs(["📋 Tabla", "📊 Gráficos"])

with tab1:
    if res.empty:
        st.warning("No se encontraron canciones con los filtros seleccionados.")
    else:
        with st.container(border=True):
            st.dataframe(
                res[["titulo", "artista", "genero", "anio"]].rename(
                    columns={
                        "titulo": "Título",
                        "artista": "Artista",
                        "genero": "Género",
                        "anio": "Año",
                    }
                ),
                use_container_width=True,
                hide_index=True,
            )

with tab2:
    if res.empty:
        st.warning("No hay datos con esos filtros para mostrar gráficos.")
    else:
        # Color que se usa solo si desactivas "un color por barra"
        COLOR_BASE = "#FF4B4B"

        # ----- Colores editables de los 3 gráficos que ya existían -----
        with st.expander("🎨 Personalizar colores de los gráficos"):
            multicolor = st.checkbox("Un color diferente por barra", value=True)
            c1, c2, c3 = st.columns(3)
            color_genero = c1.color_picker(
                "Por género", COLOR_BASE, key="color_genero", disabled=multicolor
            )
            color_decada = c2.color_picker(
                "Por década", COLOR_BASE, key="color_decada", disabled=multicolor
            )
            color_artistas = c3.color_picker(
                "Artistas", COLOR_BASE, key="color_artistas", disabled=multicolor
            )

        izq, der = st.columns(2)

        with izq:
            with st.container(border=True):
                st.subheader("Canciones por género")
                barras(res["genero"].value_counts(), color_genero, multicolor)

        with der:
            with st.container(border=True):
                st.subheader("Canciones por década")
                if "decada" in res.columns:
                    barras(
                        res["decada"].value_counts().sort_index(),
                        color_decada,
                        multicolor,
                    )
                else:
                    decadas = (res["anio"] // 10) * 10
                    barras(decadas.value_counts().sort_index(), color_decada, multicolor)

        with st.container(border=True):
            st.subheader("Artistas con más canciones")
            barras(res["artista"].value_counts().head(10), color_artistas, multicolor)