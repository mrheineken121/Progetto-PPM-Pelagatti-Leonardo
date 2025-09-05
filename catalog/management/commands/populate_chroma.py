import os
import chromadb
from django.core.management.base import BaseCommand
from catalog.model_utils import extract_embedding
from catalog.models import Product
#from pathlib import Path

from django.conf import settings
#from ecommerce.settings import CHROMA_PATH

class Command(BaseCommand):
    help = 'Indicizza tutti i prodotti in ChromaDB'

    def handle(self, *args, **kwargs):
        client = chromadb.PersistentClient(path=str(settings.CHROMA_PATH))
        collection = client.get_or_create_collection(name="products")

        print(f"Totale prodotti: {Product.objects.count()}")
       
        for prod in Product.objects.all():
            print(f"Processing prod.{prod.pk} {prod.name}")
            # Calcolo embedding se manca
            if not prod.embedding:
                print(f"Prod.{prod.pk} senza embedding, lo calcolo")
                image_full_path = os.path.join(settings.MEDIA_ROOT, os.path.basename(prod.image.name))
                emb = extract_embedding(image_full_path)
                prod.embedding = emb
                prod.save(update_fields=['embedding'])
                print(f"Embedding per {prod.pk}")
            else:
                print(f"Prod.{prod.pk} ha già embedding")
                emb = prod.embedding
            
            # Indicizzazione
            collection.add(
                ids=[str(prod.pk)],
                embeddings=[emb],
                metadatas=[{
                    "name": prod.name,
                    "category": prod.category,
                    "price": float(prod.price),
                    "sesso": prod.sesso,
                }],
                documents=[prod.description or ""]
            )
            print(f"Indicizzato {prod.pk}")
        #Fine del loop
        print("Fine loop for populate_chroma")
        print("Tutti i prodotti indicizzati")
        print(collection.count())