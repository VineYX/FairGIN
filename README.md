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

- **Equita-Aware Deployment**: Adjusts candidate-station rankings with an income-group bonus, improving service coverage in lower-income neighborhoods while maintaining practical demand relevance.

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
### 📬 Contact

If you have any questions, please feel free to reach out:

- Yixuan Zhao: [yz776@exeter.ac.uk](mailto:yz776@exeter.ac.uk)
