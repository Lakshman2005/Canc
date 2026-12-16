import os
import torch
from torchvision import transforms
from PIL import Image, ImageFilter
from torch.utils.data import Dataset, DataLoader
import numpy as np

import csv

class AdvancedCancerDataset(Dataset):
    def __init__(self, root_dir, transform=None, radiology_transform=None):
        self.root_dir = root_dir
        self.transform = transform
        self.radiology_transform = radiology_transform or transform
        self.samples = []
        
        self.class_to_idx = {
            'colon_aca': 0,
            'colon_n': 1,
            'lung_aca': 2,
            'lung_n': 3,
            'lung_scc': 4
        }
        self.idx_to_class = {v: k for k, v in self.class_to_idx.items()}

        self.gene_names = [
            "EGFR", "KRAS", "TP53", "ALK", "STK11", "KEAP1", "PTEN", "MET", "BRAF", "PIK3CA",
            "MYC", "RB1", "NF1", "CDKN2A", "NKX2-1", "TTF1", "KRT5", "TP63", "SOX2", "FGFR1",
            "DDR2", "AKT1", "NFE2L2", "CDH1", "APC", "CTNNB1", "SMAD4", "FBXW7", "BRAF_V600E", "PIK3R1",
            "MAP2K1", "HRAS", "NRAS", "RET", "ROS1", "NTRK1", "NTRK2", "NTRK3", "ERBB2", "ERBB3",
            "MDM2", "CCND1", "CCNE1", "CDK4", "CDK6", "E2F1", "RB2", "E2F2", "PTCH1", "SMO",
            "GLI1", "SUFU", "CREBBP", "EP300", "ARID1A", "SMARCA4", "PBRM1", "BAP1", "SETD2", "KDM6A",
            "MLL2", "MLL3", "EZH2", "UTX", "ASXL1", "DNMT3A", "TET2", "IDH1", "IDH2", "VHL",
            "HIF1A", "EPAS1", "TSC1", "TSC2", "RHEB", "MTOR", "RICTOR", "RAPTOR", "RPS6KB1", "EIF4EBP1",
            "VEGFA", "FLT1", "KDR", "FLT4", "PDGFA", "PDGFB", "PDGFRB", "FGFR2", "FGFR3", "FGFR4",
            "FGF1", "FGF2", "HGF", "IGF1", "IGF2", "IGF1R", "INS", "INSR", "IRS1", "IRS2"
        ]

        csv_path = os.path.join(root_dir, "tcga_genomic.csv")
        with open(csv_path, mode='r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                patient_id = row["patient_id"]
                label = int(row["class_label"])
                class_name = self.idx_to_class[label]
                
                # Fetch authentic paths for histology and radiology
                hist_path = os.path.join(root_dir, "histology", class_name, f"{patient_id}_hist.png")
                rad_path = os.path.join(root_dir, "radiology", class_name, f"{patient_id}_rad.png")
                
                # Parse 100-dim real gene expression values
                genomic_vec = np.array([float(row[gene]) for gene in self.gene_names], dtype=np.float32)
                
                self.samples.append({
                    "patient_id": patient_id,
                    "hist_path": hist_path,
                    "rad_path": rad_path,
                    "genomic_features": genomic_vec,
                    "label": label,
                    "survival_months": float(row["survival_months"]),
                    "stage": row["stage"]
                })

    def __len__(self):
        return len(self.samples)

    def __getitem__(self, idx):
        sample = self.samples[idx]
        hist_image = Image.open(sample["hist_path"]).convert('RGB')
        rad_image = Image.open(sample["rad_path"]).convert('RGB')
        
        if self.transform:
            hist_image = self.transform(hist_image)
            rad_image = self.radiology_transform(rad_image)
            
        genomic_features = torch.from_numpy(sample["genomic_features"])
        label = sample["label"]
        mask = torch.ones(3) 
        
        return hist_image, rad_image, genomic_features, label, mask

def get_dataloaders(root_dir, batch_size=32, subset_size=None):
    transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
    ])
    
    dataset = AdvancedCancerDataset(root_dir, transform=transform)
    
    if subset_size:
        indices = torch.randperm(len(dataset))[:subset_size]
        dataset = torch.utils.data.Subset(dataset, indices)
        
    train_size = int(0.8 * len(dataset))
    val_size = len(dataset) - train_size
    train_dataset, val_dataset = torch.utils.data.random_split(dataset, [train_size, val_size])
    
    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False)
    
    return train_loader, val_loader
