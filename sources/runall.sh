export STEP=62 RD=19
cut -d'|' -f2 jobs.txt | xargs -P 2 -I{} sh -c '{} > /dev/null 2>&1 || echo "FALLO: {}"'
echo FIN
