import numpy as np
import cv2
from pathlib import Path


def imread_unicode(path):
    """cv2.imread falha em caminhos com acentos no Windows; imdecode lê o arquivo em binário."""
    p = Path(path)
    data = np.fromfile(p, dtype=np.uint8)
    if data.size == 0:
        return None
    return cv2.imdecode(data, cv2.IMREAD_COLOR)

print("Iniciando calibração...")

# --- CONFIGURAÇÕES ---
# Defina o número de "cantos internos" do seu tabuleiro (colunas, linhas)
# Se o tabuleiro é 8x7 quadrados, os cantos internos são 7x6
CHECKERBOARD = (9, 6)
square_size = 23.8  # Tamanho do quadrado em mm (opcional, para escala real)

# Critério de parada para o refinamento da detecção (sub-pixel)
criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.001)

# Preparar pontos 3D reais (0,0,0), (1,0,0), (2,0,0) ... (6,5,0)
objp = np.zeros((CHECKERBOARD[0] * CHECKERBOARD[1], 3), np.float32)
objp[:, :2] = np.mgrid[0:CHECKERBOARD[0], 0:CHECKERBOARD[1]].T.reshape(-1, 2)
objp *= square_size

# Listas para armazenar pontos do mundo real e pontos da imagem
objpoints = [] # Pontos 3D
imgpoints = [] # Pontos 2D

# Carregar imagens (caminho relativo ao script; suporta pasta com acentos no Windows)
base = Path(__file__).resolve().parent
images = sorted(base.glob("1xiphone/*.jpg"))

for fname in images:
    img = imread_unicode(fname)
    if img is None:
        print(f"Não foi possível abrir: {fname}")
        continue
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # 1. Encontrar os cantos do tabuleiro
    ret, corners = cv2.findChessboardCorners(gray, CHECKERBOARD, None)

    if ret:
        objpoints.append(objp)

        # 2. Refinar as coordenadas para precisão sub-pixel
        corners2 = cv2.cornerSubPix(gray, corners, (11, 11), (-1, -1), criteria)
        imgpoints.append(corners2)

        # Opcional: Desenhar e mostrar os cantos detectados
        cv2.drawChessboardCorners(img, CHECKERBOARD, corners2, ret)
        cv2.imshow('Detecção', img)
        cv2.waitKey(100)

cv2.destroyAllWindows()

# 3. Calibração (Método de Zhang)
# Retorna a matriz intrínseca (mtx) e coeficientes de distorção (dist)
if not objpoints:
    raise SystemExit(
        "Nenhuma imagem válida com tabuleiro detectado. "
        "Confira CHECKERBOARD, as fotos em calibração/ e os avisos acima."
    )

ret, mtx, dist, rvecs, tvecs = cv2.calibrateCamera(objpoints, imgpoints, gray.shape[::-1], None, None)

print("Matriz da Câmera (Intrínseca):\n", mtx)
print("\nCoeficientes de Distorção:\n", dist)

# 4. Salvar os resultados para uso futuro
np.savez("calib_data.npz", mtx=mtx, dist=dist)