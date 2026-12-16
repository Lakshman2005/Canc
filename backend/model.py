import torch
import torch.nn as nn
import torch.nn.functional as F
from torchvision import models
from torchvision.models import vit_b_16, ViT_B_16_Weights

class CrossAttentionFusion(nn.Module):
    def __init__(self, embed_dim, num_heads=8, dropout=0.1):
        super(CrossAttentionFusion, self).__init__()
        self.multihead_attn = nn.MultiheadAttention(embed_dim, num_heads, dropout=dropout, batch_first=True)
        self.norm = nn.LayerNorm(embed_dim)
        self.ffn = nn.Sequential(
            nn.Linear(embed_dim, embed_dim * 4),
            nn.GELU(),
            nn.Linear(embed_dim * 4, embed_dim)
        )
        self.norm2 = nn.LayerNorm(embed_dim)

    def forward(self, query, key, value):
        # query, key, value shape: (batch, seq_len, embed_dim)
        attn_output, attn_weights = self.multihead_attn(query, key, value)
        x = self.norm(query + attn_output)
        x = self.norm2(x + self.ffn(x))
        return x, attn_weights

class ConditionalGenerator(nn.Module):
    """
    Conditional Generator for generating missing modalities.
    Takes as input a condition vector (e.g., fused features) and noise.
    """
    def __init__(self, condition_dim, noise_dim=128, output_dim=768):
        super(ConditionalGenerator, self).__init__()
        self.net = nn.Sequential(
            nn.Linear(condition_dim + noise_dim, 512),
            nn.ReLU(),
            nn.Linear(512, 1024),
            nn.ReLU(),
            nn.Linear(1024, output_dim),
            nn.Tanh()
        )

    def forward(self, condition, noise):
        x = torch.cat([condition, noise], dim=1)
        return self.net(x)

class ConditionalDiscriminator(nn.Module):
    """
    Conditional Discriminator for cGAN.
    Takes as input the real/fake features and the condition.
    """
    def __init__(self, feature_dim=768, condition_dim=768):
        super(ConditionalDiscriminator, self).__init__()
        self.net = nn.Sequential(
            nn.Linear(feature_dim + condition_dim, 512),
            nn.LeakyReLU(0.2),
            nn.Linear(512, 256),
            nn.LeakyReLU(0.2),
            nn.Linear(256, 1),
            nn.Sigmoid()
        )

    def forward(self, features, condition):
        x = torch.cat([features, condition], dim=1)
        return self.net(x)

class GenomicCGANGenerator(nn.Module):
    """
    cGAN Generator specifically for synthesizing genomic features conditioned on a class label.
    """
    def __init__(self, num_classes=5, noise_dim=50, output_dim=100):
        super(GenomicCGANGenerator, self).__init__()
        self.label_emb = nn.Embedding(num_classes, 32)
        self.net = nn.Sequential(
            nn.Linear(32 + noise_dim, 128),
            nn.ReLU(),
            nn.Linear(128, output_dim)
        )
    
    def forward(self, labels, noise):
        cond = self.label_emb(labels)
        x = torch.cat([cond, noise], dim=1)
        return self.net(x)

class GenomicCGANDiscriminator(nn.Module):
    """
    cGAN Discriminator specifically for classifying genomic features as real or fake,
    conditioned on a class label.
    """
    def __init__(self, num_classes=5, input_dim=100):
        super(GenomicCGANDiscriminator, self).__init__()
        self.label_emb = nn.Embedding(num_classes, 32)
        self.net = nn.Sequential(
            nn.Linear(32 + input_dim, 128),
            nn.LeakyReLU(0.2),
            nn.Linear(128, 64),
            nn.LeakyReLU(0.2),
            nn.Linear(64, 1)
        )

    def forward(self, genomic_features, labels):
        cond = self.label_emb(labels)
        x = torch.cat([genomic_features, cond], dim=1)
        return self.net(x)

class OmicNet(nn.Module):
    def __init__(self, input_dim=100, omic_dim=768, dropout_rate=0.1):
        super(OmicNet, self).__init__()
        self.encoder = nn.Sequential(
            nn.Linear(input_dim, 256),
            nn.LayerNorm(256),
            nn.GELU(),
            nn.Dropout(p=dropout_rate),
            nn.Linear(256, 512),
            nn.LayerNorm(512),
            nn.GELU(),
            nn.Linear(512, omic_dim)
        )

    def forward(self, x):
        return self.encoder(x)

class AdvancedPathomicFusion(nn.Module):
    def __init__(self, num_classes=5, genomic_dim=100, embed_dim=768):
        super(AdvancedPathomicFusion, self).__init__()
        
        # 1. Histology Branch (ViT + CNN Hybrid)
        self.histology_vit = vit_b_16(weights=ViT_B_16_Weights.DEFAULT)
        # We want the sequence of embeddings before the final head
        self.histology_vit.heads = nn.Identity() 
        self.histology_cnn = models.resnet18(weights=models.ResNet18_Weights.DEFAULT)
        self.histology_cnn.fc = nn.Linear(512, embed_dim)
        
        # 2. Radiology Branch (ViT + CNN Hybrid)
        self.radiology_vit = vit_b_16(weights=ViT_B_16_Weights.DEFAULT)
        self.radiology_vit.heads = nn.Identity()
        self.radiology_cnn = models.resnet18(weights=models.ResNet18_Weights.DEFAULT)
        self.radiology_cnn.fc = nn.Linear(512, embed_dim)

        # 3. Genomic Branch
        self.genomic_branch = OmicNet(input_dim=genomic_dim, omic_dim=embed_dim)

        # 4. Cross-Attention Fusion
        self.cross_attn_hr = CrossAttentionFusion(embed_dim) # Hist attends to Rad
        self.cross_attn_rh = CrossAttentionFusion(embed_dim) # Rad attends to Hist
        self.cross_attn_g = CrossAttentionFusion(embed_dim)  # G attends to both

        # 5. Generative Reconstruction (cGAN generators for missing modality robustness)
        self.reconstructor_h = ConditionalGenerator(condition_dim=embed_dim, noise_dim=128, output_dim=embed_dim)
        self.reconstructor_r = ConditionalGenerator(condition_dim=embed_dim, noise_dim=128, output_dim=embed_dim)

        # 6. Final Classification
        self.classifier = nn.Sequential(
            nn.Linear(embed_dim, 256),
            nn.ReLU(),
            nn.Dropout(0.2),
            nn.Linear(256, num_classes)
        )

    def forward(self, x_path, x_rad, x_omic, mask=None):
        """
        mask: Tensor of shape (batch, 3) indicating presence of [path, rad, omic]
        1 = present, 0 = missing
        """
        # Feature Extraction - Hybrid CNN-ViT Encoders
        h_vit = self.histology_vit(x_path) # (B, 768)
        h_cnn = self.histology_cnn(x_path) # (B, 768)
        h_feat = h_vit + h_cnn             # Combine CNN & ViT global/local features
        
        r_vit = self.radiology_vit(x_rad)  # (B, 768)
        r_cnn = self.radiology_cnn(x_rad)  # (B, 768)
        r_feat = r_vit + r_cnn
        
        g_feat = self.genomic_branch(x_omic) # (B, 768)

        # Apply modality masking for robustness
        if mask is not None:
            h_feat = h_feat * mask[:, 0].unsqueeze(1)
            r_feat = r_feat * mask[:, 1].unsqueeze(1)
            g_feat = g_feat * mask[:, 2].unsqueeze(1)

        # Reshape for multihead attention (B, 1, 768)
        h_q = h_feat.unsqueeze(1)
        r_q = r_feat.unsqueeze(1)
        g_q = g_feat.unsqueeze(1)

        # Cross-Attention Fusion
        # Histology attends to Radiology
        fused_hr, attn_hr = self.cross_attn_hr(h_q, r_q, r_q)
        # Radiology attends to Histology
        fused_rh, attn_rh = self.cross_attn_rh(r_q, h_q, h_q)
        
        # Combined image features
        img_fused = (fused_hr + fused_rh) / 2
        
        # Genomic attends to Image features
        fused_all, attn_g = self.cross_attn_g(g_q, img_fused, img_fused)

        # Final Embedding
        final_embedding = fused_all.squeeze(1)

        # Generative Reconstruction (cGAN component)
        # Reconstruct missing image features from the fused embedding using noise
        noise = torch.randn(final_embedding.size(0), 128, device=final_embedding.device)
        recon_h = self.reconstructor_h(final_embedding, noise)
        recon_r = self.reconstructor_r(final_embedding, noise)

        # Classification
        logits = self.classifier(final_embedding)

        return {
            "logits": logits,
            "recon_h": recon_h,
            "recon_r": recon_r,
            "target_h": h_feat,
            "target_r": r_feat,
            "final_embedding": final_embedding,
            "attn_weights": {
                "hr": attn_hr,
                "rh": attn_rh,
                "g": attn_g
            }
        }

def get_model(num_classes=5):
    return AdvancedPathomicFusion(num_classes=num_classes)
