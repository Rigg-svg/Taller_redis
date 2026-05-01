from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import redis

app = FastAPI(title="API de Cursos con Redis")

# -------------------------------------------------
# PARTE 1: completar la conexión a Redis
# -------------------------------------------------
r = redis.Redis(
    host="localhost",
    port=6379,
    decode_responses=True,
    db=1
)

# -------------------------------------------------
# Modelo de datos
# -------------------------------------------------
class Curso(BaseModel):
    id: int
    nombre: str
    categoria: str
    cupos: int

# -------------------------------------------------
# Endpoint base
# -------------------------------------------------
@app.get("/")
def inicio():
    return {"mensaje": "API de cursos con Redis"}


@app.post("/cursos")
def crear_curso(curso: Curso):
    clave = f"curso:{curso.id}"

    if r.exists(clave):
        raise HTTPException(status_code=400, detail="El curso ya existe")

    # HASH
    r.hset(clave, "id", str(curso.id))
    r.hset(clave, "nombre", curso.nombre)
    r.hset(clave, "categoria", curso.categoria)
    r.hset(clave, "cupos", str(curso.cupos))

    # LIST
    r.lpush("cursos", str(curso.id))

    # STRING
    # PISTA: usar INCR o GET/SET
    total = r.incr("total_cursos")

    # SET
    # PISTA: guardar categorías sin repetir
    r.sadd("categorias", curso.categoria)

    return {
        "mensaje": "Curso creado correctamente",
        "curso_id": curso.id,
        "total_cursos": total
    }


@app.get("/cursos")
def listar_cursos():
    ids = r.lrange("cursos", 0, -1)
    return {"cursos": ids}


@app.get("/cursos/total")
def total_cursos():

    total = r.get("total_cursos")

    print(total)

    if total is None:
        total = 0
    else:
        total = int(total) 

    return {
        "total_cursos": total
        }


@app.get("/cursos/{id}")
def obtener_curso(id: int):
    clave = f"curso:{id}"

    if not r.exists(clave):
        raise HTTPException(status_code=404, detail="Curso no encontrado")
    

    curso = r.hgetall(clave)
    return curso


@app.get("/categorias")
def listar_categorias():
    categorias = r.smembers("categorias")
    return {"categorias": list(categorias)}


@app.delete("/cursos/{id}")
def eliminar_curso(id: int):
    clave = f"curso:{id}"

    if not r.exists(clave):
        raise HTTPException(status_code=404, detail="Curso no encontrado")

    r.delete(clave)
    r.lrem("cursos", 0, str(id))

    return {"mensaje": "Curso eliminado correctamente"}

# -------------------------------------------------
