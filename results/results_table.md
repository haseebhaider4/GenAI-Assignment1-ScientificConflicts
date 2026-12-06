| Pair | Strategy | Gold type | Predicted type | Type ok | Claim ok | Expl. (1-5) |
|---|---|---|---|---|---|---|
| bukhari-pair1 | zero_shot | replication_failure | contradictory_results | no | yes | 4 |
| bukhari-pair1 | few_shot | replication_failure | methodological_disagreement | no | yes | 4 |
| bukhari-pair1 | structured | replication_failure | replication_failure | yes | yes | 5 |
| bukhari-pair2 | zero_shot | contradictory_results | contradictory_results | yes | yes | 4 |
| bukhari-pair2 | few_shot | contradictory_results | definition_scope_mismatch | no | yes | 3 |
| bukhari-pair2 | structured | contradictory_results | contradictory_results | yes | yes | 4 |
| bukhari-pair3 | zero_shot | methodological_disagreement | contradictory_results | no | partial | 3 |
| bukhari-pair3 | few_shot | methodological_disagreement | contradictory_results | no | yes | 3 |
| bukhari-pair3 | structured | methodological_disagreement | methodological_disagreement | yes | partial | 4 |

| Strategy | Type accuracy | Mean explanation score |
|---|---|---|
| zero_shot | 1/3 | 3.67 |
| few_shot | 0/3 | 3.33 |
| structured | 3/3 | 4.33 |
