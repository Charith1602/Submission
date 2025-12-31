# PyTorch Installation Guide

## Installation

### Via pip (Recommended)

```bash
# CPU only
pip install torch

# With CUDA 11.8
pip install torch --index-url https://download.pytorch.org/whl/cu118

# With CUDA 12.1
pip install torch --index-url https://download.pytorch.org/whl/cu121
```

### Via conda

```bash
# CPU only
conda install pytorch cpuonly -c pytorch

# With CUDA
conda install pytorch pytorch-cuda=11.8 -c pytorch -c nvidia
```

## Verifying Installation

```python
import torch

print(f"PyTorch version: {torch.__version__}")
print(f"CUDA available: {torch.cuda.is_available()}")
if torch.cuda.is_available():
    print(f"CUDA version: {torch.version.cuda}")
    print(f"GPU: {torch.cuda.get_device_name(0)}")
```

## System Requirements

- Python 3.8 or later
- pip 19.0 or later / conda 4.6 or later

## Common Issues

### CUDA Version Mismatch
Ensure your CUDA toolkit version matches PyTorch's CUDA version.

### Import Error
If you get import errors, try:
```bash
pip uninstall torch
pip install torch --no-cache-dir
```

## Additional Packages

```bash
pip install torchvision torchaudio
```

For more information, visit https://pytorch.org