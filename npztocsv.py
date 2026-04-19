import numpy as np
from pathlib import Path

base = Path(__file__).resolve().parent
npz_path = base / "05xiphone" / "resultado" / "calib_data.npz"
out_dir = npz_path.parent

data = np.load(npz_path)
for key, value in data.items():
    np.savetxt(out_dir / f"{key}.csv", value, delimiter=",")

print("Arquivos CSV gerados com sucesso!")
