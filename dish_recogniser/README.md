# Dish recogniser

Suggests a dish name, category and description when a restaurant owner uploads a dish photo in the owner portal. The owner checks, edits and saves. Our own model answers first. Gemini is the backup when the model is unsure or down. If both fail, the owner sees the normal empty form.

- Model: EfficientNet-B0 (ImageNet weights) trained on Food-101 (101 dishes) plus a `not_food` class from Places365. See [MODEL_CARD.md](MODEL_CARD.md) for the data, results and limits.
- Service: FastAPI + ONNX Runtime on CPU ([service/main.py](service/main.py)).
- Kamu side: the Edge Function `kamu/supabase/functions/recognise-dish`, the tables `dish_catalog` and `dish_predictions` (migration `20261229130000_dish_recogniser.sql`), and the menu item form in `kamu_restaurants`.

## Run the demo (everything on this computer)

From the repo root, with Docker running:

```
python demo.py
```

This starts local Supabase, the model service on port 8000, the owner portal (3001) and the customer site (3000). Ctrl+C stops them.

## Run only the service

```
cd dish_recogniser/service
DISH_SERVICE_SECRET=<at least 16 characters> MODEL_DIR=../models ../.venv/Scripts/python -m uvicorn main:create_app --factory --port 8000
```

`GET /health` returns the status and model version. `POST /predict` takes one photo as the raw request body (JPEG, PNG or WebP, at most 5 MB and 40 megapixels), and needs the `X-Service-Secret` header. Photos are never written to disk.

Docker: `docker build -f service/Dockerfile -t kamu-dish .` from `dish_recogniser/`, then run it with the secret and `-v "$PWD/models:/models:ro"`.

## Retrain

```
cd dish_recogniser
python -m venv .venv
.venv/Scripts/python -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cu126
.venv/Scripts/python -m pip install numpy pandas pillow scikit-learn pyyaml onnx onnxruntime fastapi uvicorn pytest httpx

# data/raw/food-101/ from http://data.vision.ee.ethz.ch/cvl/food-101.tar.gz
# data/raw/places365/ val_256/ + places365_val.txt + categories_places365.txt (Places365 "small" validation set)
.venv/Scripts/python src/prepare_data.py      # choose, clean and split the photos
.venv/Scripts/python -m pytest tests          # includes the no-overlap test
.venv/Scripts/python src/train.py --time-batch
.venv/Scripts/python src/train.py             # Stage A then Stage B; resumable
.venv/Scripts/python src/evaluate.py          # test set, once
.venv/Scripts/python src/export_onnx.py
.venv/Scripts/python src/compare_gemini.py --model <fixed version> --input-price .. --output-price .. --price-source ..
```

Settings live in `config/train.yaml`, the classes and catalogue text in `config/classes.yaml`. To add a class (for example a Sri Lankan dish), add it to `classes.yaml`, add its photos, and train again. Nothing else hard-codes the number of classes. After changing the catalogue, run `src/catalog_sql.py` and put its output in a new migration.

## Known limits

- It knows 101 international dishes. Most Sri Lankan dishes (kottu, hoppers, rice and curry) are not among them, so it will be unsure or wrong on them, and Gemini answers instead.
- One dish per photo. No calories, ingredients or allergy information, ever.
- `not_food` was trained on rooms, streets, offices, shops and buildings. It has not seen menus, empty plates or drinks.
- Food-101 photos belong to their owners. They are used here for training and testing only, never shown in Kamu. Check the terms before any commercial launch.
