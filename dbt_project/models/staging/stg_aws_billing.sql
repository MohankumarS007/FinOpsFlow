select
    *
from read_parquet('{{ var("aws_focus_file") }}')
where CloudProvider = 'AWS'
