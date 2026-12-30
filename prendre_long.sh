# prendre.sh ID dossier : attend la fin puis recupere
G=~/tools/gh/app/bin/gh.exe; R=aminerherida/geant-rendu
until $G run view $1 -R $R --json status -q .status 2>/dev/null | grep -q completed; do sleep 60; done
$G run view $1 -R $R --json jobs -q '.jobs[]|select(.conclusion!="success")|.name'
rm -rf $2; $G run download $1 -R $R -D $2; ls $2 | wc -l; echo FINI $1
