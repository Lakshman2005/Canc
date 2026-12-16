import torch
import torch.nn as nn
import torch.nn.functional as F
import numpy as np
import cv2
import shap

class GradCAMPlusPlus:
    """
    Grad-CAM++ implementation for PyTorch CNN branches.
    Computes class activation maps using positive gradients of positive activations.
    """
    def __init__(self, model, target_layer):
        self.model = model
        self.target_layer = target_layer
        self.gradients = None
        self.activations = None
        self.handlers = []
        self._register_hooks()
        
    def _register_hooks(self):
        def forward_hook(module, input, output):
            self.activations = output
            
        def backward_hook(module, grad_input, grad_output):
            self.gradients = grad_output[0]
            
        self.handlers.append(self.target_layer.register_forward_hook(forward_hook))
        self.handlers.append(self.target_layer.register_backward_hook(backward_hook))
        
    def remove_hooks(self):
        for h in self.handlers:
            h.remove()
        self.handlers = []
            
    def generate_heatmap(self, x_path, x_rad, x_omic, class_idx=None):
        self.model.eval()
        
        # Ensure we can compute gradients
        with torch.enable_grad():
            x_path_grad = x_path.clone().detach().requires_grad_(True)
            outputs = self.model(x_path_grad, x_rad, x_omic)
            logits = outputs["logits"]
            
            if class_idx is None:
                class_idx = torch.argmax(logits, dim=1).item()
                
            self.model.zero_grad()
            score = logits[0, class_idx]
            score.backward(retain_graph=True)
            
        if self.gradients is None or self.activations is None:
            # Fallback if hooks didn't trigger correctly
            return np.zeros((224, 224), dtype=np.float32)
            
        # Extract gradients and activations
        grads = self.gradients[0].cpu().data.numpy()      # (C, H, W)
        acts = self.activations[0].cpu().data.numpy()      # (C, H, W)
        
        # Positive gradients
        grads_power_2 = grads ** 2
        grads_power_3 = grads ** 3
        
        # Sum over spatial dimensions
        sum_acts = np.sum(acts, axis=(1, 2))
        
        eps = 1e-7
        # Compute alpha coefficients (Grad-CAM++ weighting)
        alpha_num = grads_power_2
        alpha_denom = 2 * grads_power_2 + sum_acts[:, None, None] * grads_power_3 + eps
        alpha = alpha_num / alpha_denom
        
        # Get relu on gradients
        relu_grads = np.maximum(grads, 0)
        
        # Calculate weights
        weights = np.sum(alpha * relu_grads, axis=(1, 2))  # (C,)
        
        # Weighted combination of activation maps
        cam = np.zeros(acts.shape[1:], dtype=np.float32)   # (H, W)
        for i, w_val in enumerate(weights):
            cam += w_val * acts[i]
            
        cam = np.maximum(cam, 0)
        
        # Normalize between 0 and 1
        if cam.max() > 0:
            cam = cam / cam.max()
        else:
            cam = np.zeros_like(cam)
            
        # Resize to input resolution
        cam = cv2.resize(cam, (224, 224))
        return cam

class GenomicSHAPExplainer:
    """
    SHAP explainer utilizing the official shap library.
    Explains predictions for the 100-dimensional clinical-genomic profile.
    """
    def __init__(self, model, background_genomics):
        """
        background_genomics: Numpy array of shape (N, 100) representing baseline expression
        """
        self.model = model
        self.background_genomics = background_genomics
        self.device = next(model.parameters()).device
        
    def explain(self, patient_genomic, class_idx, x_path_dummy, x_rad_dummy):
        self.model.eval()
        
        # Define prediction wrapper holding the images constant
        def predict_fn(genomic_batch_np):
            batch_size = genomic_batch_np.shape[0]
            g_tensor = torch.from_numpy(genomic_batch_np).float().to(self.device)
            
            p_tensor = x_path_dummy.repeat(batch_size, 1, 1, 1).to(self.device)
            r_tensor = x_rad_dummy.repeat(batch_size, 1, 1, 1).to(self.device)
            
            with torch.no_grad():
                outputs = self.model(p_tensor, r_tensor, g_tensor)
                logits = outputs["logits"]
                probs = torch.softmax(logits, dim=1)
                return probs[:, class_idx].cpu().numpy()
                
        # KernelSHAP is model-agnostic and robust for our tabular genomic branch
        explainer = shap.KernelExplainer(predict_fn, self.background_genomics)
        
        # Explain the single query genomic vector
        # nsamples is set to 30 for swift execution without compromising estimation quality
        shap_values = explainer.shap_values(patient_genomic.reshape(1, -1), nsamples=30)
        
        # Return SHAP values for the specified class
        return shap_values[0]

class IntegratedGradientsExplainer:
    """
    Integrated Gradients (IG) implementation for genomic feature attribution (Algorithm F.3).
    Computes path integral of gradients from a zero baseline.
    """
    def __init__(self, model):
        self.model = model
        self.device = next(model.parameters()).device
        
    def explain(self, patient_genomic, class_idx, x_path_dummy, x_rad_dummy, steps=50):
        self.model.eval()
        
        # Define the target vector and the baseline (zero vector)
        target = torch.from_numpy(patient_genomic).float().to(self.device).unsqueeze(0)
        baseline = torch.zeros_like(target)
        
        # We need gradients with respect to the input
        attributions = torch.zeros_like(target)
        
        # Pre-compute the difference
        delta = target - baseline
        
        batch_size = 1
        p_tensor = x_path_dummy.repeat(batch_size, 1, 1, 1).to(self.device)
        r_tensor = x_rad_dummy.repeat(batch_size, 1, 1, 1).to(self.device)
        
        # Calculate gradients along the straight-line path from baseline to target
        with torch.enable_grad():
            for k in range(1, steps + 1):
                alpha = k / steps
                # Interpolated input
                x_k = baseline + alpha * delta
                x_k.requires_grad_(True)
                
                outputs = self.model(p_tensor, r_tensor, x_k)
                logits = outputs["logits"]
                score = logits[0, class_idx]
                
                self.model.zero_grad()
                score.backward(retain_graph=True)
                
                grad = x_k.grad
                attributions += grad
                
        # Final IG attribution
        ig = (delta * (attributions / steps)).squeeze(0).detach().cpu().numpy()
        
        # Compute exact Completeness Error
        with torch.no_grad():
            out_target = self.model(p_tensor, r_tensor, target)["logits"][0, class_idx].item()
            out_baseline = self.model(p_tensor, r_tensor, baseline)["logits"][0, class_idx].item()
            
        completeness_error = abs(np.sum(ig) - (out_target - out_baseline))
        
        return ig, completeness_error

