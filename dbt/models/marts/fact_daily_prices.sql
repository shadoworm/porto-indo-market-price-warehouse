with prices as (
    select * from {{ ref('stg_market_prices') }}
)

select
    price_observation_id,
    load_run_date,
    observed_date as date_key,
    {{ surrogate_key(["source"]) }} as source_key,
    {{ surrogate_key(["commodity_name", "unit"]) }} as commodity_key,
    {{ surrogate_key(["region_name", "market_name"]) }} as region_key,
    price_idr,
    loaded_at
from prices
