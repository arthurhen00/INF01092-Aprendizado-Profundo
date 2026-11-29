# Resultados da execução

Sementes: [11, 22, 33]. Épocas: 100. Meta empírica: 2.0%.
Limiares viáveis: 15/15.

## Auditoria limpa (médias entre sementes)

- augmix_ce: acurácia=94.48%; cobertura=90.94%; erro entre aceitos=2.01%; resultados válidos=3.
- base: acurácia=94.36%; cobertura=89.67%; erro entre aceitos=1.94%; resultados válidos=3.
- ensemble: acurácia=95.22%; cobertura=92.32%; erro entre aceitos=1.92%; resultados válidos=3.
- mc_dropout: acurácia=94.34%; cobertura=89.36%; erro entre aceitos=1.85%; resultados válidos=3.
- temperature_scaling: acurácia=94.36%; cobertura=89.73%; erro entre aceitos=1.92%; resultados válidos=3.

## Leitura dos arquivos

- thresholds.csv: limiar e viabilidade por técnica/semente.
- id_results.csv: métricas por corrupção e severidade, antes de agregar.
- ood_results.csv: aceitação de CIFAR-100 e SVHN no limiar fixo.
- detection_results.csv: AUROC/FPR95 como diagnósticos complementares.
- mixed_results.csv: desempenho esperado das misturas.
- costs.csv e unique_training_runs.csv: custo por método e custo dos treinos sem duplicação.
- *_summary.csv: média, desvio padrão e número de valores disponíveis.
- augmix_base_comparison.csv: diferenças pareadas por semente e severidade.

## Limites de interpretação

A meta de 2.0% é empírica. Não é garantia formal de risco futuro.
As versões corrompidas da mesma imagem são dependentes. Não somá-las como observações independentes em intervalos de confiança.
MC Dropout está na última camada; augmix_ce não inclui JSD. Média/DP entre sementes não substituem uma análise estatística completa.
Os valores de custo devem ser interpretados junto aos dispositivos registrados.