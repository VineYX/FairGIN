# FairGIN: Fairness-Aware Demand Prediction for Expanding Bike-Sharing Systems

Official implementation of our paper:  
**FairGIN: Fairness-Aware Demand Prediction for Expanding Bike-Sharing Systems**

---

### 🔍 Overview

The **FairGIN** framework addresses two closely connected challenges in expanding bike-sharing systems: predicting demand for **newly deployed stations** without historical ridership records and reducing **income-based disparities** in data-driven station expansion.

To bridge the gap between model training and real-world deployment, FairGIN introduces **Expansion-Simulated Increment Training (ESIT)**, which treats a subset of existing stations as pseudo-new stations during each training epoch. The framework further transfers knowledge from data-rich existing stations to cold-start new stations through an **attention-based knowledge transfer module**.

To support more equitable low-carbon mobility, FairGIN incorporates an **income-aware fairness objective** during model training and applies a **deployment scoring strategy** when ranking candidate new stations.

![Framework Overview](Framework.png)

---

### 🧠 Key Features

- **Expansion-Simulated Increment Training (ESIT)**: Randomly masks the historical demand of selected existing stations and treats them as pseudo-new nodes during training, reducing the mismatch between training and deployment conditions.

- **Attention-Based Knowledge Transfer**: Learns adaptive relationships between existing and new stations through soft attention, allowing the model to transfer useful demand patterns from data-rich stations.

- **Fairness-Aware Training Objective**: Introduces income-stratified regularization to reduce demand prediction disparities between advantaged and disadvantaged communities.

- **Equity-Aware Deployment Score**: Adjusts candidate-station rankings with an income-group bonus, improving service coverage in lower-income neighborhoods while maintaining practical demand relevance.

---

### 📊 Experimental Results

Extensive experiments on **NYC Citi Bike** and **Seattle Bikeshare** datasets show that FairGIN improves demand prediction accuracy while reducing income-based disparities across different urban expansion settings.

Compared with traditional forecasting methods and recent graph-based models, FairGIN achieves consistently better performance on newly deployed stations in terms of both prediction error and fairness metrics.

| Model | MAE ↓ | RMSE ↓ | RFG ↓ | IFG ↓ |
|---|---:|---:|---:|---:|
| Historical Average | - | - | - | - |
| GraphSAGE | - | - | - | - |
| STGCN | - | - | - | - |
| GAT | - | - | - | - |
| **FairGIN (Ours)** | **Best** | **Best** | **Best** | **Best** |

> ✅ FairGIN jointly improves **new-station demand prediction accuracy** and **income-stratified fairness** under dynamic network expansion.

---

### ⚖️ Deployment Strategies

We compare three candidate-station selection strategies:

- **Demand-Only Ranking**: Selects stations solely according to predicted demand.
- **Random Selection**: Serves as an uninformed reference strategy.
- **FairGIN Ranking**: Applies an equity-aware deployment score with an income-group adjustment.

The results show that demand-only ranking may favor historically high-ridership areas, while FairGIN selects a more balanced proportion of stations from disadvantaged communities without ignoring demand potential.

---

### 📁 Datasets

We integrate the following public datasets:

- 🚲 **Bike-sharing trip data** from NYC Citi Bike and Seattle Bikeshare  
- 🌦️ **Weather data**  
- 📍 **Point-of-Interest (POI) data**  
- 🚕 **Ambient urban mobility flow data**  
- 🛣️ **Road-network data**  
- 🏘️ **Neighborhood income data**  

All datasets are collected from public APIs or open-data portals. Please refer to `data/README.md` for detailed preprocessing instructions.

---

### ⚙️ Training

Install the required dependencies:

```bash
pip install -r requirements.txt
```

Train FairGIN on NYC Citi Bike:

```bash
python train.py --dataset NYC
```

Train FairGIN on Seattle Bikeshare:

```bash
python train.py --dataset Seattle
```

---

### 📈 Evaluation

Evaluate the trained model:

```bash
python evaluate.py --dataset NYC --checkpoint checkpoints/NYC_best.pt
```

Run the deployment simulation:

```bash
python deployment_simulation.py \
  --dataset NYC \
  --checkpoint checkpoints/NYC_best.pt \
  --topk 10 20 30
```

---

### 📂 Repository Structure

```text
FairGIN/
├── data/
│   └── README.md
├── configs/
│   ├── NYC.yaml
│   └── Seattle.yaml
├── models/
│   ├── fairgin.py
│   ├── esit.py
│   ├── knowledge_transfer.py
│   └── fairness_loss.py
├── utils/
├── train.py
├── evaluate.py
├── deployment_simulation.py
├── requirements.txt
├── Framework.png
└── README.md
```

---

### 📬 Contact

If you have any questions, please feel free to reach out:

- Yixuan Zhao: [yz776@exeter.ac.uk](mailto:yz776@exeter.ac.uk)
