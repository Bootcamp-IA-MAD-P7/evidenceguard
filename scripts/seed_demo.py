"""Fill the database with hypothetical harassment incidents for the demo.

All cases are fictional. Run from the project root:

    python scripts/seed_demo.py
"""

from evidenceguard.diary.database import get_incidents, init_db, save_incident

DEMO_INCIDENTS = [
    # Vecinal
    ("2026-10-03", "vecinal", "El vecino del piso de arriba golpea el suelo con objetos pesados entre las 23:00 y las 01:00."),
    ("2026-10-11", "vecinal", "El mismo vecino deja bolsas de basura delante de mi puerta durante la noche."),
    ("2026-10-24", "vecinal", "Al cruzarme con el vecino en el portal me insulta en voz alta delante de otras personas."),
    ("2026-11-07", "vecinal", "Golpes repetidos en el techo durante casi una hora pasada la medianoche."),
    ("2026-11-26", "vecinal", "El vecino golpea mi puerta varias veces y se marcha antes de que pueda abrir."),
    # Laboral
    ("2026-10-06", "laboral", "Mi responsable me grita delante del equipo por un error que no fue mío."),
    ("2026-10-20", "laboral", "Me excluyen de la reunión semanal del equipo sin dar ningún motivo."),
    ("2026-11-03", "laboral", "Recibo un correo de mi responsable con comentarios despectivos sobre mi trabajo."),
    ("2026-11-17", "laboral", "Me cambian el turno sin aviso por tercera vez este mes."),
    # Escolar
    ("2026-10-09", "escolar", "Un grupo de compañeros de clase se ríe de mi hijo y le esconde la mochila."),
    ("2026-10-28", "escolar", "Mi hijo vuelve a casa con la chaqueta rota después de un empujón en el recreo."),
    ("2026-11-12", "escolar", "Crean un grupo de mensajería de la clase para burlarse de mi hijo."),
    # Conduccion
    ("2026-10-15", "conduccion", "Un conductor me sigue pegado a mi coche varios kilómetros, dando ráfagas de luces."),
    ("2026-11-05", "conduccion", "El mismo coche me cierra el paso al salir del aparcamiento del trabajo."),
    ("2026-11-21", "conduccion", "Me encuentro una nota amenazante en el parabrisas de mi coche."),
    # Online
    ("2026-10-18", "online", "Una cuenta anónima publica comentarios ofensivos en todas mis fotos."),
    ("2026-11-09", "online", "Recibo mensajes privados amenazantes desde una cuenta recién creada."),
    ("2026-11-24", "online", "Alguien publica una captura de mis conversaciones privadas sin mi permiso."),
]


def main() -> None:
    init_db()
    if get_incidents():
        print("The incidents table is not empty. Nothing was added.")
        return
    for event_date, category, description in DEMO_INCIDENTS:
        save_incident(event_date, category, description)
    print(f"Added {len(DEMO_INCIDENTS)} demo incidents.")


if __name__ == "__main__":
    main()
    