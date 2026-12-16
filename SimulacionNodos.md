# Simulación de trabajo en 3 nodos (una capa por integrante)

Cada integrante usa **su propia máquina (nodo)**, clona el mismo repositorio y trabaja **solo los archivos de su capa**.
Al final se integran las ramas y se ejecuta el proyecto en Docker.

| Nodo | Integrante | Capa | Rama | Archivos que le pertenecen |
|------|-----------|------|------|----------------------------|
| 1 | Kevin Robles | Presentación | `nodo1-presentacion` | `eventos/views.py`, `eventos/forms.py`, `eventos/urls.py`, `eventos/templates/` |
| 2 | Carlos Espinoza | Lógica de negocio | `nodo2-negocio` | `eventos/services.py` |
| 3 | Jeimy Torres | Acceso a datos | `nodo3-datos` | `eventos/models.py`, `eventos/repositories.py`, `eventos/migrations/`, `eventos/admin.py` |

> Regla: nadie edita archivos de otra capa. Si necesitas algo de otra capa, se lo pides a su responsable.
> Así los merges no tienen conflictos.

## 1. Preparación (en cada nodo)

```bash
git clone https://github.com/Kevrc/NCapas.git
cd NCapas
git checkout nodo1-presentacion   # nodo2-negocio  |  nodo3-datos
```

## 2. Qué hace cada nodo (ya está preparado)

El ejemplo de la demo es el campo **email de Árbitro**. Ya está implementado, un commit por capa, y las tres ramas
(`nodo1-presentacion`, `nodo2-negocio`, `nodo3-datos`) contienen el proyecto completo y funcionando.
Cada integrante solo cambia a su rama, levanta Docker y muestra **su** commit:

| Nodo | Capa | Commit que debe mostrar | Qué se ve funcionando |
|------|------|-------------------------|-----------------------|
| 3 | Datos | `feat(arbitro): campo email en el modelo, migración y admin` | En el admin de Django y en la base de datos aparece la columna `email` |
| 2 | Negocio | `feat(arbitro): normalizar el email y rechazar correos duplicados` | Crear dos árbitros con el mismo correo (o en mayúsculas) da error |
| 1 | Presentación | `feat(arbitro): campo email en ArbitroForm...` y `...mostrar el email en el formulario, la lista y el detalle` | El formulario, la lista y el detalle de árbitros muestran el correo |

```bash
git log --oneline -4                       # se ven los 4 commits del email
git show <hash-de-tu-commit> --stat        # los archivos de TU capa
```

## 3. Levantar el proyecto en cada nodo

```bash
git fetch && git checkout <tu-rama> && git pull
docker compose up --build
```

Abre http://localhost:8000/arbitros/crear/ y prueba el correo.

## 4. Ejecutar el proyecto en Docker (detalles)

```bash
docker compose up --build            # http://localhost:8000
# si el 8000 está ocupado:
WEB_PORT=8010 docker compose up --build
```

Las migraciones se aplican solas al iniciar. Para ver el estado de los contenedores y las pruebas:

```bash
docker compose ps
docker compose exec web python manage.py test
```

## 5. Guion sugerido para el video de 2 min

1. (Cada integrante, ~30 s) en su máquina: `git checkout <su-rama>`, muestra los archivos de su capa y su commit del email (`git show --stat`).
2. `docker compose up --build` (se ven las migraciones aplicándose).
3. Abrir `/arbitros/crear/`, crear un árbitro con correo y mostrarlo en la lista y el detalle.
4. Intentar repetir el correo y mostrar el error de la capa de negocio.
