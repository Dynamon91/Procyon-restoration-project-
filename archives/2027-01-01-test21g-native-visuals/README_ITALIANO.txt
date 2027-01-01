POKÉMON PROCYON — TEST21g, rifinitura visiva nativa
Versione giapponese sperimentale, per il controllo prima dell'integrazione inglese.

COME APPLICARE
1. Estrai questo ZIP in una cartella nuova.
2. Trascina il file originale giapponese procyon-2018-04-01.zip oppure .gba
   su Apply_Test21_Visual_Revision.bat. Occorre Python 3; in alternativa usa
   un normale patcher BPS con Procyon_Test21_Visual_Revision.bps.
3. Apri Procyon_Test21_Visual_Revision.gba in mGBA.
   Non applicare a Test20, Test19, Test18 né alla traduzione inglese.
   La patch è cumulativa e si applica alla ROM originale JP del 2018.
4. Fai backup dei salvataggi personali prima di provare. Non sostituirli
   con il file QA_Campion_128KiB.sav (checkpoint di prova facoltativo).
   Usa un Continue normale, non un vecchio savestate, per vedere la nuova grafica.

ROM sorgente: 33.554.432 byte, SHA1 9245bb00cdea9b963910a3e1d4b9ae1a98c53921, CRC32 5DF0FDD0.
ROM risultante: SHA256 a9b26deb96ac6d54cf06e97e8c56a0e902983d180785249bbfdec4f669f29bd5.
BPS: SHA256 76c1e4c93f79c0bb9e3c26a4b8ffecd6a7a911c8f7a2c9ac17680af0b7013648, 601.056 byte.
La ROM originale NON è inclusa. Non aggiunta o modificata musica.

RIFINITURA
- Lega: pavimenti, pietra, tappeti ricamati, turbine, pannelli metallici, monitor,
  piante in vaso e mosaici ripresi dai tileset effettivi della ROM 2018;
  adattamento cromatico coerente con le cinque sale e l'atrio.
- Higan: pavimento in pietra, tavole in legno, pannelli scolpiti, nebbia con
  texture più naturale e tappeto d'ingresso. Ponti e arredi in posizione invariata.
- Voltage: pavimento industriale, pannelli e console native; eliminata
  l'erba fuori posto all'ingresso senza alterare la porta o gli interruttori.
- Conservate tutte le altre rifiniture Test20: Kihada, Rokusho, Santuario,
  otto percorsi, Via Vittoria, edifici, case, laghetti e transizioni.
- I tileset riutilizzati provengono dalla ROM originale autorizzata; il loro
  impiego nei nuovi ambienti resta ricostruzione C, non materiale ufficiale
  unreleased ritrovato. Niente grafica nuova generata con IA in questa fase.

VERIFICA
- 38 mappe, 44.797 celle, stessi attributi, elevazioni e collisioni di Test20m.
- Geometria, warp, eventi, collegamenti, roster, trainer e script Sala d'Onore
  verificati rispetto a Test18. Nessuna modifica alla difficoltà o al gameplay.
- mGBA 0.10.5: 9 verifiche effettive superate. Tutte le sale della Lega,
  servizi/laghetti, entrambe le palestre, tre case, Santuario, 17 transizioni
  e 7 mappe Via Vittoria, cerimonia Campione, titoli di coda, salvataggio
  128 KiB e nuovo Continue a Shirahana. Salvataggio finale identico al precedente.
- Le cinque vittorie legittime della Lega erano già state completate in Test18;
  non sono state tutte giocate nuovamente su Test21g. Nessuna modifica RAM.
- Patch applicata indipendentemente da sorgente pulita; ricostruzione completa
  delle sette fasi a–g da Test20m identica byte per byte.
- Nessun test nativo su Windows/Android, solo mGBA cloud.

Le immagini Prima/Dopo sono catture reali in mGBA alla stessa posizione.
Controlla pure. La patch inglese rimane sospesa fino al tuo consenso.
