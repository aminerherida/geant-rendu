# lancer.sh largeur samples scene:args ...   (args = images a,b,c ou plage a:b)
G=~/tools/gh/app/bin/gh.exe; R=aminerherida/geant-rendu; L=$1; S=$2; shift 2
J=$(for x in "$@"; do s=${x%%:*}; a=${x#*:}; case $a in *:*) o="--plage $a";; *) o="--images $a";; esac; echo "{\"scene\":\"$s\",\"args\":\"$o\"}"; done | paste -sd,)
$G workflow run rendu.yml -R $R -f travaux="[$J]" -f largeur=$L -f samples=$S; sleep 6; $G run list -R $R -L 1 --json databaseId -q '.[0].databaseId' | grep -o '[0-9]*' | tail -1
