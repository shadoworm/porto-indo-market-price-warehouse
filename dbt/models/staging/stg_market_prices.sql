with source as (
    select * from {{ source('raw', 'market_prices') }}
),

renamed as (
    select
        lower(trim(source)) as source,
        load_run_date,
        observed_date,
        initcap(trim(region_name)) as region_name,
        initcap(trim(market_name)) as market_name,
        initcap(trim(commodity_name)) as commodity_name,
        lower(trim(unit)) as unit,
        price_idr::number(18, 0) as price_idr,
        loaded_at
    from source
    where price_idr is not null
      and price_idr > 0
      and observed_date is not null
)

select
    {{ surrogate_key(["source", "observed_date", "region_name", "market_name", "commodity_name"]) }} as price_observation_id,
    *
from renamed
