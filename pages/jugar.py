from datetime import datetime
import random
import streamlit as st

from src.data import cargar_datos


N_PREGUNTAS = 6
META_ACIERTOS = 4
FLORES = ["🌸", "🌺", "🌼", "🌷", "🌻", "💐", "💮", "🌹", "🪷"]


def flores_subiendo():
    """Muestra flores grandes y coloridas subiendo hasta la parte más alta de la pantalla."""
    rng = random.SystemRandom()
    items = []
    for _ in range(32):
        flor = rng.choice(FLORES)
        x = rng.randint(1, 94)
        duracion = round(rng.uniform(3.4, 6.2), 2)
        retraso = round(rng.uniform(0.0, 1.8), 2)
        tamano = rng.randint(42, 68)
        items.append(
            f'<div class="flor-sube-alta" style="left:{x}vw; '
            f'animation-duration:{duracion}s; animation-delay:{retraso}s; '
            f'font-size:{tamano}px;">{flor}</div>'
        )

    st.markdown(
        f"""
        <style>
        @keyframes subirFlorAlta {{
            0% {{
                transform: translateY(115vh) rotate(0deg) scale(0.9);
                opacity: 0;
            }}
            12% {{
                opacity: 1;
            }}
            90% {{
                opacity: 1;
            }}
            100% {{
                transform: translateY(-28vh) rotate(360deg) scale(1.12);
                opacity: 0;
            }}
        }}
        .flor-sube-alta {{
            position: fixed;
            bottom: -60px;
            z-index: 999999;
            pointer-events: none;
            user-select: none;
            filter: saturate(1.35) contrast(1.12) brightness(1.08)
                drop-shadow(0 6px 12px rgba(0, 0, 0, 0.35));
            animation: subirFlorAlta linear forwards;
        }}
        </style>
        {"".join(items)}
        """,
        unsafe_allow_html=True,
    )


def construir_preguntas_aleatorias(datos, modo: str):
    """Genera 6 preguntas aleatorias mezclando los índices y opciones en cada partida."""
    campo = "genero" if modo == "Adivina el género" else "decada"
    base = datos.copy()

    if campo == "decada" and "decada" not in base.columns:
        base["decada"] = (base["anio"] // 10) * 10

    base = base.dropna(subset=["titulo", "artista", campo]).drop_duplicates(
        subset=["titulo", "artista"]
    )
    if base.empty:
        return []

    rng = random.SystemRandom()
    indices_mezclados = list(base.index)
    rng.shuffle(indices_mezclados)
    indices_seleccionados = indices_mezclados[: min(N_PREGUNTAS, len(indices_mezclados))]

    todas_opciones = sorted(base[campo].unique())
    preguntas = []

    for turno, idx_fila in enumerate(indices_seleccionados):
        fila = base.loc[idx_fila]
        correcta = fila[campo]
        otras = [op for op in todas_opciones if op != correcta]
        distractores = rng.sample(otras, min(3, len(otras)))
        opciones = distractores + [correcta]
        rng.shuffle(opciones)

        preguntas.append(
            {
                "turno": turno,
                "titulo": str(fila["titulo"]),
                "artista": str(fila["artista"]),
                "correcta": correcta,
                "opciones": opciones,
            }
        )

    return preguntas


# ---------------------------------
# INICIO DEL MÓDULO
# ---------------------------------

st.title("🎮 Jugar")
st.caption("Adivina el género o la década de cada canción.")

df = cargar_datos()

if "historial_partidas" not in st.session_state:
    st.session_state["historial_partidas"] = []


# ---------------------------------
# PANTALLA DE INICIO
# ---------------------------------

if "juego_activo" not in st.session_state:
    with st.container(border=True):
        st.subheader("Nueva partida")
        st.write(
            f"Responde {N_PREGUNTAS} preguntas aleatorias. "
            f"Ganas con {META_ACIERTOS} o más aciertos."
        )
        modo_elegido = st.radio(
            "Modo de juego",
            ["Adivina el género", "Adivina la década"],
            horizontal=True,
            key="selector_modo_juego",
        )

        if st.button("Empezar 🚀", type="primary", use_container_width=True, key="btn_iniciar_nueva_partida"):
            rng_token = random.SystemRandom()
            st.session_state["juego_activo"] = {
                "token": rng_token.randint(10000000, 99999999),
                "modo": modo_elegido,
                "preguntas": construir_preguntas_aleatorias(df, modo_elegido),
                "actual": 0,
                "puntos": 0,
                "respondida": False,
                "acierto": False,
                "registrada": False,
            }
            st.rerun()

    historial = st.session_state["historial_partidas"]
    if historial:
        st.divider()
        st.subheader("🏆 Progreso")

        c1, c2, c3 = st.columns(3)
        with c1:
            with st.container(border=True):
                st.metric("Partidas", len(historial))
        with c2:
            with st.container(border=True):
                mejor = max(item["puntos"] for item in historial)
                st.metric("Mejor puntaje", f"{mejor} / {N_PREGUNTAS}")
        with c3:
            with st.container(border=True):
                ganadas = sum(1 for item in historial if item["gano"])
                st.metric(f"Ganadas ({META_ACIERTOS}+)", ganadas)

        with st.expander("Historial de partidas"):
            for item in reversed(historial):
                estado = "🌸 ¡Ganada!" if item["gano"] else "🎧 Completada"
                st.write(
                    f"**{item['fecha']}** · {item['modo']} — "
                    f"**{item['puntos']}/{item['total']}** ({estado})"
                )

# ---------------------------------
# PARTIDA EN CURSO O FINAL
# ---------------------------------

else:
    juego = st.session_state["juego_activo"]
    preguntas = juego["preguntas"]
    total = len(preguntas)
    actual = juego["actual"]
    token = juego["token"]

    if total == 0:
        st.warning("No hay datos suficientes para armar preguntas.")
        if st.button("Volver", use_container_width=True, key=f"btn_sin_datos_{token}"):
            del st.session_state["juego_activo"]
            st.rerun()

    elif actual >= total:
        gano = juego["puntos"] >= META_ACIERTOS

        if not juego["registrada"]:
            st.session_state["historial_partidas"].append(
                {
                    "fecha": datetime.now().strftime("%d/%m/%Y %H:%M"),
                    "modo": juego["modo"],
                    "puntos": juego["puntos"],
                    "total": total,
                    "gano": gano,
                }
            )
            juego["registrada"] = True

        with st.container(border=True):
            st.header(f"Resultado final: {juego['puntos']} / {total}")
            if gano:
                flores_subiendo()
                st.success("🌸 ¡Felicidades, ganaste! Conseguiste la meta.")
            elif juego["puntos"] >= 2:
                st.info(f"Buen intento. Necesitas {META_ACIERTOS} o más aciertos para ganar.")
            else:
                st.warning("Sigue intentando para sumar más aciertos 🎧")

            if st.button("Jugar de nuevo", type="primary", use_container_width=True, key=f"btn_repetir_{token}"):
                del st.session_state["juego_activo"]
                st.rerun()

    else:
        pregunta = preguntas[actual]
        st.progress(
            actual / total,
            text=f"Pregunta {actual + 1} de {total} · Puntos: {juego['puntos']}",
        )

        dato_pedido = "el GÉNERO" if juego["modo"] == "Adivina el género" else "la DÉCADA"
        key_radio = f"radio_{token}_{actual}"

        with st.container(border=True):
            st.subheader(
                f"¿Cuál es {dato_pedido} de “{pregunta['titulo']}” "
                f"de {pregunta['artista']}?"
            )

            eleccion = st.radio(
                "Selecciona una opción",
                pregunta["opciones"],
                key=key_radio,
                disabled=juego["respondida"],
            )

            if not juego["respondida"]:
                if st.button(
                    "Responder",
                    type="primary",
                    use_container_width=True,
                    key=f"btn_responder_{token}_{actual}",
                ):
                    juego["acierto"] = eleccion == pregunta["correcta"]
                    if juego["acierto"]:
                        juego["puntos"] += 1
                    juego["respondida"] = True
                    st.rerun()
            else:
                if juego["acierto"]:
                    st.success("✅ ¡Correcto!")
                else:
                    st.error(f"❌ Era: {pregunta['correcta']}")

                texto_siguiente = "Siguiente ➡️" if actual < total - 1 else "Ver resultado 🏁"
                if st.button(
                    texto_siguiente,
                    type="primary",
                    use_container_width=True,
                    key=f"btn_siguiente_{token}_{actual}",
                ):
                    juego["actual"] = actual + 1
                    juego["respondida"] = False
                    juego["acierto"] = False
                    st.rerun()