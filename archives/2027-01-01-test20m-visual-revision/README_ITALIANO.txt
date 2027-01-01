POKÉMON PROCYON — TEST20, revisione visiva (20m)
Versione giapponese sperimentale, da controllare prima dell'integrazione inglese.
 
COME APPLICARE
1. Estrai questo ZIP in una cartella nuova.
2. Trascina il file originale giapponese procyon-2018-04-01.zip oppure .gba
   su Apply_Test20_Visual_Revision.bat. Occorre Python 3 (in alternativa usa
   un normale patcher BPS con Procyon_Test20_Visual_Revision.bps).
3. Apri Procyon_Test20_Visual_Revision.gba in mGBA.
   Non applicare a Test19, Test18, né alla traduzione inglese. La patch è cumulativa.
4. Conserva una copia dei tuoi salvataggi prima di provarla. Non sovrascrivere
   il salvataggio personale con QA_Campion_128KiB.sav (checkpoint di prova facoltativo).
   Per vecchi salvataggi nelle mappe modificate, esci e rientra normalmente per
   ricaricare il tileset/viewport. Non usare vecchi savestate per valutare la grafica.

ROM sorgente esatta: 33.554.432 byte, SHA1 9245bb00cdea9b963910a3e1d4b9ae1a98c53921, CRC32 5DF0FDD0.
ROM risultante: SHA256 931e958b9d79f6e0a5875390098de997cfb5b1707d5da0241582de194235952b.
BPS: SHA256 5e84bc5de35b8ec6308e3d44aa4744f47c9729ab6ebf77531c0b2696ffcc479f, 600.713 byte.
La ROM originale NON è inclusa. Non aggiunta o modificata musica.

COSA È CAMBIATO DOPO TEST19
- Cinque sale della Lega riprogettate come ambienti distinti, non varianti
  cromatiche della stessa arena: pietra e lanterne, laboratorio con tubi/taniche,
  fonderia con ingranaggi/catene, fortezza con tappeto/bracieri, Campione con
  mosaico blu e urne. Quattro statue precedentemente tagliate ricostruite
  con le loro basi native; atrio, piante, pavimenti e laghetti animati rifiniti.
- Higan: nebbia coerente, shoji, talismani, pavimento, bordi e ponti in legno.
  Voltage: palco musicale visivo con casse, luci e pannello LED (nessun nuovo audio).
- Kihada: tetto Centro Pokémon, laghetto e bordi delle strade. Tre case native
  distinte, abitate e accessibili. Rokusho: bordi pavimentazione corretti.
- Santuario: sigillo paleografico ispirato al motivo visibile 2019, non asset
  originale ritrovato. Nessuna identità leggendaria o evento inventato.
- Otto itinerari restaurati e radura facoltativa: paesaggio e transizioni
  pavimento/sabbia differenziati. Nessun edificio, incontro o quest inventati.
  La radura senza edifici né eventi non è una città giapponese ritrovata.

VERIFICA
- 38 mappe, 44.797 celle: attributi/collisione/elevazione identici a Test19.
- Warp, eventi, collegamenti, dimensioni, roster e script nativi della Lega
  confrontati anche con Test18. Tutto il trainer table e script Sala d'Onore intatti.
- mGBA 0.10.5: accesso, servizi, cinque sale della Lega, Higan, Voltage,
  Santuario (incontro selvatico normale e dialoghi), tre case, 8 percorsi e
  17 transizioni, sette mappe della Via Vittoria. Nessuna manipolazione RAM.
- Dopo il salvataggio legittimo del Campione già ottenuto in Test18: cerimonia,
  titoli di coda, salvataggio 128 KiB e nuovo Continue a Shirahana. Il salvataggio
  risultante coincide byte per byte con Test19, record Sala d'Onore con Test18.
  Le vittorie precedentemente ottenute non sono state ripetute tutte su Test20.
- BPS applicato indipendentemente da sorgente pulita; ricostruzione delle 13 fasi
  da Test19/Test18 e sorgente esatti identica. Nessun test nativo su Windows/Android.
 
Le immagini Lega e Aree sono capture reali in mGBA; Prima/Dopo mostra render statici
di mappe, chiaramente etichettati. I nuovi dettagli sono ricostruzioni C, non prove
di contenuti originali unreleased. L'originale non può essere garantito al 100%.
L'integrazione inglese è ancora sospesa fino al controllo dell'utente.
