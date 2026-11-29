# EcoSort AI — live image-classification prototype

This version uses an actual publicly available Hugging Face waste image-classification model (`watersplash/waste-classification`) through the Transformers image-classification pipeline.

## Features
- Two clear input options: **Take a photo** with the device camera, or **Upload from device** (JPG/PNG).
- Run image classification on the uploaded photo.
- Show the model's predicted category, confidence score and top-five predictions.
- Suggest a general waste stream, recycling/disposal method and reuse idea.
- Flag low-confidence or unsupported predictions for manual checking.

## Run locally
1. Install Python 3.10 or later.
2. Extract this folder.
3. Open a terminal in this folder and run:
   `pip install -r requirements.txt`
4. Start the app:
   `streamlit run app.py`
5. The first run downloads the model weights, so allow time and ensure internet access.

## Deploy on Streamlit Community Cloud
1. Upload `app.py` and `requirements.txt` to a GitHub repository.
2. Create a new app at Streamlit Community Cloud and select `app.py` as the main file.
3. Wait for the dependencies and model to download on first startup.

## Model and limitations
Model: `watersplash/waste-classification` on Hugging Face. It is a community fine-tuned Vision Transformer model. Its model card lists classes including battery, biological, brown-grass, cardboard, clothes, glass variants, metal, paper, plastic, shoes and trash. Reported metrics on model cards are not independent guarantees; performance on real phone photos may be lower. The app displays the model's confidence score but that score is not a guarantee.

The model predicts one dominant category for the image. It may struggle with mixed waste, cluttered backgrounds, damaged objects, local packaging types or multiple items. Bin colours and collection systems vary by city and municipality. The app therefore gives general advice and asks users to check local rules. It is an educational prototype, not an automated physical sorting machine.
