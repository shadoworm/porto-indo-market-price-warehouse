select
    {{ surrogate_key(["commodity_name", "unit"]) }} as commodity_key,
    commodity_name,
    unit
from {{ ref('stg_market_prices') }}
group by 1, 2, 3
