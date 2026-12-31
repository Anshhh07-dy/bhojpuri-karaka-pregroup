#!/usr/bin/env bash
# Reproducibly fetch the public upstream Bhojpuri corpora into ../bhojpuri_public_data
# (respecting original licenses; see ../LICENSE_NOTES.md).
set -euo pipefail

DEST="${1:-$(cd "$(dirname "$0")/../.." && pwd)/bhojpuri_public_data}"
mkdir -p "$DEST"/{ud_bhojpuri_bhtb,bhltr_parallel,bhltr_pos,iitbhu_bhojpuri}

fetch_raw() {
  local url="$1"
  local out="$2"
  echo "Downloading $out ..."
  curl -fsSL "$url" -o "$out"
}

# 1. UD_Bhojpuri-BHTB (CC BY-SA 4.0)
BHTB="https://raw.githubusercontent.com/UniversalDependencies/UD_Bhojpuri-BHTB/master"
fetch_raw "$BHTB/bho_bhtb-ud-test.conllu" "$DEST/ud_bhojpuri_bhtb/bho_bhtb-ud-test.conllu"
fetch_raw "$BHTB/README.md"               "$DEST/ud_bhojpuri_bhtb/README.md"
fetch_raw "$BHTB/LICENSE.txt"             "$DEST/ud_bhojpuri_bhtb/LICENSE.txt"
fetch_raw "$BHTB/stats.xml"               "$DEST/ud_bhojpuri_bhtb/stats.xml"

# 2. BHLTR (CC BY-NC-SA 4.0)
BHLTR="https://raw.githubusercontent.com/shashwatup9k/BHLTR/master"
fetch_raw "$BHLTR/parallel-corpora/eng--bho.training.eng"     "$DEST/bhltr_parallel/eng--bho.training.eng"
fetch_raw "$BHLTR/parallel-corpora/eng--bho.training.bho"     "$DEST/bhltr_parallel/eng--bho.training.bho"
fetch_raw "$BHLTR/parallel-corpora/eng--bho.development.eng"  "$DEST/bhltr_parallel/eng--bho.development.eng"
fetch_raw "$BHLTR/parallel-corpora/eng--bho.development.bho"  "$DEST/bhltr_parallel/eng--bho.development.bho"
fetch_raw "$BHLTR/parallel-corpora/eng--bho.test.eng2bho.eng" "$DEST/bhltr_parallel/eng--bho.test.eng2bho.eng"
fetch_raw "$BHLTR/parallel-corpora/eng--bho.test.bho2eng.bho" "$DEST/bhltr_parallel/eng--bho.test.bho2eng.bho"
fetch_raw "$BHLTR/mono-bho-corpus/pos-annotated/pos-tagged.bho" "$DEST/bhltr_pos/pos-tagged.bho"

# 3. IIT (BHU) Project Varanasi Bhojpuri v1.3 (CC BY-NC-SA 4.0)
IIT="https://raw.githubusercontent.com/singhakr/Bhojpuri-Magahi-and-Maithili-Linguistic-Resources/main"
fetch_raw "$IIT/bhojpuri/chunked/bhojpuri-chunked-ver-1.3.txt"       "$DEST/iitbhu_bhojpuri/bhojpuri-chunked-ver-1.3.txt"
fetch_raw "$IIT/bhojpuri/pos-tagged/bhojpuri-pos-tagged-ver-1.3.txt" "$DEST/iitbhu_bhojpuri/bhojpuri-pos-tagged-ver-1.3.txt"

echo "Done! Public corpora saved to $DEST"
