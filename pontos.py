import cv2
import numpy as np
import csv
from pathlib import Path
from typing import Tuple

# 1. PONTOS DO MUNDO (Definidos na Questão 01 e 02)
# Coordenadas em mm [X, Y, Z]
PONTOS_MUNDO = np.array([
    [0.0, 0.0, 6500.0],      # P1
    [200.0, -30.0, 1500.0],  # P2
    [300.0, -80.0, 5000.0],  # P3
    [80.0, 20.0, 2000.0],    # P4
    [90.0, -10.0, 2500.0],   # P5
], dtype=np.float64)

def matriz_projecao(mtx: np.ndarray, R: np.ndarray, tvec: np.ndarray) -> np.ndarray:
    """Calcula P = K @ [R | t]"""
    Rt = np.hstack((R, tvec))
    return mtx @ Rt

def projeta_pontos(P: np.ndarray, pontos_xyz: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """Projeta pontos 3D para o plano da imagem 2D e retorna (u, v) e w."""
    ones = np.ones((pontos_xyz.shape[0], 1), dtype=np.float64)
    Xh = np.hstack((pontos_xyz, ones))  # Coordenadas homogéneas
    proj = (P @ Xh.T).T                 # Projeção
    
    w = proj[:, 2]  # Coordenada Z no referencial da câmara (profundidade)
    with np.errstate(invalid="ignore", divide="ignore"):
        u = proj[:, 0] / w
        v = proj[:, 1] / w
    return np.column_stack((u, v)), w

def salvar_resultados_csv(caminho_saida: Path, resultados: list):
    """Guarda a tabela de resultados num ficheiro CSV."""
    headers = ["Ponto", "u (pixel)", "v (pixel)", "w (Zc)", "Status"]
    with open(caminho_saida, mode='w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(resultados)
    print(f"CSV gerado: {caminho_saida}")

def processar_camera(nome_camera: str, npz_path: Path, largura: int, altura: int):
    """Executa a calibração para uma câmara e guarda os resultados."""
    if not npz_path.is_file():
        print(f"⚠️ Ficheiro não encontrado para {nome_camera}: {npz_path}")
        return

    # Carregar matriz intrínseca da sua calibração
    data = np.load(npz_path)
    mtx = data["mtx"]

    # Parâmetros Extrínsecos fornecidos no enunciado (Questão 01)
    # Matriz de Rotação R_C^M
    R = np.array([[0, 1, 0], 
                  [1, 0, 0], 
                  [0, 0, -1]], dtype=np.float64)
    
    # Vetor de Translação T (2000 mm)
    tvec = np.array([[0.0], [0.0], [2000.0]], dtype=np.float64)
    
    # Calcular Projeção
    P = matriz_projecao(mtx, R, tvec)
    uv, w = projeta_pontos(P, PONTOS_MUNDO)
    
    resultados_lista = []
    print(f"\n>>> RESULTADOS: {nome_camera} ({largura}x{altura})")
    print(f"{'Ponto':<7} | {'u':<10} | {'v':<10} | {'w (Zc)':<10} | Status")
    print("-" * 65)
    
    for i, (coord, wi) in enumerate(zip(uv, w)):
        u_pix, v_pix = coord
        # CRITÉRIO: Dentro da resolução E com profundidade positiva (frente da câmara)
        dentro = (0 <= u_pix < largura) and (0 <= v_pix < altura) and (wi > 0)
        status = "DENTRO" if dentro else "FORA"
        
        resultados_lista.append([f"P{i+1}", f"{u_pix:.2f}", f"{v_pix:.2f}", f"{wi:.2f}", status])
        print(f"P{i+1:<6} | {u_pix:<10.2f} | {v_pix:<10.2f} | {wi:<10.2f} | {status}")

    # Salvar ficheiro CSV na pasta de resultados da câmara
    csv_nome = npz_path.parent / f"verificacao_pontos_{nome_camera}.csv"
    salvar_resultados_csv(csv_nome, resultados_lista)

if __name__ == "__main__":
    # Caminho base do script
    base_folder = Path(__file__).resolve().parent
    
    # Lista de câmaras para processar (Questão 02 pede DUAS câmaras)
    # Ajuste a resolução (res) para a resolução real das suas fotos se necessário
    lista_cameras = [
        {
            "nome": "05xiphone", 
            "npz": base_folder / "05xiphone" / "resultado" / "calib_data.npz", 
            "res": (3024, 4032)
        },
        {
            "nome": "1xiphone",  
            "npz": base_folder / "1xiphone" / "resultado" / "calib_data.npz",  
            "res": (3024, 4032)
        }
    ]

    for cam in lista_cameras:
        processar_camera(cam["nome"], cam["npz"], cam["res"][0], cam["res"][1])