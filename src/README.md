# Robustez, incerteza e rejeição de previsões

Projeto final de Deep Learning de Arthur Hendges da Silva, Bruno Mengue, Gabriel Pereira e Leonardo Kenny.

O experimento investiga se um limiar de confiança ajustado em validação limpa para manter o erro observado entre previsões aceitas em até 2% continua confiável em imagens corrompidas e classes desconhecidas. Compara modelo base, temperature scaling, MC Dropout, ensemble e aumento de dados com AugMix.

O notebook usa nomes de variáveis, funções, classes, campos e arquivos em inglês. Os comentários, textos explicativos e mensagens continuam em português. O arquivo principal é `main.ipynb`. A pasta `out/` é criada ao lado dele e contém `data/` e `results/`.

## 1. Preparar o Windows e o VS Code

A instalação local deste projeto está preparada para **Windows x64, AMD Radeon RX 7600 (`gfx1102`) e Python 3.12**. A combinação de referência é PyTorch `2.15.0+rocm10.2.0` com Torchvision `0.29.2+rocm10.2.0`. A matriz da AMD para ROCm 10.2 lista Windows 11 25H2 e Adrenalin 26.11.2. Confira sua versão do Windows com `winver` e mantenha o driver compatível.

Instale o [VS Code](https://code.visualstudio.com/) e as extensões **Python**, da Microsoft, e **Jupyter**, da Microsoft. A pasta `.vscode` incluída recomenda essas extensões e o interpretador local.

Para instalar o `uv`, consulte a [documentação oficial](https://docs.astral.sh/uv/).

Separe espaço para os datasets, os arquivos compactados, checkpoints e resultados. Reservar aproximadamente **15 GB livres** é uma margem prática para começar; a quantidade final depende das execuções mantidas. O CIFAR-10-C sozinho exige um download de aproximadamente 2,9 GB, seguido de extração.

## 2. Criar o ambiente e instalar as dependências com uv

Na raiz do repositório clonado, salve e feche a aba do notebook antes de atualizar bibliotecas já carregadas. Execute no PowerShell:

```powershell
uv sync --locked
```

Esse comando prepara o ambiente automaticamente:

1. Lê o Python 3.12 definido no arquivo `.python-version` e o verifica contra `pyproject.toml`.
2. Baixa o Python compatível se ele ainda não estiver disponível.
3. Cria ou atualiza a pasta `.venv` do projeto.
4. Instala as dependências nas versões registradas em `uv.lock`, incluindo PyTorch/ROCm e os kernels da RX 7600.

Não é necessário executar `uv python install` nem `uv venv` separadamente. O `pyproject.toml` já contém as fontes dos pacotes AMD para Windows x64/Python 3.12. O driver Adrenalin continua sendo instalado no Windows separadamente.

A ativação do ambiente no terminal é opcional. Se quiser usar `python` diretamente no PowerShell, execute:

```powershell
.\.venv\Scripts\Activate.ps1
```

O `uv sync` prepara o ambiente, mas não ativa a sessão do PowerShell. Para executar o notebook, basta selecionar o kernel da `.venv` no VS Code. Para comandos no terminal, `uv run python ...` também usa o ambiente sem ativação manual.

Abra o projeto no VS Code:

```powershell
code .
```

Essa configuração do `uv` é específica do Windows/RX 7600. No Colab, use o ambiente fornecido pelo serviço, conforme a seção correspondente.

## 3. Selecionar o kernel correto no VS Code

Abra `main.ipynb`. No canto superior direito, clique em **Selecionar Kernel > Ambientes Python** e escolha o Python de:

```text
C:\github\ood\.venv\Scripts\python.exe
```

Se não aparecer, use **Selecionar outro kernel**, escolha **Ambientes Python** e informe o interpretador. Para o notebook, não é necessário ativar a `.venv` no PowerShell: a seleção do kernel determina qual ambiente será usado.

## 4. Configurar e executar localmente

Na primeira célula de código, mantenha:

```python
EXECUTION_ENVIRONMENT = "local"
NOTEBOOK_PATH = None
REQUIRE_GPU = True
RUN_GPU_SMOKE_TEST = True
```

O código tenta usar o caminho fornecido pelo VS Code. Ele não escolhe outro `.ipynb` apenas por estar no diretório de trabalho. Se o VS Code não informar o caminho, preencha o caminho absoluto real:

```python
NOTEBOOK_PATH = r"C:\github\ood\main.ipynb"
```

Execute as células de preparação. A tabela inicial mostra sistema, Python, bibliotecas, CPU, RAM, GPU, VRAM e caminhos de gravação. Confira **RX 7600**, backend **ROCm/HIP** e dispositivo **`cuda`**. Esse nome de dispositivo também é usado pelo PyTorch com ROCm.

O teste curto faz uma atualização dos pesos de uma ResNet-18 com imagens aleatórias. Aguarde a mensagem **“Passo de treinamento concluído”** antes de começar o experimento. A primeira chamada da GPU pode demorar enquanto os kernels inicializam.

Na célula **1. Baixar os datasets e definir a configuração**, confira os parâmetros. Foram preservados os valores do arquivo enviado:

```python
SEEDS = [11]
EPOCHS = 10
BATCH_SIZE = 128
TARGET_ERROR = 0.02
RUN_NAME = "trabalho_final_v3"
```

Essa é uma execução reduzida para conferir o fluxo. Para a execução final sugerida, use:

```python
SEEDS = [11, 22, 33]
EPOCHS = 100
RUN_NAME = "trabalho_final_v3_final"
```

Depois execute as etapas 1 a 14, na ordem, ou **Run All** após ajustar as opções. O download começa na célula identificada como download; não é necessário baixar nem extrair datasets manualmente.

Se faltar VRAM, reduza `BATCH_SIZE` e escolha outro `RUN_NAME`. O ensemble usa três modelos simultaneamente na inferência. A execução completa pode durar bastante: o custo é medido e salvo pelo próprio notebook.

## 5. Executar no Colab e salvar ao lado do notebook no Drive

1. Envie o notebook ao Drive, por exemplo para `Meu Drive/ood/`, e abra essa cópia no Colab. Se abriu por upload ou GitHub, use **Arquivo > Salvar uma cópia no Drive** primeiro.
2. Selecione uma GPU em **Ambiente de execução > Alterar tipo de ambiente de execução**.
3. Na primeira célula, configure o caminho real dessa cópia:

```python
EXECUTION_ENVIRONMENT = "colab"
NOTEBOOK_PATH = "/content/drive/MyDrive/ood/main.ipynb"
REQUIRE_GPU = True
RUN_GPU_SMOKE_TEST = True
```

4. Execute a célula e autorize a montagem do Drive. Confira os caminhos impressos. Se sua pasta ou nome de arquivo for diferente, ajuste `NOTEBOOK_PATH`.
5. Execute as demais células. O Colab aproveita o PyTorch/CUDA instalado na máquina virtual e instala somente bibliotecas auxiliares ausentes. **Não execute os comandos de instalação ROCm do Windows no Colab.**

Nesse exemplo, os datasets ficam em:

```text
/content/drive/MyDrive/ood/out/data
```

E os resultados ficam em:

```text
/content/drive/MyDrive/ood/out/results/trabalho_final_v3
```

O Colab não trabalha automaticamente na pasta do arquivo salvo no Drive; por isso o notebook exige o caminho nessa modalidade e verifica a existência do `.ipynb` antes de prosseguir. O espaço mostrado pelo sistema de arquivos montado pode diferir da cota efetiva do Drive; confira espaço disponível no Drive também.

Leitura e gravação diretamente no Drive podem ser mais lentas. Esta versão prioriza o armazenamento solicitado, dentro de `out/` ao lado de `main.ipynb` no Drive, sem manter uma segunda cópia dos datasets em `/content`.

## 6. Arquivos salvos e retomada

Dentro de `out/results/<RUN_NAME>/`, serão gerados:

| Arquivo/pasta | Uso |
| --- | --- |
| `protocol.json` e `environment.json` | Configuração experimental e máquina usada |
| `split_indices.npz` | Índices das partições de treino e validação |
| `seed_11/models/base.pt` | Melhor checkpoint do modelo base concluído |
| `seed_11/models/base_in_progress.pt` | Estado de retomada ao final da última época; removido ao concluir |
| `seed_11/models/history_*.csv` | Históricos dos modelos |
| `seed_11/predictions/` | Previsões reaproveitadas nas próximas execuções |
| `thresholds.csv` | Limiar e viabilidade por técnica/semente |
| `id_results.csv` | Acurácia, calibração e rejeição por corrupção/severidade |
| `ood_results.csv` | Aceitação de CIFAR-100 e SVHN no limiar fixo |
| `detection_results.csv` | AUROC e FPR95 complementares |
| `mixed_results.csv` | Resultado esperado dos cenários mistos |
| `costs.csv` e `unique_training_runs.csv` | Custos por método e por treino único |
| `*_summary.csv` | Médias, desvios padrão e contagens válidas |
| `figures/` | Gráficos em PNG |
| `RESULTS_README.md` | Guia de leitura dos resultados |
| `run_requirements.txt` | Bibliotecas instaladas naquela execução |
| `completed_run.json` | Registro da conclusão |

O diagnóstico mais recente da máquina fica em `out/results/environment_latest.json`. As outras sementes usam suas próprias pastas. O ZIP `<RUN_NAME>_results.zip` é criado na pasta `out/results/`, um nível acima da execução. Contém tabelas, gráficos, configuração e índices; **não inclui pesos `.pt` nem os datasets**. Preserve a pasta completa se quiser continuar o treinamento.

Ao reabrir, mantenha os mesmos parâmetros, o mesmo `RUN_NAME` e as mesmas pastas e execute desde o início. O notebook verifica datasets, carrega modelos concluídos, retoma treinos interrompidos no final da última época e reutiliza previsões compatíveis. Apenas mudar de pasta não exige baixar novamente se você mover também a pasta `out/` inteira.

Para reaproveitar arquivos da organização anterior, renomeie a pasta `trabalho_robustez_incerteza` para `out`. Se suas pastas `data` e `results` estiverem diretamente ao lado do notebook, crie `out` e mova as duas para dentro dela. Renomeie também o notebook para `main.ipynb` ou substitua-o pelo arquivo atualizado. Preserve o conteúdo das pastas e os nomes das execuções: os datasets e os checkpoints compatíveis da versão 3 continuam disponíveis, sem conversão de formato.

O protocolo confere as versões de PyTorch/Torchvision. **Mudar entre Windows/ROCm e Colab/CUDA normalmente exige outro `RUN_NAME`**, mesmo que você tenha copiado os datasets: a organização de pastas é portátil, mas a retomada exata não é garantida entre backends/hardwares. Os arquivos de cada máquina não são sincronizados automaticamente.

Esta edição usa esquema e nomes de arquivos em inglês, identificados como versão 3.0. Os checkpoints e caches da versão 2, com campos em português, não são carregados automaticamente. Mantenha a versão anterior e seus resultados para consultá-los. Os **datasets antigos podem ser reaproveitados**: mova/copie a pasta `data` anterior para `out/data`, preservando seu conteúdo.

## 7. Como o experimento atende ao recorte do trabalho

O teste oficial do CIFAR-10 não participa do treino nem do ajuste da temperatura ou do limiar. As 50 mil imagens de treino são divididas em 40 mil para treino, 3 mil para seleção do checkpoint, 2 mil para temperatura e 5 mil para o limiar.

Cada técnica recebe um limiar fixo escolhido somente em validação limpa: busca a maior cobertura com erro empírico de até 2% e pelo menos 500 aceitos. Se não houver limiar viável, isso é registrado sem relaxar a meta. A meta é empírica, não uma garantia estatística para dados futuros.

O mesmo limiar é aplicado ao teste limpo, às 15 corrupções do CIFAR-10-C nas cinco severidades, ao CIFAR-100 e ao SVHN. Robustez usa acurácia; calibração usa ECE/NLL/Brier; OOD usa aceitação, AUROC e FPR95. A análise principal acompanha erro entre aceitos, cobertura e violação da meta.

MC Dropout fica na última camada; `augmix_ce` usa `AugMix(all_ops=False)` com entropia cruzada, sem a regularização JSD do artigo completo. As misturas são calculadas por ponderação das taxas observadas. Custos e dispositivos são registrados para interpretar as comparações.

## 8. Problemas frequentes

| Situação | Ação |
| --- | --- |
| `ModuleNotFoundError` | Instale com o comando da etapa 2 e confira o kernel `.venv` |
| GPU indisponível no Windows | Confira PyTorch/ROCm, driver e o interpretador mostrado na tabela inicial |
| GPU indisponível no Colab | Altere o tipo de ambiente para GPU e reconecte |
| Notebook não encontrado/ambíguo | Informe o caminho absoluto real em `NOTEBOOK_PATH` |
| Protocolo mudou | Use outro `RUN_NAME`; isso preserva resultados anteriores |
| Memória insuficiente | Reduza `BATCH_SIZE` e use outro `RUN_NAME` |
| Falha de download | Confira internet/espaço e repita a célula; arquivos válidos são reutilizados |
| Drive vazio após reconectar | Monte a mesma conta e confira o caminho da cópia do notebook |

## 9. Atualizar as dependências fixadas

As dependências do ambiente local ficam definidas em `pyproject.toml`, e as versões resolvidas ficam registradas em `uv.lock`. Para alterar o conjunto de dependências, edite o `pyproject.toml` e atualize o ambiente deliberadamente:

```powershell
uv lock
uv sync --locked
```

Para regenerar o `requirements.txt`, mantido como formato alternativo de distribuição das dependências:

```powershell
uv export --locked --no-dev --format requirements.txt --output-file requirements.txt
```

Versione `pyproject.toml`, `.python-version` e `uv.lock` no repositório. Assim, quem clonar o projeto poderá preparar o mesmo conjunto de dependências com `uv sync --locked`.

Reavalie a compatibilidade dos modelos antes de atualizar dependências durante uma rodada experimental. No Colab, o ambiente é fornecido pelo serviço e suas versões ficam registradas nos resultados.

## Verificação desta revisão

Foram verificados o formato do notebook, os caminhos relativos ao `.ipynb`, o fluxo completo com dados artificiais reduzidos em CPU, o cache de previsões, a exportação e a retomada de checkpoints. A resolução das dependências foi conferida para Windows x64/Python 3.12. O uso da RX 7600 e de uma sessão real do Colab deve ser conferido pelo teste inicial no seu ambiente.

## Fontes de instalação

- [Instalação oficial do PyTorch/ROCm pela AMD](https://rocm.docs.amd.com/projects/ai-ecosystem/en/latest/frameworks/pytorch/install.html)
- [Matriz de compatibilidade ROCm](https://rocm.docs.amd.com/en/latest/compatibility/compatibility-matrix.html)
- [Semântica HIP/ROCm do PyTorch](https://docs.pytorch.org/docs/2.15/notes/hip.html)
- [uv](https://docs.astral.sh/uv/)
- [Seleção de kernel no VS Code](https://code.visualstudio.com/docs/datascience/jupyter-kernel-management)
- [Arquivos e Google Drive no Colab](https://colab.research.google.com/notebooks/io.ipynb)
- [Perguntas frequentes do Colab](https://research.google.com/colaboratory/faq.html)
