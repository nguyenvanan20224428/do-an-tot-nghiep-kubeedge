#!/bin/bash
for p in $(kubectl get pods -l app=php-apache -o name); do
  node=$(kubectl get "$p" -o jsonpath='{.spec.nodeName}')
  n=$(kubectl logs "$p" 2>/dev/null | grep -c '"GET / ')
  echo "${p#pod/} $node $n"
done
