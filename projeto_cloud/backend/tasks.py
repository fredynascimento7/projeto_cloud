import random
import time
from celery import Celery

# Inicializa o Celery apontando para o Redis como Broker (fila de mensagens)
celery_app = Celery(
    "tasks",
    broker="redis://redis:6379/0",
    backend="rpc://"
)

@celery_app.task
def calcular_pi_monte_carlo(sub_iteracoes):
    """
    Executa uma fração do cálculo de Monte Carlo de forma isolada.
    """
    dentro_do_circulo = 0
    
    for _ in range(sub_iteracoes):
        x = random.uniform(-1, 1)
        y = random.uniform(-1, 1)
        # Equação do círculo: x² + y² <= 1
        if x**2 + y**2 <= 1:
            dentro_do_circulo += 1
            
    return dentro_do_circulo
