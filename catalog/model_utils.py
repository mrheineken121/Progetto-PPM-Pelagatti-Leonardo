from torchvision import models, transforms
from PIL import Image
import torch

# Caricamento ResNet18 senza l’ultimo layer
resnet = models.resnet18(weights=models.ResNet18_Weights.IMAGENET1K_V1)
resnet.eval()
model = torch.nn.Sequential(*list(resnet.children())[:-1])

transform = transforms.Compose([
    transforms.Resize(256),
    transforms.CenterCrop(224),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406],
                         std=[0.229, 0.224, 0.225])
])

#Taglio l'immagine per eliminare un po' di sfondo bianco
def crop_img(image_path, crop_ratio=0.7):
    img = Image.open(image_path).convert("RGB")
    w, h = img.size

    new_w = int(w * crop_ratio)
    new_h = int(h * crop_ratio)

    left = (w - new_w) // 2
    top = (h - new_h) // 2
    right = left + new_w
    bottom = top + new_h

    return img.crop((left, top, right, bottom))

def extract_embedding(image_path):
    img = crop_img(image_path, crop_ratio=0.7)
    x = transform(img).unsqueeze(0)
    with torch.no_grad():
        features = model(x).squeeze()   
        features = features / torch.norm(features)
    return features.numpy().tolist()