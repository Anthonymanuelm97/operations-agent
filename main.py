from pydantic import ValidationError

from operations_agent.agent import Agent
from operations_agent.config import load_settings


def main() -> None:
    try:
        config = load_settings()
    except ValidationError:
        print(
            "No se pudo iniciar el asistente. Revisa la configuración en "
            ".env y compárala con .env.example."
        )
        return

    agent = Agent(config)
    print(
        "¡Bienvenido a Suministros Norte! Soy tu asistente de operaciones. "
        "Escribe 'salir' o 'exit' para terminar."
    )

    while True:
        user_message = input("Tú: ").strip()
        if user_message.lower() in {"salir", "exit"}:
            print("¡Hasta luego!")
            break
        if not user_message:
            continue

        print(f"Asistente: {agent.respond(user_message)}")


if __name__ == "__main__":
    main()
