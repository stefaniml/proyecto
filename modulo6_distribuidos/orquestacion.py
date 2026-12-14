"""Módulo 6 · Semana 13 — Orquestación: el despliegue del servicio de reservas.

La práctica dirigida de la semana 13 cierra con un análisis, no con una
ejecución: se lee un Deployment de Kubernetes y se responde qué hace. Aquí se
hace lo mismo con el servicio de reservas del hotel, que atiende a las tres
sedes y debe seguir en pie aunque se caiga una máquina.

Un Deployment declara el ESTADO DESEADO, no los pasos para llegar a él. Uno
dice "quiero tres copias del servicio" y el orquestador se encarga del resto:
si un pod muere o se apaga el nodo donde corría, levanta otro hasta volver a
tres. Es el mismo principio que los latidos de latidos.py, pero con la
reacción incluida.

El manifiesto se construye aquí como diccionario y de ahí se escribe el YAML,
de modo que el archivo que imprime el programa siempre es válido. NO se
despliega: el entorno del curso no tiene clúster, así que las respuestas se
apoyan en el funcionamiento documentado de Kubernetes y no en una ejecución.
"""

REPLICAS = 3                   # una por sede: Miraflores, Callao y Surco
IMAGEN = "nginx:1.27"
LIMITES = {"memory": "128Mi", "cpu": "250m"}

MANIFIESTO = {
    "apiVersion": "apps/v1",
    "kind": "Deployment",
    "metadata": {"name": "reservas"},
    "spec": {
        "replicas": REPLICAS,
        "selector": {"matchLabels": {"app": "reservas"}},
        "template": {
            "metadata": {"labels": {"app": "reservas"}},
            "spec": {"containers": [{
                "name": "web",
                "image": IMAGEN,
                "resources": {"limits": dict(LIMITES)},
            }]},
        },
    },
}


def yaml_texto():
    """El manifiesto escrito como YAML, tal como iría en reservas.yaml."""
    c = MANIFIESTO["spec"]["template"]["spec"]["containers"][0]
    return "\n".join([
        f'apiVersion: {MANIFIESTO["apiVersion"]}',
        f'kind: {MANIFIESTO["kind"]}',
        "metadata:",
        f'  name: {MANIFIESTO["metadata"]["name"]}',
        "spec:",
        f'  replicas: {MANIFIESTO["spec"]["replicas"]}',
        "  selector:",
        '    matchLabels: {app: reservas}',
        "  template:",
        "    metadata:",
        '      labels: {app: reservas}',
        "    spec:",
        "      containers:",
        f'        - name: {c["name"]}',
        f'          image: {c["image"]}',
        "          resources:",
        f'            limits: {{memory: "{LIMITES["memory"]}", cpu: "{LIMITES["cpu"]}"}}',
    ])


def es_yaml_valido():
    """Comprueba que el texto se vuelve a leer igual. Sin PyYAML, no opina."""
    try:
        import yaml
    except ImportError:
        return None
    return yaml.safe_load(yaml_texto()) == MANIFIESTO


def pods_en_pie():
    """El estado deseado: cuántas copias mantiene el orquestador."""
    return MANIFIESTO["spec"]["replicas"]


def si_cae_un_pod():
    """Qué pasa cuando muere una copia (o el nodo que la alojaba)."""
    return (f"El estado real baja a {REPLICAS - 1} y deja de coincidir con el "
            f"deseado, que es {REPLICAS}; el orquestador crea otro pod, en otro "
            f"nodo si hace falta, hasta volver a {REPLICAS}. El servicio no se "
            f"interrumpe porque las demás copias siguen atendiendo.")


def escalar_a(n):
    """La orden que cambia el estado deseado sin tocar el archivo."""
    nombre = MANIFIESTO["metadata"]["name"]
    return f"kubectl scale deployment {nombre} --replicas={n}"


def que_fija_limits():
    """El tope de recursos de CADA contenedor, no del conjunto."""
    return (f'limits pone un techo por contenedor: {LIMITES["memory"]} de memoria '
            f'y {LIMITES["cpu"]} de CPU, es decir, un cuarto de núcleo. Si el '
            f'proceso pasa del tope de memoria lo matan y lo reinician; si pasa '
            f'del de CPU no lo matan, lo frenan. Son los cgroups de la semana 12 '
            f'expresados en el manifiesto.')


def respuestas():
    """Las cuatro preguntas de la práctica, con su respuesta."""
    return [
        ("Pods que mantiene el orquestador", str(pods_en_pie())),
        ("Qué ocurre si cae un pod o un nodo", si_cae_un_pod()),
        ("Orden para escalar a 6 réplicas", escalar_a(6)),
        ("Qué fija limits", que_fija_limits()),
    ]


ORDENES = [
    ("kubectl apply -f reservas.yaml", "aplica el manifiesto"),
    ("kubectl get pods -l app=reservas -o wide", "lista los pods y sus nodos"),
    ("kubectl scale deployment reservas --replicas=6", "cambia el estado deseado"),
    ("kubectl delete pod <nombre>", "prueba: el orquestador lo repone"),
]


def demostrar():
    print("  reservas.yaml (no se despliega: el entorno no tiene clúster)")
    for linea in yaml_texto().splitlines():
        print(f"      {linea}")
    valido = es_yaml_valido()
    print(f"\n  YAML válido: {'sí' if valido else 'no comprobado (falta PyYAML)'}")
    print("\n  Análisis del manifiesto:")
    for pregunta, respuesta in respuestas():
        print(f"    - {pregunta}: {respuesta}")


if __name__ == "__main__":
    demostrar()
