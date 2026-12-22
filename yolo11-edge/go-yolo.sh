#!/bin/bash
# cloud: go YOLO khoi edge2 de trinh dien/do lai tu dau (image van con tren edge2)
kubectl delete deployment yolo-edge --ignore-not-found
kubectl wait --for=delete pod -l app=yolo-edge --timeout=60s 2>/dev/null; kubectl get pods -l app=yolo-edge
