---
dataset_info:
  features:
  - name: translation
    struct:
    - name: tay
      dtype: string
    - name: viet
      dtype: string
  splits:
  - name: train
    num_bytes: 766258
    num_examples: 15407
  - name: validation
    num_bytes: 90889
    num_examples: 1926
  - name: test
    num_bytes: 98105
    num_examples: 1926
  download_size: 719067
  dataset_size: 955252
configs:
- config_name: default
  data_files:
  - split: train
    path: data/train-*
  - split: validation
    path: data/validation-*
  - split: test
    path: data/test-*
---
