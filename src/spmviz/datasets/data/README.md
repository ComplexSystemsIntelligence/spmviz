# Bundled data

| File | Content | Source |
|---|---|---|
| `alarm_log.csv.gz` | 28,536 alarms and operator actions in 3,956 traces of an industrial hydrofluoric-acid alkylation plant (September–December 2020), anonymized; columns `trace`, `tag`, `kind`, `timestamp`, `event` | `ind_log.csv` of the NbVFS repository of László Bántay, <https://github.com/laszlobantayPE/NbVFS>, published with L. Bántay, J. Abonyi, Network-based visualisation of frequent sequences, *PLOS ONE* 19(5): e0301262 (2024), doi:10.1371/journal.pone.0301262 |
| `clickstream.csv.gz` | 343 click sessions over 14 services of the unemployment-benefit application of the Dutch Employee Insurance Agency (UWV); columns `session`, `timestamp`, `page`, `service` | the excerpt of the BPI Challenge 2016 click data used in the NbVFS paper (`Transactional_database.csv` of the repository above); original data: M. Dees, B. F. van Dongen, BPI Challenge 2016, 4TU.ResearchData, doi:10.4121/uuid:360795c8-1dd6-4a5b-a443-185001076eab |
| `melodies.json` | note sequences (pitch names only) of 13 traditional and public-domain melodies, by phrase | transcribed for this package |
| `chess_openings.json` | 33 main lines of common chess openings with weights, used by `load_chess_openings` to sample games | compiled for this package from standard opening names and move orders |

Please cite the original sources when you use these data in publications.
