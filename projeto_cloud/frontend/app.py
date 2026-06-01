import streamlit as st
import requests
import time

# Configuração da página do Streamlit
st.set_page_config(page_title="Simulador Nuvem - Monte Carlo", page_icon="🛸")

st.title("🛸 Simulador de Tarefas Científicas em Nuvem")
st.write("Cálculo de $\pi$ usando o método de Monte Carlo de forma paralela e distribuída.")

# Endereço da nossa API FastAPI (nome do container definido no docker-compose)
API_URL = "http://backend:8000"

# Inputs do Usuário
st.sidebar.header("Configurações do Experimento")
total_iteracoes = st.sidebar.number_input(
    "Total de Iterações (Pontos)", 
    min_value=100000, 
    max_value=100000000, 
    value=10000000, 
    step=100000
)
num_workers = st.sidebar.slider("Quantidade de Workers para Dividir a Carga", min_value=1, max_value=8, value=1)

if st.sidebar.button("Disparar Processamento"):
    st.info(f"Enviando {total_iteracoes:,} pontos divididos em {num_workers} tarefa(s)...")
    
    # 1. Envia a requisição para a API disparar o Celery
    payload = {"total_iteracoes": total_iteracoes, "num_workers": num_workers}
    try:
        resposta = requests.post(f"{API_URL}/processar", params=payload)
        if resposta.status_code == 200:
            grupo_id = resposta.json()["grupo_id"]
            
            # 2. Cria uma barra de progresso visual simulada enquanto espera o Celery
            status_placeholder = st.empty()
            barra_progresso = st.progress(0)
            
            with st.spinner("Workers processando em paralelo..."):
                while True:
                    # Consulta o status da tarefa na API
                    checar_status = requests.get(f"{API_URL}/resultado/{grupo_id}").json()
                    
                    if checar_status["status"] == "Concluído":
                        barra_progresso.progress(100)
                        status_placeholder.success("Processamento concluído com sucesso!")
                        
                        # Exibe os resultados exigidos no trabalho
                        st.metric(label="Pi Estimado", value=f"{checar_status['pi_resultado']:.6f}")
                        
                        col1, col2 = st.columns(2)
                        col1.metric(label="Tempo de Execução", value=f"{checar_status['tempo_execucao_segundos']} seg")
                        col2.metric(label="Workers Ativos", value=checar_status['workers_utilizados'])
                        
                        # Dica para o relatório do aluno
                        st.caption("💡 Anote esses tempos para montar seu gráfico comparativo (1 worker vs N workers)!")
                        break
                    elif checar_status["status"] == "Processando":
                        status_placeholder.warning("Aguardando os workers terminarem...")
                        time.sleep(0.5)
                    else:
                        st.error("Erro ao processar as tarefas.")
                        break
        else:
            st.error("Erro ao falar com o servidor Backend.")
    except Exception as e:
        st.error(f"Erro de conexão com a API: {e}")
