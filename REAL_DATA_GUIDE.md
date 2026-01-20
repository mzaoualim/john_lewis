
# Guide d'import de données réelles (anonymisées)

L'app accepte un CSV. Évite toute donnée personnelle.

**Minimum recommandé** (colonnes) :
- lot_id, production_date, shift, line
- qc_moisture, spec_moisture_min, spec_moisture_max
- qc_length_mm, spec_length_min, spec_length_max
- nc_flag, nc_type
- capa_id, capa_status, capa_due_date

Notes :
- Les noms de colonnes peuvent varier; l'app tente un auto-renommage basique.
- Si tu n'as pas `supplier_batch_id`, la traçabilité fonctionnera avec line/shift/date.
