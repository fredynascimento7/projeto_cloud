from fastapi import FastAPI
from celery import group
from tasks import celery_app, calcular_pi_monte_carlo
import time

app = FastAPI(title="Simulador de Tarefas Científicas - API")

# Guardamos o objeto do resultado direto na memória da API
historico_resultados = {}

@app.post("/processar")
def disparar_processamento(total_iteracoes: int, num_workers: int):
    inicio_tempo = time.time()
    iteracoes_por_worker = total_iteracoes // num_workers
    
    # Cria e dispara o grupo de tarefas paralelas
    tarefas = [calcular_pi_monte_carlo.s(iteracoes_por_worker) for _ in range(num_workers)]
    grupo_disparado = group(tarefas).apply_async()
    
    # Salva o objeto do resultado direto na memória usando o ID como chave
    historico_resultados[grupo_disparado.id] = {
        "objeto_resultado": grupo_disparado,
        "total_iteracoes": total_iteracoes,
        "num_workers": num_workers,
        "inicio_tempo": inicio_tempo
    }
    
    return {"grupo_id": grupo_disparado.id, "status": "Processando"}

@app.get("/resultado/{grupo_id}")
def obtener_resultado(grupo_id: str):
    dados = historico_resultados.get(grupo_id)
    
    if not dados:
        return {"status": "Não encontrado"}
        
    resultado_grupo = dados["objeto_resultado"]
    
    # Verifica se os workers terminaram
    if not resultado_grupo.ready():
        return {"status": "Processando"}
        
    # Processamento concluído!
    fim_tempo = time.time()
    tempo_total = fim_tempo - dados["inicio_tempo"]
    
    try:
        # Coleta os resultados da fila
        pontos_no_circulo_total = sum(resultado_grupo.get())
        total_iteracoes = dados["total_iteracoes"]
        
        pi_estimado = 4 * (pontos_no_circulo_total / total_iteracoes)
        
        return {
            "status": "Concluído",
            "pi_resultado": pi_estimado,
            "tempo_execucao_segundos": round(tempo_total, 4),
            "workers_utilizados": dados["num_workers"]
        }
    except Exception as e:
        return {"status": "Erro", "detalhe": str(e)}
