from celery import shared_task
import time

@shared_task
def sample_background_task(product_name):
    time.sleep(5)  # Simulates a slow task
    print(f"Background task finished for: {product_name}")
    return f"Processed {product_name}"
from celery import shared_task

@shared_task
def mul(x, y):
    return x * y

