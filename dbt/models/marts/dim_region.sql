select
    {{ surrogate_key(["region_name", "market_name"]) }} as region_key,
    region_name,
    market_name
from {{ ref('stg_market_prices') }}
group by 1, 2, 3
