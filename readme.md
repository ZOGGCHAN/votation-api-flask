# Sistema de Votaciones - Prueba Técnica New Inntech

API REST desarrollada en Python con Flask y SQLAlchemy para gestionar votantes, candidatos y el registro de votos con validaciones de negocio.

## Endpoints Disponibles

- `GET /`: Mensaje de bienvenida.
- `GET /candidates`: Lista todos los candidatos y sus conteos de votos actuales.
- `GET /voters`: Lista todos los votantes registrados y su estado de voto.
- `POST /voters`: Registra un nuevo votante (Requiere JSON: `name`, `email`).
- `POST /votes`: Ejerce el voto (Requiere JSON: `voter_id`, `candidate_id`).
