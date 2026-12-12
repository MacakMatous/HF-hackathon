FROM pytorch/pytorch:2.6.0-cuda12.4-cudnn9-runtime

WORKDIR /workspace
COPY requirements.txt /workspace/requirements.txt
RUN pip install --no-cache-dir -r /workspace/requirements.txt

COPY eval_reimagenet.py /workspace/eval_reimagenet.py
CMD ["python3", "/workspace/eval_reimagenet.py", "--help"]
