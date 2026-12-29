# PyTorch vs ONNX check

200 test photos, same preprocessing (`src/preprocess.py`), both on CPU.

- Same top-1 answer: 100.0%
- Same accept/unsure decision: 100.0%
- Largest difference in any probability: 5.19e-06
- ONNX file: 16.5 MB (opset 17)
