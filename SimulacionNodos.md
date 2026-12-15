# Simulación de trabajo en 3 nodos (una capa por integrante)

Cada integrante usa **su propia máquina (nodo)**, clona el mismo repositorio y trabaja **solo los archivos de su capa**.
Al final se integran las ramas y se ejecuta el proyecto en Docker.

| Nodo | Integrante | Capa | Rama | Archivos que le pertenecen |
|------|-----------|------|------|----------------------------|
| 1 | _(nombre)_ | Presentación | `nodo1-presentacion` | `eventos/views.py`, `eventos/forms.py`, `eventos/urls.py`, `eventos/templates/` |
| 2 | _(nombre)_ | Lógica de negocio | `nodo2-negocio` | `eventos/services.py` |
| 3 | _(nombre)_ | Acceso a datos | `nodo3-datos` | `eventos/models.py`, `eventos/repositories.py`, `eventos/migrations/`, `eventos/admin.py` |

> Regla: nadie edita archivos de otra capa. Si necesitas algo de otra capa, se lo pides a su responsable.
> Así los merges no tienen conflictos.

## 1. Preparación (en cada nodo)

```bash
git clone https://github.com/Kevrc/NCapas.git
cd NCapas
git checkout nodo1-presentacion   # nodo2-negocio  |  nodo3-datos
```

## 2. Ejemplo de tarea para la demo: campo `email` en Árbitro

Un cambio pequeño que obliga a tocar las tres capas, una por nodo:

| Orden | Nodo | Qué hace |
|-------|------|----------|
| 1 | 3 – Datos | En `models.py` agrega `email = models.EmailField(blank=True, null=True)` a `Arbitro`; luego `python manage.py makemigrations`. Commit y push. |
| 2 | 2 – Negocio | En `ArbitroService._validar` normaliza el email (`strip().lower()`) y rechaza duplicados con `ArbitroRepository.exists(excluir_id, email=...)`. Commit y push. |
| 3 | 1 – Presentación | Agrega `email` a `fields`, `widgets` y `labels` de `ArbitroForm`, y al formulario y a la lista de árbitros. Commit y push. |

Cada quien hace sus commits en su máquina y los sube a su rama:

```bash
git add <archivos de tu capa>
git commit -m "feat(arbitro): <lo que hiciste en tu capa>"
git push origin <tu-rama>
```

## 3. Integración (un integrante, p. ej. el del nodo 1)

Se integra de abajo hacia arriba: datos → negocio → presentación.

```bash
git checkout main && git pull
git merge nodo3-datos
git merge nodo2-negocio
git merge nodo1-presentacion
git push origin main
```

## 4. Ejecutar el proyecto en Docker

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

1. (Cada integrante, ~20 s) muestra su máquina, su rama y los archivos de su capa.
2. Cada uno hace su commit y push (se ve en GitHub cada rama con su commit).
3. El integrante 1 hace el merge de las tres ramas.
4. `docker compose up --build` y se muestra el campo nuevo funcionando en el formulario de árbitros.
