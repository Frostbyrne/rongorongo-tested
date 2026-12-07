#!/bin/sh
# Fetch the kohaumotu.org Rongorongo XML transliterations (Barthel/CEIPP codes; not redistributed here).
mkdir -p raw/kohaumotu
for t in A B C D E F G H I J K L M N O P Q R S T U V W X Y; do
  curl -sk -m 60 -A "research-script/0.1" -o raw/kohaumotu/$t.xml http://kohaumotu.org/Rongorongo/xml/$t.xml; sleep 1
done
python3 -I src/parse_corpus.py raw/kohaumotu data/corpus.json
