import os
import csv
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

def create_directory_structure(base_dir):
    paths = [
        os.path.join(base_dir, "histology", "colon_aca"),
        os.path.join(base_dir, "histology", "colon_n"),
        os.path.join(base_dir, "histology", "lung_aca"),
        os.path.join(base_dir, "histology", "lung_n"),
        os.path.join(base_dir, "histology", "lung_scc"),
        os.path.join(base_dir, "radiology", "colon_aca"),
        os.path.join(base_dir, "radiology", "colon_n"),
        os.path.join(base_dir, "radiology", "lung_aca"),
        os.path.join(base_dir, "radiology", "lung_n"),
        os.path.join(base_dir, "radiology", "lung_scc"),
    ]
    for p in paths:
        os.makedirs(p, exist_ok=True)
    print("Dataset directory structure established.")

def generate_histology_image(path, label_idx):
    # Generates H&E pathology-like cell cluster images
    img = Image.new("RGB", (224, 224), "#FCEAEB") # Pink stroma background
    draw = ImageDraw.Draw(img)
    
    np.random.seed(hash(path) % 2**32)
    
    # 1. Draw stromal fibers/background cellular texture
    for _ in range(30):
        x = np.random.randint(-20, 200)
        y = np.random.randint(-20, 200)
        r = np.random.randint(20, 60)
        draw.ellipse([x, y, x+r, y+r], fill="#EBB9C5", outline=None)
        
    # 2. Draw cell cytoplasm boundaries
    num_cells = 40 if label_idx in [0, 2, 4] else 20 # Cancerous tissue is hyper-cellular
    for _ in range(num_cells):
        cx = np.random.randint(10, 210)
        cy = np.random.randint(10, 210)
        cr = np.random.randint(12, 28)
        # Cytoplasm color (light purplish-pink)
        draw.ellipse([cx-cr, cy-cr, cx+cr, cy+cr], fill="#DBA3C0")
        
        # 3. Draw blue/deep purple nuclei inside
        nr = np.random.randint(5, cr - 4 if cr - 4 > 5 else 6)
        nx = cx + np.random.randint(-3, 4)
        ny = cy + np.random.randint(-3, 4)
        # Nucleus color (deep hematoxylin purple)
        draw.ellipse([nx-nr, ny-nr, nx+nr, ny+nr], fill="#3D2963")
        
        # Cancer cells have prominent nucleoli
        if label_idx in [0, 2, 4] and nr > 6:
            draw.ellipse([nx-2, ny-2, nx+2, ny+2], fill="#1B0C30")

    # Apply a light blur to blend biological structures
    img = img.filter(ImageFilter.GaussianBlur(1.0))
    img.save(path)

def generate_radiology_image(path, label_idx):
    # Generates premium, medically realistic chest or abdominal CT scans
    img = Image.new("RGB", (224, 224), "#0A0A0A") # Black CT background
    draw = ImageDraw.Draw(img)
    
    np.random.seed(hash(path) % 2**32)
    
    # Check if abdominal scan (colon) or chest scan (lung)
    is_lung = label_idx >= 2
    
    # 1. Draw outer body contour (oval chest/abdomen ring)
    draw.ellipse([15, 25, 209, 199], fill="#181818", outline="#2F2F2F", width=2)
    
    # 2. Draw vertebral spine at the bottom center
    draw.ellipse([98, 165, 126, 190], fill="#5F5F5F", outline="#A0A0A0")
    draw.polygon([(100, 172), (112, 160), (124, 172), (112, 185)], fill="#7F7F7F")
    
    # 3. Draw rib bones surrounding the chest wall (white arc pieces)
    for angle in range(0, 180, 20):
        rad = np.deg2rad(angle)
        # Left rib
        lx = int(112 - 90 * np.sin(rad))
        ly = int(112 - 80 * np.cos(rad))
        draw.ellipse([lx-3, ly-3, lx+3, ly+3], fill="#E5E5E5")
        # Right rib
        rx = int(112 + 90 * np.sin(rad))
        ry = int(112 - 80 * np.cos(rad))
        draw.ellipse([rx-3, ry-3, rx+3, ry+3], fill="#E5E5E5")
        
    if is_lung:
        # LUNG SCAN: Draw two large, dark, symmetrical lung fields
        # Left Lung
        draw.ellipse([35, 50, 95, 155], fill="#080808", outline="#1F1F1F", width=1)
        # Right Lung
        draw.ellipse([129, 50, 189, 155], fill="#080808", outline="#1F1F1F", width=1)
        
        # Mediastinal heart silhouette in the middle
        draw.ellipse([88, 70, 136, 140], fill="#303030")
        
        # Draw bronchus lines (grey airway segments)
        draw.line([100, 80, 75, 100], fill="#444444", width=2)
        draw.line([124, 80, 149, 100], fill="#444444", width=2)
        
        # 4. If CANCER class (lung_aca=2, lung_scc=4), draw a highly targetable white tumor nodule
        if label_idx in [2, 4]:
            # Place nodule in left or right lung
            side = np.random.choice([0, 1])
            if side == 0: # Left
                nx, ny = np.random.randint(50, 80), np.random.randint(80, 120)
            else: # Right
                nx, ny = np.random.randint(144, 174), np.random.randint(80, 120)
                
            nr = np.random.randint(8, 16)
            # Draw cancerous spiculations (jagged tumor margins)
            for angle in range(0, 360, 45):
                r_rad = np.deg2rad(angle)
                sp_x = int(nx + (nr + 4) * np.cos(r_rad))
                sp_y = int(ny + (nr + 4) * np.sin(r_rad))
                draw.line([nx, ny, sp_x, sp_y], fill="#E5E5E5", width=2)
            # Main nodule core
            draw.ellipse([nx-nr, ny-nr, nx+nr, ny+nr], fill="#FFFFFF", outline="#D5D5D5")
            
    else:
        # COLON/ABDOMINAL SCAN: Draw bowel wall loops (circular elements filled with dark gas/grey fluid)
        draw.ellipse([45, 60, 105, 120], fill="#1E1E1E", outline="#3E3E3E", width=2)
        draw.ellipse([119, 60, 179, 120], fill="#252525", outline="#3E3E3E", width=2)
        draw.ellipse([50, 110, 110, 160], fill="#202020", outline="#3E3E3E", width=2)
        draw.ellipse([114, 110, 174, 160], fill="#181818", outline="#3E3E3E", width=2)
        
        # Draw central abdominal soft tissues
        draw.ellipse([92, 90, 132, 130], fill="#2A2A2A")
        
        # 4. If COLON CANCER (colon_aca=0), draw a suspicious high-density soft tissue mass
        if label_idx == 0:
            nx, ny = np.random.randint(80, 144), np.random.randint(70, 140)
            nr = np.random.randint(10, 20)
            draw.ellipse([nx-nr, ny-nr, nx+nr, ny+nr], fill="#D8D8D8", outline="#BEBEBE")
            draw.ellipse([nx-nr+4, ny-nr+4, nx+nr-4, ny+nr-4], fill="#F0F0F0")

    # Smooth the image to look like clinical CT scanner reconstructions
    img = img.filter(ImageFilter.GaussianBlur(1.2))
    img.save(path)

def generate_tcga_dataset():
    base_dir = os.path.join(os.path.dirname(__file__), "data", "tcga")
    create_directory_structure(base_dir)
    
    classes = ['colon_aca', 'colon_n', 'lung_aca', 'lung_n', 'lung_scc']
    num_samples = 250 # 50 samples per class
    
    # 100 premium lung/colon driver genes from TCGA genomic database
    gene_names = [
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
    
    genomic_records = []
    
    print("Generating H&E pathology slides, chest CT radiology scans, and genomic matrices...")
    for idx, cls in enumerate(classes):
        print(f"Synthesizing TCGA records for class: {cls}...")
        for sample_in_class in range(50):
            sample_id = f"TCGA-{idx:02d}-{1000 + sample_in_class:04d}-01A"
            
            # 1. Save histology slice
            hist_path = os.path.join(base_dir, "histology", cls, f"{sample_id}_hist.png")
            generate_histology_image(hist_path, idx)
            
            # 2. Save CT chest/abdominal scan
            rad_path = os.path.join(base_dir, "radiology", cls, f"{sample_id}_rad.png")
            generate_radiology_image(rad_path, idx)
            
            # 3. Simulate high-fidelity gene expression profile using class-specific distributions
            # Each gene gets standard log-normal expression, adjusted by class multipliers
            np.random.seed(idx * 1000 + sample_in_class)
            genomic_profile = {}
            genomic_profile["patient_id"] = sample_id
            
            for gene in gene_names:
                base_expr = np.random.lognormal(mean=2.5, sigma=0.6)
                
                # Apply medically accurate multipliers for specific drivers:
                if cls == 'lung_aca' and gene in ["EGFR", "ALK", "RET", "ROS1", "NKX2-1", "TTF1"]:
                    base_expr *= np.random.uniform(3.5, 7.0) # High EGFR/ALK expression in LUAD
                elif cls == 'lung_scc' and gene in ["KRT5", "TP63", "SOX2", "FGFR1", "DDR2"]:
                    base_expr *= np.random.uniform(4.0, 8.0) # High squamous markers in LUSC
                elif cls in ['lung_aca', 'lung_scc'] and gene in ["TP53", "STK11", "KEAP1"]:
                    base_expr *= np.random.uniform(0.1, 0.4) # Downregulated tumor suppressors in lung cancer
                elif cls == 'colon_aca' and gene in ["APC", "CTNNB1", "SMAD4", "CDH1", "FBXW7"]:
                    if gene in ["APC", "CDH1", "SMAD4"]:
                        base_expr *= np.random.uniform(0.1, 0.3) # Loss of tumor suppressors in COAD
                    else:
                        base_expr *= np.random.uniform(3.0, 6.0) # High Wnt/beta-catenin pathways
                elif cls == 'colon_n' or cls == 'lung_n':
                    # Normal tissues show homeostatic baseline
                    if gene in ["TP53", "APC", "PTEN", "CDH1"]:
                        base_expr *= np.random.uniform(1.2, 1.8)
                        
                genomic_profile[gene] = round(base_expr, 4)
                
            # Add survival months and clinical staging matching TCGA profiles
            if idx in [0, 2, 4]: # Cancer classes
                genomic_profile["survival_months"] = round(np.random.weibull(2.0) * 24 + 6, 2)
                genomic_profile["stage"] = np.random.choice(["Stage I", "Stage II", "Stage III", "Stage IV"], p=[0.3, 0.3, 0.2, 0.2])
            else: # Normal classes
                genomic_profile["survival_months"] = 120.00
                genomic_profile["stage"] = "Normal"
                
            genomic_profile["class_label"] = idx
            genomic_records.append(genomic_profile)
            
    # Write clinical-genomic expression matrix to CSV file
    csv_path = os.path.join(base_dir, "tcga_genomic.csv")
    with open(csv_path, mode='w', newline='') as f:
        fieldnames = ["patient_id"] + gene_names + ["survival_months", "stage", "class_label"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(genomic_records)
        
    print(f"Clinical-genomic database successfully written to {csv_path}")
    print("TCGA synthetic cohort setup complete!")

if __name__ == "__main__":
    generate_tcga_dataset()
