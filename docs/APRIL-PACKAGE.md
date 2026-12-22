# April 2018 release package notes

The [developer’s April announcement and updated link](https://jbbs.shitaraba.net/bbs/read.cgi/game/59089/1432494731/#177) mention a bonus but do not describe it. The [replacement download listing](https://uu.getuploader.com/ASVPD_Patch/download/23) identifies `180401PD.zip`. An extracted set of four files supplied for review contained the Procyon and Deneb BPS patches, a Japanese readme, and a three-page BPS setup PDF. There was no separate bonus file, teaser, or game screenshot in that supplied set. The PDF illustrations are Floating IPS dialogs and file selection screens; the PDF has no embedded attachments. This does not establish whether an earlier or different archive contained the bonus.

## Confirmed release limits

- The readme is for the April 1 update. It lists fixes rather than new story content. The playable release reaches six badges (it skips the fifth slot on the trainer-card display and reaches the seventh).
- The readme explicitly lists **Rock Smash as unobtainable**. It identifies western Route 614 beyond its rock, and the interior of Phantom Shrine, as inaccessible. That supports keeping the [optional HM06 handoff](../previews/kokutan-hm06/) labeled as fan-made access, not an original gift. Map data beyond a shipped boundary is not proof of a playable scenario.
- The Procyon BPS target matches the previously audited April ROM (target CRC32 `5DF0FDD0`, matching the held ROM and checked against the BPS operations). Deneb has a different target (`4E9345B5`). Both patches name the same clean input CRC32 `3B2056E9` and pass their patch-integrity checks. Neither original patch, original readme nor ROM is redistributed here.

## Deneb counterpart of the Futaai trade

The bytes that matter were verified from Deneb’s BPS operations using the known Procyon data where both patches reference the same clean input bytes. All inspected trade, name, stat and sprite-pointer records were fully resolved; the rest of the Deneb ROM was not rebuilt or played.

Deneb has the same intended Futaai request **Meadoa (210)** and offer **Shunpu (164)** as Procyon. Both slots again have zeroed species stats and the same front, back and normal palette pointers as unnamed placeholder slots 165 and 211. No distinct battle sprites are assigned in either supplied April build. This leaves an independently preserved drawing or older development archive as a separate lead, not a basis for a recovered sprite in the patch. See the [trade audit](FUTAAI-TRADE.md) and [sprite archive notes](FUTAAI-SPRITES.md).
