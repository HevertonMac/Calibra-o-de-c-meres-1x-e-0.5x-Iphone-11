# Calibração de Câmeras (1x e 0.5x) - iPhone 11

Este repositório contém um conjunto de ferramentas em Python para extrair parâmetros intrínsecos e validar a visibilidade de pontos 3D nas câmeras **Wide (1x)** e **Ultra Wide (0.5x)** do iPhone 11. O projeto utiliza o método de Zhang para calibração e transformações de coordenadas para projeção de pontos.

## 📋 Sobre o Projeto

O fluxo de trabalho consiste em capturar imagens de um padrão de calibração, calcular a matriz da câmera ($K$) e os coeficientes de distorção, e validar esses parâmetros projetando pontos conhecidos do mundo real para o espaço de pixels da imagem.

## 🛠️ Requisitos de Hardware e Padrão

Para que os scripts funcionem corretamente com os valores padrão, o ambiente deve seguir estas especificações:
- **Câmera:** iPhone 11 (resolução nativa de $3024 \times 4032$ ou $4032 \times 3024$).
- **Tabuleiro (Checkerboard):** - Cantos Internos: **9x6** (colunas x linhas).
  - Tamanho do Quadrado: **23.8 mm**.

## 📂 Estrutura de Pastas Esperada

Os scripts dependem da seguinte organização de diretórios para localizar as imagens e salvar os resultados:

```text
.
├── 05xiphone/           # Fotos capturadas com a lente 0.5x
│   └── resultado/       # Pasta onde serão salvos os .npz e .csv
├── 1xiphone/            # Fotos capturadas com a lente 1x
│   └── resultado/       # Pasta onde serão salvos os .npz e .csv
├── calibracao.py
├── pontos.py
├── npztocsv.py
└── pyproject.toml