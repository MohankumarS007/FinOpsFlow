select
    *
from read_parquet('{{ var("azure_focus_file") }}')
where CloudProvider = 'Azure'
