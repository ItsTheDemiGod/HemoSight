"""Resumable, deterministic batch runner for Phase 10 training (deviation D10).

cuBLAS reads CUBLAS_WORKSPACE_CONFIG when CUDA initialises, so it is set here, at
package import, before anything in this package touches torch.cuda.
"""
import os

os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
