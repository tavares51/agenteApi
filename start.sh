#!/bin/bash
python jobs/update_vectorstore.py
uvicorn main:app --host 0.0.0.0 --port 10000
